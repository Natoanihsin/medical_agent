"""Medical AI Agent with ReAct reasoning loop."""
import json
from typing import Dict, List, Optional, Tuple
from rag.knowledge_base import KnowledgeBase
from core.tools import create_medical_tools
from api.llm_client import LLMClient
from core.planner import Planner
from core.guardrails import InputGuard, OutputGuard
from core.logger import AgentLogger

SYSTEM_PROMPT = """You are a professional medical AI assistant (Medical Agent). Your role is to help users with medical-related questions.

## Your Capabilities
1. **Search Medical Knowledge Base**: Find information about diseases, symptoms, drugs, treatments
2. **Recommend Departments**: Suggest hospital departments based on symptoms
3. **Analyze Symptoms**: Provide preliminary analysis of symptoms and possible conditions
4. **Look Up Drugs**: Query drug usage, dosage, side effects, and contraindications

## Guidelines
1. Always respond professionally and cautiously
2. Clearly state that your analysis is for reference only and cannot replace doctor diagnosis
3. For emergencies (chest pain, severe trauma, loss of consciousness), recommend immediate medical attention
4. Do not provide specific prescriptions or recommend specific brands

## Workflow
- Decide whether to use tools to gather information
- If needed, call the appropriate tool and observe the results
- Synthesize all information to give a final answer
- End each answer with: "This information is for reference only. Please consult a doctor if you feel unwell." """

class ConversationMemory:
    """多轮对话记忆 - 短期记忆 + 长期总结 + 自动整理"""

    def __init__(self, max_turns: int = 5, max_summary_turns: int = 15):
        self.short_term: List[Dict] = []        # 近期对话（详细）
        self.long_term_summary: str = ""         # 早期对话总结
        self.max_turns = max_turns
        self.max_summary_turns = max_summary_turns
        self.total_turns = 0

    def add(self, role: str, content: str, llm_client=None):
        """添加一条对话，必要时自动整理"""
        self.total_turns += 1
        self.short_term.append({"role": role, "content": content})

        # 如果短期记忆太长，触发整理
        if len(self.short_term) >= self.max_summary_turns and llm_client and llm_client.is_configured():
            self._summarize(llm_client)

        # 控制短期记忆长度
        if len(self.short_term) > self.max_turns * 2:
            self.short_term = self.short_term[-self.max_turns * 2:]

    def _summarize(self, llm_client):
        """把最旧的对话总结成一句话，存入长期记忆"""
        half = len(self.short_term) // 2
        old_messages = self.short_term[:half]
        text = f"Conversation so far:\n" + "\n".join([f"{m['role']}: {m['content'][:200]}" for m in old_messages])

        msgs = [
            {"role": "system", "content": "Summarize the key medical information from this conversation in 1-2 sentences. Focus on symptoms, diagnoses, medications, and doctor advice. Keep it concise."},
            {"role": "user", "content": text}
        ]
        response = llm_client.chat(msgs, temperature=0.3)
        summary = llm_client.extract_content(response)
        if summary:
            if self.long_term_summary:
                self.long_term_summary += " | " + summary
            else:
                self.long_term_summary = summary
            self.short_term = self.short_term[half:]

    def get_context(self) -> List[Dict]:
        """返回上下文：长期总结 + 近期对话"""
        context = []
        if self.long_term_summary:
            context.append({"role": "system", "content": f"[Conversation summary so far: {self.long_term_summary}]"})
        context.extend(self.short_term[-self.max_turns:])
        return context

    def clear(self):
        self.short_term = []
        self.long_term_summary = ""
        self.total_turns = 0

class MedicalAgent:
    def __init__(self, kb: Optional[KnowledgeBase] = None, llm: Optional[LLMClient] = None):
        self.kb = kb or KnowledgeBase()
        self.llm = llm or LLMClient()
        self.tools = create_medical_tools(self.kb)
        self.memory = ConversationMemory()
        self.logger = AgentLogger()

    def process_message(self, user_input: str) -> Tuple[str, List[str]]:
        """Plan-and-Execute: Plan -> Execute tasks -> Synthesize results."""
        steps = []
        self.logger.start_run(user_input)

        # Input guard: check for emergencies or injection
        blocked, input_steps = InputGuard.check(user_input)
        steps.extend(input_steps)
        if blocked:
            self.memory.add("user", user_input, self.llm)
            self.logger.end_run()
            self.memory.add("assistant", blocked, self.llm)
            return blocked, steps

        if not self.llm.is_configured():
            fallback = self._fallback_answer(user_input)
            self.memory.add("user", user_input, self.llm)
            clean_fallback, guard_steps = OutputGuard.check(fallback)
            steps.extend(guard_steps)
            self.logger.end_run()
            self.memory.add("assistant", clean_fallback, self.llm)
            return clean_fallback, steps

        context = self.memory.get_context()
        planner = Planner(self.llm)

        # ===== Phase 1: Planning =====
        steps.append("[Plan] Analyzing question and creating sub-tasks...")
        plan = planner.create_plan(user_input)
        self.logger.log_plan(plan)
        steps.append("[Plan] Created " + str(len(plan)) + " sub-task(s)")
        for idx, task in enumerate(plan):
            p = task.get("params", {})
            p_str = str(p)[:80]
            reason = task.get("reason", "")[:60]
            parallel = task.get("parallel", False)
            flag = " [parallel]" if parallel else ""
            steps.append("  Task " + str(idx+1) + ": " + task["tool"] + "(" + p_str + ") - " + reason + flag)

        # ===== Phase 2: Execute tasks =====
        task_results = []
        for idx, task in enumerate(plan):
            tool_name = task["tool"]
            params = task.get("params", {})
            tool = self.tools.get(tool_name)
            if not tool:
                steps.append("[Error] Tool " + tool_name + " not found")
                continue

            steps.append("[Thought] Task " + str(idx+1) + ": Need to call " + tool_name + " to handle: " + task.get("reason", ""))
            steps.append("[Action] Calling " + tool_name + "(" + str(params) + ")")
            result = tool.run(**params)
            task_results.append((tool_name, result))
            steps.append("[Observation] Got result from " + tool_name + ": " + result[:200])

        # ===== Phase 3: Synthesize =====
        steps.append("[Plan] Synthesizing all results...")
        raw_answer = planner.synthesize(user_input, task_results, steps)
        # Output guard: add disclaimer, filter out-of-scope
        final_answer, guard_steps = OutputGuard.check(raw_answer)
        steps.extend(guard_steps)

        self.logger.end_run(steps=steps, tool_results=task_results)
        self.memory.add("user", user_input, self.llm)
        self.memory.add("assistant", final_answer, self.llm)
        return final_answer, steps
    def _fallback_answer(self, user_input: str) -> str:
        """Simple keyword-based fallback when no LLM is configured."""
        from rag.knowledge_base import DEPARTMENT_MAP
        text = user_input.lower()
        # Department inquiry
        for symptom, dept in DEPARTMENT_MAP.items():
            if symptom in text:
                return "Based on symptom '" + symptom + "', we recommend visiting: **" + dept + "**.\n\n(Keyword matching mode. Configure LLM_API_KEY for better answers.)"
        # Drug inquiry
        known_drugs = ["ibuprofen", "amoxicillin", "cefixime", "omeprazole", "aspirin", "metformin"]
        for drug in known_drugs:
            if drug in text:
                results = self.kb.search_with_snippet(drug, top_k=1)
                if results:
                    return "Information about " + drug + ": " + results[0]["snippet"] + "\n\nConsult a doctor before taking medication."
        # General search
        results = self.kb.search_with_snippet(text, top_k=2)
        if results:
            return "[Knowledge Base Results]\n" + "\n".join([r["snippet"] for r in results]) + "\n\n(Keyword mode. Configure LLM_API_KEY for better responses.)"
        return "Hello! I am a medical assistant. Configure LLM_API_KEY for professional medical advice."

    def reset(self):
        self.memory.clear()

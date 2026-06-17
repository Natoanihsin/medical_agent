"""Planner: Breaks complex medical questions into sub-tasks and synthesizes results."""
import json, re
from typing import Dict, List, Tuple, Optional

PLANNER_PROMPT = """You are a medical planner. Break the user's medical question into sub-tasks.

Available tools:
- search_knowledge(query): Search medical knowledge base
- recommend_department(symptoms): Recommend hospital department
- analyze_symptoms(symptoms): Analyze symptoms for possible causes
- lookup_drug(drug_name): Look up drug information

Output a JSON plan like this:
{"tasks": [
  {"tool": "search_knowledge", "params": {"query": "fever causes"}, "reason": "Find info about fever", "parallel": false},
  {"tool": "lookup_drug", "params": {"drug_name": "ibuprofen"}, "reason": "Check drug info", "parallel": true}
]}

Rules:
- For a simple question, create ONE task
- For complex questions, create SEPARATE tasks for each concern
- Set "parallel": true for independent tasks
- Only use the tools listed above
"""

SYNTHESIS_PROMPT = """You are a medical AI assistant. Synthesize the following information into a clear answer.

User question: {question}

Information gathered:
{results}

Provide a comprehensive answer that:
1. Directly addresses the concern
2. References the information found
3. Ends with a medical disclaimer
"""


class Planner:
    """Analyzes questions, creates execution plans, and synthesizes results."""

    def __init__(self, llm_client=None):
        self.llm = llm_client

    def _keyword_plan(self, question: str):
        """Fast keyword-based tool selection (no LLM needed)."""
        lower = question.lower()
        if any(x in lower for x in ["which department","where to go","which doctor","what department","who should i see"]):
            return [{"tool":"recommend_department","params":{"symptoms":question[:60]},"reason":"Department inquiry via keyword","parallel":False}]
        drug_names = ["ibuprofen","amoxicillin","aspirin","omeprazole","metformin","losartan","warfarin","sertraline"]
        if any(d in lower for d in drug_names) or any(x in lower for x in ["what is.*used for","side effect of","dosage of","what does.*do","what is.*for"]):
            return [{"tool":"lookup_drug","params":{"drug_name":question[:60]},"reason":"Drug inquiry via keyword","parallel":False}]
        if any(x in lower for x in ["analyze my","what could it be","why do i","analyze this","symptom of","sign of"]):
            return [{"tool":"analyze_symptoms","params":{"symptoms":question[:60]},"reason":"Symptom analysis via keyword","parallel":False}]
        return None

    def create_plan(self, question: str) -> List[dict]:
        """Break the question into sub-tasks."""
        # Keyword-based fast path
        kw = self._keyword_plan(question)
        if kw:
            return kw
        if not self.llm or not self.llm.is_configured():
            return [{"tool": "search_knowledge", "params": {"query": question[:60]}, "reason": "General search", "parallel": False}]
    
        messages = [
            {"role": "system", "content": PLANNER_PROMPT},
            {"role": "user", "content": "Break this into tasks: " + question}
        ]
        response = self.llm.chat(messages, temperature=0.2)
        content = self.llm.extract_content(response)
        tasks = self._parse_tasks(content)
        if tasks:
            return tasks
        return [{"tool": "search_knowledge", "params": {"query": question[:60]}, "reason": "General search", "parallel": False}]
    
    def _parse_tasks(self, text: str) -> Optional[List[dict]]:
            """Extract task list from LLM response JSON."""
            m = re.search(r'\{\s*"tasks"\s*:\s*\[', text, re.DOTALL)
            if m:
                start = m.start()
                depth = 0
                for i in range(start, len(text)):
                    if text[i] == '{': depth += 1
                    elif text[i] == '}':
                        depth -= 1
                        if depth == 0:
                            try:
                                data = json.loads(text[start:i+1])
                                return data.get("tasks", [])
                            except:
                                return None
            return None
    
    def synthesize(self, question: str, task_results: List[Tuple[str, str]], steps: List[str]) -> str:
            """Combine all task results into a final answer."""
            result_lines = []
            for tool_name, result in task_results:
                snippet = result[:500] if result else "(no results)"
                result_lines.append(f"=== {tool_name} ===\n{snippet}")
            results_text = "\n".join(result_lines)
    
            if not self.llm or not self.llm.is_configured():
                return "Based on search results:\n\n" + results_text[:800]
    
            messages = [
                {"role": "system", "content": SYNTHESIS_PROMPT.format(question=question, results=results_text)}
            ]
            response = self.llm.chat(messages, temperature=0.7)
            answer = self.llm.extract_content(response)
            return answer or "Based on research:\n" + results_text[:500]
    
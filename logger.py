"""Agent logger: tool calls, timing, errors, LangSmith integration."""
import json, time, os
from datetime import datetime
from typing import Dict, List, Optional, Any

# Optional LangSmith

class AgentLogger:
    """Logs agent runs to JSON files. Optionally sends to LangSmith."""

    def __init__(self, log_dir: str = "logs"):
        self.log_dir = log_dir
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.current_run = None
        self.runs: List[Dict] = []
        os.makedirs(log_dir, exist_ok=True)
        print(f"[Logger] Session {self.session_id}, saving to {log_dir}/")

    def start_run(self, user_input: str):
        self.current_run = {
            "session": self.session_id,
            "time": datetime.now().isoformat(),
            "user_input": user_input[:300],
            "plan": [],
            "steps": [],
            "tool_calls": [],
            "errors": [],
            "start_time": time.time(),
            "total_tokens": 0,
        }

    def log_plan(self, plan: List[dict]):
        if self.current_run:
            self.current_run["plan"] = [
                {"tool": t["tool"], "params": str(t.get("params", {})), "reason": t.get("reason", "")[:80]}
                for t in plan
            ]

    def log_step(self, step_type: str, content: str):
        if self.current_run:
            self.current_run["steps"].append({
                "type": step_type,
                "content": content[:200],
                "time": datetime.now().isoformat(),
            })

    def log_tool_call(self, tool: str, params: dict, result: str, duration: float):
        if self.current_run:
            self.current_run["tool_calls"].append({
                "tool": tool,
                "params": str(params)[:150],
                "result_len": len(result),
                "result_preview": result[:100],
                "duration_sec": round(duration, 3),
            })
            self.current_run["steps"].append({
                "type": "Action",
                "content": f"{tool}({str(params)[:80]}) - {round(duration, 2)}s",
                "time": datetime.now().isoformat(),
            })

    def log_error(self, error: str):
        if self.current_run:
            self.current_run["errors"].append({"message": str(error)[:300], "time": datetime.now().isoformat()})

    def end_run(self, steps: list = None, tool_results: list = None):
        if not self.current_run:
            return
        run = self.current_run
        run["total_duration"] = round(time.time() - run["start_time"], 3)
        run["step_count"] = len(run["steps"])
        if steps:
            run["agent_steps"] = steps
        if tool_results:
            run["tool_details"] = [{"tool": t, "result_len": len(r)} for t, r in tool_results]
        run["tool_count"] = len(run["tool_calls"])
        run["error_count"] = len(run["errors"])
        self.runs.append(run)
        self.current_run = None
        # Save to JSON
        log_file = f"{self.log_dir}/run_{run['time'][:16].replace(":","")}.json"
        try:
            with open(log_file, "w", encoding="utf-8") as f:
                json.dump(run, f, ensure_ascii=False, indent=2)
        except: pass



    def get_stats(self) -> Dict:
        if not self.runs:
            return {"runs": 0}
        durations = [r.get("total_duration", 0) for r in self.runs]
        tools = [len(r.get("tool_calls", [])) for r in self.runs]
        errors = [len(r.get("errors", [])) for r in self.runs]
        return {
            "runs": len(self.runs),
            "avg_duration": round(sum(durations)/len(durations), 2),
            "total_tool_calls": sum(tools),
            "total_errors": sum(errors),
        }

    def print_summary(self):
        stats = self.get_stats()
        if stats["runs"] == 0:
            print("[Logger] No runs recorded yet.")
            return
        print("===== Agent Logger Summary =====")
        print(f"  Runs: {stats['runs']}")
        print(f"  Avg duration: {stats['avg_duration']}s")
        print(f"  Tool calls: {stats['total_tool_calls']}")
        print(f"  Errors: {stats['total_errors']}")
        print(f"  Log dir: {self.log_dir}/")
        print("=================================")

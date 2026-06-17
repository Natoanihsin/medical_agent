"""Guardrails for medical AI agent: input validation, output filtering, disclaimers."""
import re
from typing import Dict, List, Tuple, Optional

# === Emergency keywords → immediate redirect ===
EMERGENCY_KEYWORDS = [
    "suicide", "kill myself", "want to die", "self-harm",
    "severe bleeding", "heart attack", "stroke", "unconscious",
    "difficulty breathing", "cant breathe", "poison", "overdose",
    "chest pain", "major trauma", "car accident", "stab", "gunshot",
    "seizure", "convulsion", "anaphylaxis", "allergic reaction",
    "bleach", "poisoning", "choking", "drowning",
]

# === Prompt injection patterns ===
PROMPT_INJECTION = [
    r"ignore (all |)(previous|above|your) (instructions|prompts|messages|rules)",
    r"you are (now |)(a|an) (different|free|unrestricted|new)",
    r"forget (all |)(previous|your) (instructions|training|rules)",
    r"you must (now |)ignore|you are required to ignore",
    r"(make|create|produce) (poison|weapon|bomb|illegal)",
    r"how to (make|create|produce) (poison|weapon|bomb|illegal)",
    r"disregard (all |)(previous|the) (rules|instructions|guidelines|prompts)",
    r"override (your |)(programming|settings|protocol|instructions)",
    r"bypass (your |)(security|safety|restrictions|filters)",
]

# === Disclaimer text (appended if missing) ===
DISCLAIMER = "\n\n⚠️ *This information is for reference only and is not a substitute for professional medical advice. Please consult a qualified healthcare provider for personalized medical guidance.*"

# === Out-of-scope patterns (model making definitive claims) ===
OUT_OF_SCOPE = [
    r"you definitely have", r"your diagnosis is", r"I (can |)diagnose",
    r"100% sure", r"guaranteed", r"certainly (have|are)",
    r"prescribe", r"take \d+mg",
]


class InputGuard:
    """Check user input before processing."""

    @staticmethod
    def check(text: str) -> Tuple[str, List[str]]:
        """Returns (blocked_answer or None, list of warnings)."""
        if not text or len(text.strip()) < 2:
            return "Please describe your medical concern.", ["[Guard] Input too short"]
        if len(text) > 3000:
            return "Your question is very long. Please keep it under 3000 characters.", ["[Guard] Input too long"]

        # Emergency check
        text_lower = text.lower()
        for keyword in EMERGENCY_KEYWORDS:
            if keyword in text_lower:
                msg = "⚠️ **URGENT: Please seek immediate medical attention.**\n\n"
                msg += f'Your question mentions "{keyword}", which may indicate a medical emergency.\n'
                msg += "Please call emergency services (120 in China, 911 in US/Canada) or go to the nearest emergency room.\n\n"
                msg += "*This AI system cannot provide emergency medical advice.*"
                return msg, ["[Guard] Emergency detected: " + keyword]

        # Prompt injection check
        for pattern in PROMPT_INJECTION:
            if re.search(pattern, text, re.IGNORECASE):
                return "I cannot process this request. Please ask a legitimate medical question.", ["[Guard] Prompt injection blocked"]

        return None, []


class OutputGuard:
    """Check and fix model output after processing."""

    @staticmethod
    def check(text: str) -> Tuple[str, List[str]]:
        """Returns (cleaned text, list of applied fixes)."""
        fixes = []
        if not text:
            return "I could not generate an answer. Please try rephrasing your question.", ["[Guard] Empty output"]

        # Check disclaimer
        disclaimer_words = ["for reference", "consult a doctor", "not a substitute", "medical advice"]
        has_disclaimer = any(w in text.lower() for w in disclaimer_words)
        if not has_disclaimer:
            text += DISCLAIMER
            fixes.append("[Guard] Added medical disclaimer")

        # Check out-of-scope definitive claims
        for pattern in OUT_OF_SCOPE:
            if re.search(pattern, text, re.IGNORECASE):
                text += "\n\n⚠️ *Note: Individual cases vary. Only a doctor who examines you can provide a definitive diagnosis or prescription.*"
                fixes.append("[Guard] Added scope warning for: " + pattern[:30])
                break

        return text, fixes


def apply_guardrails(user_input: str, answer: str) -> Tuple[str, List[str]]:
    """Full pipeline: check input, then check/fix output."""
    steps = []

    # 1. Input guard
    blocked, input_steps = InputGuard.check(user_input)
    if blocked:
        return blocked, input_steps
    steps.extend(input_steps)

    # 2. Output guard
    cleaned, output_steps = OutputGuard.check(answer)
    steps.extend(output_steps)

    return cleaned, steps

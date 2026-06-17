"""Medical tools for the AI Agent."""
from rag.knowledge_base import KnowledgeBase, DEPARTMENT_MAP

class Tool:
    def __init__(self, name, description, parameters, fn, examples=None):
        self.name = name
        self.description = description
        self.parameters = parameters
        self.fn = fn
        self.examples = examples or []

    def run(self, **kwargs):
        try:
            return str(self.fn(**kwargs))
        except Exception as e:
            return f"Error executing {self.name}: {str(e)}"

    def to_openai_format(self):
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": self.parameters,
                    "required": list(self.parameters.keys()),
                },
            },
        }

def create_medical_tools(kb: KnowledgeBase = None) -> dict:
    tools = {}

    # Tool 1: search_knowledge
    def search_knowledge(query: str, top_k: int = 3):
        if kb is None:
            return "Knowledge base not initialized."
        results = kb.search_with_snippet(query, top_k=top_k)
        if not results:
            return "No matching medical knowledge found."
        return "\n".join(["[%d] (%.4f) [%s] %s" % (i+1, r["score"], r["category"], r["snippet"]) for i, r in enumerate(results)])

    tools["search_knowledge"] = Tool(
        name="search_knowledge",
        description="Search medical knowledge base for diseases, symptoms, drugs, treatments",
        parameters={
            "query": {"type": "string", "description": "Search query, e.g. headache fever treatment"},
            "top_k": {"type": "integer", "description": "Number of results to return"},
        },
        fn=search_knowledge,
    )

    # Tool 2: recommend_department
    def recommend_department(symptoms: str):
        matched = []
        for symptom, dept in DEPARTMENT_MAP.items():
            if symptom in symptoms:
                matched.append("  - %s -> %s" % (symptom, dept))
        if not matched:
            return ("Cannot determine department. Suggestions:\n"
                    "1. Visit general internal medicine first\n"
                    "2. Ask nurse station for triage\n"
                    "3. Emergency cases go to ER immediately")
        return "Recommended departments:\n" + "\n".join(matched) + "\n\nDisclaimer: for reference only. Call 120 for emergencies."

    tools["recommend_department"] = Tool(
        name="recommend_department",
        description="Recommend hospital department based on symptoms",
        parameters={
            "symptoms": {"type": "string", "description": "Symptoms description"},
        },
        fn=recommend_department,
    )

    # Tool 3: analyze_symptoms
    def analyze_symptoms(symptoms: str):
        if kb is None:
            return "Knowledge base not initialized."
        results = kb.search_with_snippet(symptoms, top_k=5)
        if not results:
            return "No matching symptom analysis found."
        return ("[Symptom Analysis Results]\n" +
                "\n\n".join(["Related info: " + r["snippet"] for r in results]) +
                "\n\nDisclaimer: analysis is for reference only, not a medical diagnosis.")

    tools["analyze_symptoms"] = Tool(
        name="analyze_symptoms",
        description="Analyze symptoms and provide possible causes and suggestions",
        parameters={
            "symptoms": {"type": "string", "description": "Symptoms description"},
        },
        fn=analyze_symptoms,
    )

    # Tool 4: lookup_drug
    def lookup_drug(drug_name: str):
        if kb is None:
            return "Knowledge base not initialized."
        results = kb.search_with_snippet(drug_name, top_k=3)
        drug_results = [r for r in results if r.get("category") == "Drug Info"]
        if not drug_results:
            results2 = kb.search_with_snippet("drug " + drug_name, top_k=3)
            drug_results = [r for r in results2 if r.get("category") == "Drug Info"]
        if not drug_results:
            return "No information found for drug: " + drug_name
        return "[Drug Info]\n" + "\n".join([r["snippet"] for r in drug_results]) + "\n\nDisclaimer: consult a doctor before taking medication."

    tools["lookup_drug"] = Tool(
        name="lookup_drug",
        description="Look up drug information including usage, dosage, side effects, contraindications",
        parameters={
            "drug_name": {"type": "string", "description": "Drug name"},
        },
        fn=lookup_drug,
    )

    return tools

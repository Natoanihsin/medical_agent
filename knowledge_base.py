"""Medical knowledge base with TF-IDF embedding search."""
import json
import numpy as np
from typing import List, Dict, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

MEDICAL_KNOWLEDGE = [
    {"disease": "Common Cold", "symptoms": "nasal congestion, runny nose, sneezing, sore throat, mild fever", "cause": "Viral infection (rhinovirus etc.)", "treatment": "Rest, hydrate, acetaminophen for fever", "department": "Internal Medicine", "category": "Disease Info"},
    {"disease": "Influenza", "symptoms": "sudden high fever (>38.5C), body aches, fatigue, headache, cough", "cause": "Influenza virus (Type A/B)", "treatment": "Oseltamivir antiviral therapy, symptomatic fever relief, rest, isolation", "department": "Respiratory/Fever Clinic", "category": "Disease Info"},
    {"disease": "Acute Gastroenteritis", "symptoms": "nausea, vomiting, abdominal pain, diarrhea, fever", "cause": "Bacterial/viral infection, unclean food", "treatment": "Oral rehydration, smectite for diarrhea, probiotics, antibiotics if needed", "department": "Gastroenterology", "category": "Disease Info"},
    {"disease": "GERD", "symptoms": "heartburn, acid reflux, chest pain, throat discomfort", "cause": "Lower esophageal sphincter relaxation, acid reflux", "treatment": "Omeprazole acid suppression, prokinetic agents, elevate head of bed", "department": "Gastroenterology", "category": "Disease Info"},
    {"disease": "Hypertension", "symptoms": "headache, dizziness, tinnitus, palpitations, blurred vision", "cause": "Genetics, high-salt diet, obesity", "treatment": "Salt restriction (<5g/day), weight control, exercise, antihypertensives", "department": "Cardiology", "category": "Disease Info"},
    {"disease": "Eczema", "symptoms": "skin redness, papules, blisters, itching, scaling", "cause": "Allergy, immune dysfunction, skin barrier impairment", "treatment": "Moisturizing, topical corticosteroids, antihistamines", "department": "Dermatology", "category": "Disease Info"},
    {"drug": "Ibuprofen", "type": "NSAID", "usage": "Fever reducer, pain reliever (headache, toothache, menstrual cramps)", "dosage": "Adults 200-400mg per dose, max 1200mg/day", "side_effect": "GI discomfort, nausea, bleeding risk", "contraindication": "Gastric ulcer, severe renal/hepatic impairment, pregnancy", "category": "Drug Info"},
    {"drug": "Amoxicillin", "type": "Penicillin antibiotic", "usage": "Respiratory tract infections, UTI, skin infections", "dosage": "Adults 500mg 3x daily", "side_effect": "Rash, diarrhea, allergic reactions", "contraindication": "Penicillin allergy", "category": "Drug Info"},
    {"drug": "Cefixime", "type": "3rd gen cephalosporin", "usage": "Pneumonia, bronchitis, otitis media", "dosage": "Adults 100-200mg 2x daily", "side_effect": "Diarrhea, rash, abnormal liver function", "contraindication": "Cephalosporin allergy, avoid alcohol", "category": "Drug Info"},
    {"drug": "Omeprazole", "type": "Proton pump inhibitor", "usage": "Gastric ulcer, GERD, H. pylori eradication", "dosage": "Adults 20mg 1-2x daily on empty stomach", "side_effect": "Headache, diarrhea, constipation", "contraindication": "Severe hepatic impairment", "category": "Drug Info"},
]

DEPARTMENT_MAP = {
    "headache": "Neurology", "dizziness": "Neurology", "fever": "Fever Clinic/Internal Medicine",
    "cough": "Respiratory", "chest pain": "Cardiology", "abdominal pain": "Gastroenterology/General Surgery",
    "diarrhea": "Gastroenterology", "vomiting": "Gastroenterology", "rash": "Dermatology",
    "joint pain": "Rheumatology", "back pain": "Orthopedics/Urology", "frequent urination": "Urology",
    "palpitations": "Cardiology", "edema": "Nephrology", "insomnia": "Neurology/Psychology",
}

class Chunk:
    def __init__(self, text: str, metadata: dict = None):
        self.text = text
        self.metadata = metadata or {}

class KnowledgeBase:
    def __init__(self, data_file: str = ""):
        self.chunks = []
        self.vectorizer = TfidfVectorizer(max_features=5000, stop_words="english")
        self.vectors = None
        self._build_from_data()
        if data_file:
            self.load_jsonl(data_file)

    def _build_from_data(self):
        for item in MEDICAL_KNOWLEDGE:
            text = json.dumps(item, ensure_ascii=False)
            meta = {"category": item.get("category", ""), "key": item.get("disease") or item.get("drug", "")}
            self.chunks.append(Chunk(text, meta))
        if self.chunks:
            self.vectors = self.vectorizer.fit_transform([c.text for c in self.chunks])

    def load_jsonl(self, filepath: str):
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line: continue
                item = json.loads(line)
                text = json.dumps(item, ensure_ascii=False)
                meta = {"category": item.get("category", ""), "key": item.get("disease") or item.get("drug", "")}
                self.chunks.append(Chunk(text, meta))
        if self.chunks:
            self.vectors = self.vectorizer.fit_transform([c.text for c in self.chunks])
        print(f"Loaded {len(self.chunks)} knowledge items")

    def search(self, query: str, top_k: int = 5) -> list:
        if not self.chunks or self.vectors is None:
            return []
        q_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(q_vec, self.vectors)[0]
        results = []
        for idx in scores.argsort()[-top_k:][::-1]:
            if scores[idx] > 0.01:
                chunk = self.chunks[idx]
                results.append({"score": float(scores[idx]), "text": chunk.text, "category": chunk.metadata.get("category", "")})
        return results

    def _rewrite_query(self, query):
        synonym_map = {
            "headache": "headache head pain migraine", "fever": "fever temperature hot febrile high",
            "cough": "cough coughing phlegm mucus", "pain": "pain ache sore painful discomfort",
            "nausea": "nausea vomit vomiting sick nauseous", "rash": "rash skin bump redness irritation itchy",
            "diarrhea": "diarrhea loose stool watery gastrointestinal", "chest": "chest thoracic breathing lung respiratory",
            "throat": "throat pharyngeal sore cough", "stomach": "stomach abdominal belly gastric digestion",
            "back": "back spine spinal pain", "joint": "joint arthritis rheumatism inflammation",
            "infection": "infection bacterial viral contagious", "allergy": "allergy allergic reaction rash histamine",
            "asthma": "asthma wheezing breathing respiratory", "diabetes": "diabetes diabetic blood sugar glucose",
            "hypertension": "hypertension high blood pressure bp", "treatment": "treatment therapy cure medication remedy",
            "drug": "drug medication medicine pharmaceutical",
        }
        words = query.lower().split()
        expanded = query
        for word in words:
            if word in synonym_map:
                expanded += " " + synonym_map[word]
        return expanded

    def _rerank(self, query, results, top_k=5):
        if not results: return results
        query_words = set(query.lower().split())
        for r in results:
            text_words = set(r["text"].lower().split())
            overlap = len(query_words & text_words) / max(len(query_words), 1)
            r["combined_score"] = r["score"] * 0.6 + overlap * 0.4
        results.sort(key=lambda x: x["combined_score"], reverse=True)
        return results[:top_k]

    def search_enhanced(self, query, top_k=5):
        rewritten = self._rewrite_query(query)
        return self._rerank(query, self.search(rewritten, top_k * 3), top_k)

    def search_with_snippet(self, query, top_k=3):
        results = self.search_enhanced(query, top_k)
        out = []
        for r in results:
            try:
                data = json.loads(r["text"])
                snippet = json.dumps(data, ensure_ascii=False, indent=0)[:300]
            except:
                snippet = r["text"][:300]
            out.append({"score": r["score"], "category": r["category"], "snippet": snippet})
        return out

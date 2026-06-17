"""Generate or expand medical knowledge data. All diseases and drugs in one place."""
import json, os

# === All Diseases ===
ALL_DISEASES = [
    {"disease": "Common Cold", "symptoms": "nasal congestion, runny nose, sneezing, sore throat, mild fever", "cause": "Viral infection (rhinovirus)", "treatment": "Rest, hydrate, acetaminophen for fever", "department": "Internal Medicine"},
    {"disease": "Influenza", "symptoms": "sudden high fever (>38.5C), body aches, fatigue, headache, cough", "cause": "Influenza virus (Type A/B)", "treatment": "Oseltamivir antiviral, rest, isolation", "department": "Respiratory/Fever Clinic"},
    {"disease": "Acute Gastroenteritis", "symptoms": "nausea, vomiting, abdominal pain, diarrhea, fever", "cause": "Bacterial/viral infection, unclean food", "treatment": "Oral rehydration, smectite, probiotics, antibiotics", "department": "Gastroenterology"},
    {"disease": "GERD", "symptoms": "heartburn, acid reflux, chest pain, throat discomfort", "cause": "Lower esophageal sphincter relaxation, acid reflux", "treatment": "Omeprazole, prokinetic agents, elevate head of bed", "department": "Gastroenterology"},
    {"disease": "Hypertension", "symptoms": "headache, dizziness, tinnitus, palpitations, blurred vision", "cause": "Genetics, high-salt diet, obesity", "treatment": "Salt restriction (<5g/day), weight control, antihypertensives", "department": "Cardiology"},
    {"disease": "Eczema", "symptoms": "skin redness, papules, blisters, itching, scaling", "cause": "Allergy, immune dysfunction, skin barrier impairment", "treatment": "Moisturizing, topical corticosteroids, antihistamines", "department": "Dermatology"},
    {"disease": "Diabetes", "symptoms": "frequent urination, excessive thirst, weight loss, fatigue, blurred vision", "cause": "Insulin deficiency or resistance", "treatment": "Insulin therapy, metformin, diet control, exercise", "department": "Endocrinology"},
    {"disease": "Asthma", "symptoms": "wheezing, shortness of breath, chest tightness, coughing at night", "cause": "Airway inflammation and hyperresponsiveness", "treatment": "Inhalers (bronchodilators, corticosteroids), avoid triggers", "department": "Respiratory Medicine"},
    {"disease": "Coronary Heart Disease", "symptoms": "chest pain (angina), shortness of breath, palpitations, fatigue", "cause": "Atherosclerosis of coronary arteries", "treatment": "Aspirin, statins, beta-blockers, angioplasty or bypass", "department": "Cardiology"},
    {"disease": "Anemia", "symptoms": "fatigue, pale skin, shortness of breath, dizziness", "cause": "Iron deficiency, vitamin B12 deficiency, blood loss", "treatment": "Iron supplements, vitamin B12 injections", "department": "Hematology"},
    {"disease": "Pneumonia", "symptoms": "cough with phlegm, fever, chills, difficulty breathing", "cause": "Bacterial or viral infection", "treatment": "Antibiotics, antivirals, rest, fluids", "department": "Respiratory Medicine"},
    {"disease": "Migraine", "symptoms": "severe throbbing headache, nausea, sensitivity to light/sound", "cause": "Genetic factors, neurological changes, stress", "treatment": "Triptans, NSAIDs, avoid triggers", "department": "Neurology"},
    {"disease": "Hepatitis B", "symptoms": "fatigue, jaundice, abdominal pain, dark urine", "cause": "Hepatitis B virus", "treatment": "Antiviral drugs, vaccination prevention", "department": "Hepatology"},
    {"disease": "Kidney Stones", "symptoms": "severe flank pain, blood in urine, nausea", "cause": "Dehydration, high calcium intake", "treatment": "Hydration, lithotripsy, surgical removal", "department": "Urology"},
    {"disease": "Hyperthyroidism", "symptoms": "weight loss, rapid heartbeat, sweating, anxiety", "cause": "Graves disease, thyroid nodules", "treatment": "Antithyroid drugs, radioactive iodine", "department": "Endocrinology"},
    {"disease": "Osteoarthritis", "symptoms": "joint pain and stiffness, swelling, reduced motion", "cause": "Age-related wear and tear, obesity", "treatment": "Pain relief, physical therapy, joint replacement", "department": "Orthopedics"},
    {"disease": "Depression", "symptoms": "persistent sadness, loss of interest, fatigue, poor concentration", "cause": "Chemical imbalance, genetics, trauma", "treatment": "Antidepressants, psychotherapy, exercise", "department": "Psychiatry"},
    {"disease": "Glaucoma", "symptoms": "gradual vision loss, eye pain, blurred vision", "cause": "Increased intraocular pressure, age", "treatment": "Eye drops, laser treatment, surgery", "department": "Ophthalmology"},
    {"disease": "Chronic Bronchitis", "symptoms": "chronic cough with mucus, wheezing, chest discomfort", "cause": "Smoking, air pollution", "treatment": "Smoking cessation, bronchodilators", "department": "Respiratory Medicine"},
    {"disease": "Tuberculosis", "symptoms": "chronic cough with blood, night sweats, weight loss, fever", "cause": "Mycobacterium tuberculosis infection", "treatment": "Rifampin, isoniazid, pyrazinamide, ethambutol (6-month)", "department": "Respiratory Medicine/Infectious Disease"},
    {"disease": "UTI", "symptoms": "burning urination, frequent urination, cloudy urine, pelvic pain", "cause": "Bacterial infection (E. coli most common)", "treatment": "Antibiotics (TMP-SMX, nitrofurantoin), increased fluid intake", "department": "Urology"},
    {"disease": "Appendicitis", "symptoms": "sharp abdominal pain (right lower quadrant), nausea, fever", "cause": "Blockage of appendix leading to inflammation", "treatment": "Appendectomy (surgical removal), antibiotics", "department": "General Surgery"},
    {"disease": "Cirrhosis", "symptoms": "fatigue, jaundice, abdominal swelling (ascites), bruising", "cause": "Chronic alcohol use, hepatitis B/C, fatty liver disease", "treatment": "Avoid alcohol, diuretics, liver transplant in advanced cases", "department": "Hepatology"},
    {"disease": "Pancreatitis", "symptoms": "severe upper abdominal pain radiating to back, nausea, vomiting", "cause": "Gallstones, chronic alcohol use, high triglycerides", "treatment": "IV fluids, pain management, fasting", "department": "Gastroenterology"},
    {"disease": "Rheumatoid Arthritis", "symptoms": "joint pain and swelling (both sides), morning stiffness, fatigue", "cause": "Autoimmune disorder attacking joint lining", "treatment": "DMARDs (methotrexate), biologics, NSAIDs", "department": "Rheumatology"},
    {"disease": "Gout", "symptoms": "sudden intense joint pain (usually big toe), swelling, redness", "cause": "Uric acid crystal buildup, high purine diet", "treatment": "NSAIDs, colchicine, allopurinol, dietary changes", "department": "Rheumatology"},
    {"disease": "Parkinson Disease", "symptoms": "tremor at rest, bradykinesia, rigidity, postural instability", "cause": "Dopamine-producing neuron degeneration", "treatment": "Levodopa/carbidopa, dopamine agonists, physical therapy", "department": "Neurology"},
    {"disease": "Alzheimer Disease", "symptoms": "progressive memory loss, confusion, difficulty speaking", "cause": "Amyloid plaques and tau tangles, genetics, age", "treatment": "Cholinesterase inhibitors (donepezil), memantine", "department": "Neurology"},
    {"disease": "Psoriasis", "symptoms": "red patches of skin with silvery scales, itching, burning", "cause": "Autoimmune, genetic factors, triggered by stress", "treatment": "Topical corticosteroids, phototherapy, biologics", "department": "Dermatology"},
    {"disease": "Cataract", "symptoms": "cloudy/blurry vision, glare sensitivity, faded colors", "cause": "Age-related lens protein clumping", "treatment": "Cataract surgery (lens replacement)", "department": "Ophthalmology"},
    {"disease": "Cholecystitis", "symptoms": "severe right upper abdominal pain after meals, nausea, fever", "cause": "Gallstones blocking the gallbladder duct", "treatment": "Cholecystectomy (gallbladder removal)", "department": "General Surgery"},
    {"disease": "Celiac Disease", "symptoms": "diarrhea, bloating, weight loss, fatigue, anemia, skin rash", "cause": "Autoimmune reaction to gluten", "treatment": "Strict lifelong gluten-free diet, vitamin supplements", "department": "Gastroenterology"},
    {"disease": "Crohn Disease", "symptoms": "chronic diarrhea, abdominal pain, weight loss, fatigue", "cause": "Autoimmune, genetic, environmental factors", "treatment": "Anti-inflammatory drugs, immunosuppressants, biologics", "department": "Gastroenterology"},
    {"disease": "Hypothyroidism", "symptoms": "fatigue, weight gain, cold sensitivity, dry skin, constipation", "cause": "Hashimoto thyroiditis, iodine deficiency", "treatment": "Levothyroxine (synthetic thyroid hormone) daily", "department": "Endocrinology"},
    {"disease": "Sleep Apnea", "symptoms": "loud snoring, gasping for air during sleep, daytime sleepiness", "cause": "Airway collapse during sleep, obesity", "treatment": "CPAP machine, weight loss, oral appliances", "department": "Sleep Medicine"},
    {"disease": "Multiple Sclerosis", "symptoms": "numbness/tingling, vision problems, muscle weakness", "cause": "Autoimmune attack on myelin sheath in CNS", "treatment": "Immunomodulators, corticosteroids for flares", "department": "Neurology"},
    {"disease": "Diverticulitis", "symptoms": "left lower abdominal pain, fever, nausea, constipation", "cause": "Inflammation of diverticula, low fiber diet", "treatment": "Antibiotics, clear liquid diet, surgery if severe", "department": "Gastroenterology"},
    {"disease": "Meniere Disease", "symptoms": "vertigo episodes lasting hours, tinnitus, hearing loss", "cause": "Abnormal inner ear fluid buildup", "treatment": "Low salt diet, diuretics, vestibular therapy", "department": "ENT"},
    {"disease": "Sinusitis", "symptoms": "facial pain/pressure, nasal congestion, thick nasal discharge, fever", "cause": "Viral or bacterial infection of sinuses, allergies", "treatment": "Nasal saline irrigation, decongestants, antibiotics", "department": "ENT"},,
    {"disease":"Hyperlipidemia","symptoms":"high cholesterol, usually asymptomatic","cause":"High fat diet, genetics","treatment":"Statins, diet, exercise","department":"Cardiology"},
    {"disease":"COPD","symptoms":"chronic cough, wheezing, shortness of breath","cause":"Smoking","treatment":"Bronchodilators, corticosteroids, oxygen","department":"Respiratory Medicine"},
    {"disease":"Stroke","symptoms":"sudden numbness, confusion, trouble speaking","cause":"Blood clot or burst vessel in brain","treatment":"Clot busters, thrombectomy, rehabilitation","department":"Neurology"},
    {"disease":"Dehydration","symptoms":"thirst, dry mouth, dark urine, fatigue","cause":"Inadequate fluid intake","treatment":"Oral rehydration, IV fluids","department":"Internal Medicine"},
    {"disease":"Food Poisoning","symptoms":"nausea, vomiting, diarrhea, cramps","cause":"Contaminated food","treatment":"Rest, rehydration, antibiotics if bacterial","department":"Gastroenterology"},
    {"disease":"Back Strain","symptoms":"lower back pain, muscle spasms","cause":"Lifting, poor posture","treatment":"Rest, ice/heat, NSAIDs, PT","department":"Orthopedics"},
    {"disease":"Burn","symptoms":"redness, blistering, pain","cause":"Heat, chemicals, electricity","treatment":"Cool water, burn cream, dressing","department":"Emergency"},
    {"disease":"Strep Throat","symptoms":"sore throat, fever, white patches on tonsils","cause":"Streptococcus infection","treatment":"Amoxicillin, rest","department":"Internal Medicine"},
    {"disease":"Conjunctivitis","symptoms":"red eye, itching, discharge","cause":"Infection or allergy","treatment":"Antibiotic drops or antihistamines","department":"Ophthalmology"},
    {"disease":"Arthritis","symptoms":"joint pain, swelling, stiffness","cause":"Osteoarthritis or rheumatoid","treatment":"NSAIDs, PT, joint replacement","department":"Rheumatology"},
    {"disease":"Tinnitus","symptoms":"ringing in ears","cause":"Hearing loss, ear injury","treatment":"Sound therapy, avoid triggers","department":"ENT"},
]

# === All Drugs ===
ALL_DRUGS = [
    {"drug": "Ibuprofen", "type": "NSAID", "usage": "Fever reducer, pain reliever (headache, toothache, cramps)", "dosage": "Adults 200-400mg per dose, max 1200mg/day", "side_effect": "GI discomfort, nausea, bleeding risk", "contraindication": "Gastric ulcer, severe renal/hepatic impairment, pregnancy"},
    {"drug": "Amoxicillin", "type": "Penicillin antibiotic", "usage": "Respiratory tract infections, UTI, skin infections", "dosage": "Adults 500mg 3x daily", "side_effect": "Rash, diarrhea, allergic reactions", "contraindication": "Penicillin allergy"},
    {"drug": "Cefixime", "type": "3rd gen cephalosporin", "usage": "Pneumonia, bronchitis, otitis media", "dosage": "Adults 100-200mg 2x daily", "side_effect": "Diarrhea, rash, abnormal liver function", "contraindication": "Cephalosporin allergy, avoid alcohol"},
    {"drug": "Omeprazole", "type": "Proton pump inhibitor", "usage": "Gastric ulcer, GERD, H. pylori eradication", "dosage": "Adults 20mg 1-2x daily on empty stomach", "side_effect": "Headache, diarrhea, constipation", "contraindication": "Severe hepatic impairment"},
    {"drug": "Metformin", "type": "Biguanide", "usage": "Type 2 diabetes", "dosage": "500-2000mg daily with meals", "side_effect": "GI upset, diarrhea, rare lactic acidosis", "contraindication": "Renal impairment (eGFR <30), liver disease"},
    {"drug": "Aspirin", "type": "NSAID, antiplatelet", "usage": "Pain relief, fever reduction, cardiovascular prevention", "dosage": "Pain: 300-600mg. Prevention: 75-100mg daily", "side_effect": "GI bleeding, ulcers, allergic reactions", "contraindication": "Active bleeding, gastric ulcer, children with viral infection"},
    {"drug": "Atorvastatin", "type": "Statin", "usage": "Lower cholesterol, prevent cardiovascular disease", "dosage": "10-80mg daily", "side_effect": "Muscle pain, liver enzyme elevation", "contraindication": "Active liver disease, pregnancy"},
    {"drug": "Lisinopril", "type": "ACE inhibitor", "usage": "Hypertension, heart failure", "dosage": "5-40mg daily", "side_effect": "Dry cough, dizziness", "contraindication": "Pregnancy, angioedema history"},
    {"drug": "Losartan", "type": "ARB", "usage": "Hypertension, diabetic nephropathy", "dosage": "25-100mg daily", "side_effect": "Dizziness", "contraindication": "Pregnancy"},
    {"drug": "Sertraline", "type": "SSRI", "usage": "Depression, anxiety, OCD", "dosage": "50-200mg daily", "side_effect": "Nausea, insomnia, sexual dysfunction", "contraindication": "MAOI use within 14 days"},
    {"drug": "Warfarin", "type": "Anticoagulant", "usage": "Prevent blood clots, stroke prevention", "dosage": "Individualized (target INR 2-3)", "side_effect": "Bleeding, bruising", "contraindication": "Active bleeding, pregnancy"},
    {"drug": "Metoprolol", "type": "Beta blocker", "usage": "Hypertension, angina, heart failure", "dosage": "25-200mg daily", "side_effect": "Fatigue, dizziness, bradycardia", "contraindication": "Asthma, severe bradycardia, heart block"},
    {"drug": "Levothyroxine", "type": "Thyroid hormone", "usage": "Hypothyroidism", "dosage": "25-200mcg daily", "side_effect": "Palpitations, insomnia if overtreated", "contraindication": "Untreated adrenal insufficiency"},
    {"drug": "Albuterol", "type": "Short-acting beta agonist", "usage": "Asthma relief, COPD", "dosage": "1-2 puffs every 4-6 hours", "side_effect": "Tremor, tachycardia, nervousness", "contraindication": "Severe cardiac arrhythmia"},
    {"drug": "Prednisone", "type": "Corticosteroid", "usage": "Anti-inflammatory, immunosuppressant, allergies", "dosage": "5-60mg daily (tapered)", "side_effect": "Weight gain, osteoporosis, mood changes", "contraindication": "Active infection"},
    {"drug": "Furosemide", "type": "Loop diuretic", "usage": "Edema, hypertension, heart failure", "dosage": "20-80mg daily", "side_effect": "Dehydration, electrolyte imbalance", "contraindication": "Anuria, severe electrolyte depletion"},
    {"drug": "Gabapentin", "type": "Anticonvulsant", "usage": "Neuropathic pain, seizures, restless leg", "dosage": "300-3600mg daily", "side_effect": "Dizziness, drowsiness, peripheral edema", "contraindication": "Hypersensitivity"},
    {"drug": "Fluoxetine", "type": "SSRI antidepressant", "usage": "Depression, OCD, bulimia, panic disorder", "dosage": "20-80mg daily", "side_effect": "Nausea, insomnia, sexual dysfunction", "contraindication": "MAOI use within 14 days"},
    {"drug": "Pantoprazole", "type": "Proton pump inhibitor", "usage": "GERD, gastric/duodenal ulcers", "dosage": "20-40mg daily", "side_effect": "Headache, diarrhea, abdominal pain", "contraindication": "Prolonged use without GI evaluation"},
    {"drug": "Montelukast", "type": "Leukotriene antagonist", "usage": "Asthma maintenance, allergic rhinitis", "dosage": "10mg daily (adults)", "side_effect": "Headache, abdominal pain", "contraindication": "Acute asthma attack"},
    {"drug": "Clopidogrel", "type": "Antiplatelet", "usage": "Prevent stroke, heart attack", "dosage": "75mg daily", "side_effect": "Bleeding, bruising", "contraindication": "Active bleeding, recent surgery"},
    {"drug": "Losartan", "type": "ARB", "usage": "Hypertension", "dosage": "25-100mg daily", "side_effect": "Dizziness", "contraindication": "Pregnancy"},
    {"drug": "Albuterol", "type": "Beta agonist", "usage": "Asthma relief", "dosage": "1-2 puffs PRN", "side_effect": "Tremor, tachycardia", "contraindication": "Arrhythmia"},
    {"drug": "Gabapentin", "type": "Anticonvulsant", "usage": "Neuropathic pain, seizures", "dosage": "300-3600mg daily", "side_effect": "Dizziness, drowsiness", "contraindication": "Renal impairment"},
    {"drug": "Prednisone", "type": "Corticosteroid", "usage": "Anti-inflammatory, allergies", "dosage": "5-60mg daily taper", "side_effect": "Weight gain, osteoporosis", "contraindication": "Active infections"},
    {"drug": "Warfarin", "type": "Anticoagulant", "usage": "Blood clot prevention", "dosage": "Per INR", "side_effect": "Bleeding", "contraindication": "Active bleeding, pregnancy"},
    {"drug": "Levothyroxine", "type": "Thyroid hormone", "usage": "Hypothyroidism", "dosage": "25-200mcg daily", "side_effect": "Palpitations if overtreated", "contraindication": "Adrenal insufficiency"},
    {"drug": "Metoprolol", "type": "Beta blocker", "usage": "Hypertension, angina", "dosage": "25-200mg daily", "side_effect": "Fatigue, bradycardia", "contraindication": "Asthma"},
    {"drug": "Furosemide", "type": "Loop diuretic", "usage": "Edema, hypertension", "dosage": "20-80mg daily", "side_effect": "Dehydration", "contraindication": "Anuria"},
    {"drug": "Montelukast", "type": "Leukotriene antagonist", "usage": "Asthma, allergies", "dosage": "10mg daily", "side_effect": "Headache", "contraindication": "Not for acute attack"},
    {"drug": "Pantoprazole", "type": "PPI", "usage": "GERD, ulcers", "dosage": "20-40mg daily", "side_effect": "Headache, diarrhea", "contraindication": "Prolonged use"},
    {"drug": "Clopidogrel", "type": "Antiplatelet", "usage": "Prevent stroke, heart attack", "dosage": "75mg daily", "side_effect": "Bleeding, bruising", "contraindication": "Active bleeding, recent surgery"},
]

def write_jsonl(data_list, category, output_path):
    """Write data to a new JSONL file or append to existing."""
    existing = []
    if os.path.exists(output_path):
        count_before = sum(1 for _ in open(output_path, "r", encoding="utf-8"))
    else:
        count_before = 0
    with open(output_path, "a", encoding="utf-8") as f:
        for item in data_list:
            item["category"] = category
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
    count_after = sum(1 for _ in open(output_path, "r", encoding="utf-8"))
    added = count_after - count_before
    print(f"[{output_path}] Added {added} {category} records (total: {count_after})")

target = "clean_medical_data.jsonl"
print("=== Generating medical knowledge data ===")
write_jsonl(ALL_DISEASES, "Disease Info", target)
write_jsonl(ALL_DRUGS, "Drug Info", target)
print("=== Done ===")

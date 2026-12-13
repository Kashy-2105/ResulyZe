import re

from fastapi import FastAPI
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer, util


# ===============================
# MASSIVE SKILL DATABASE
# ===============================
SKILLS_DB = {

    # ================= AI / ML =================
    "AI": [
        "python", "machine learning", "deep learning", "nlp", "natural language processing",
        "computer vision", "tensorflow", "pytorch", "keras", "scikit-learn",
        "transformers", "bert", "gpt", "huggingface", "opencv",
        "data science", "model training", "feature engineering", "neural networks",
        "cnn", "rnn", "lstm", "gan", "reinforcement learning",
        "xgboost", "lightgbm", "classification", "regression",
        "clustering", "dimensionality reduction"
    ],

    # ================= DATA SCIENCE =================
    "DATA": [
        "sql", "mysql", "postgresql", "mongodb",
        "pandas", "numpy", "matplotlib", "seaborn",
        "power bi", "tableau", "excel", "data analysis",
        "data visualization", "etl", "data cleaning",
        "big data", "hadoop", "spark", "data warehousing",
        "business intelligence", "statistics", "a/b testing"
    ],

    # ================= WEB DEVELOPMENT =================
    "WEB": [
        "html", "css", "javascript", "typescript",
        "react", "angular", "vue", "next.js",
        "node", "node.js", "express", "django", "flask",
        "rest api", "graphql", "frontend", "backend",
        "full stack", "bootstrap", "tailwind",
        "redux", "jwt", "authentication", "authorization"
    ],

    # ================= MOBILE DEVELOPMENT =================
    "MOBILE": [
        "android", "kotlin", "java", "flutter", "dart",
        "react native", "swift", "ios development",
        "mobile app development", "firebase", "ui/ux mobile"
    ],

    # ================= CLOUD / DEVOPS =================
    "DEVOPS": [
        "aws", "azure", "gcp", "cloud computing",
        "docker", "kubernetes", "jenkins", "ci/cd",
        "terraform", "ansible", "linux", "bash",
        "shell scripting", "nginx", "apache",
        "microservices", "serverless"
    ],

    # ================= CYBERSECURITY =================
    "CYBERSECURITY": [
        "network security", "penetration testing", "ethical hacking",
        "cryptography", "firewalls", "siem", "ids", "ips",
        "malware analysis", "vulnerability assessment",
        "kali linux", "burp suite", "metasploit"
    ],

    # ================= MECHANICAL =================
    "MECHANICAL": [
        "autocad", "catia", "solidworks", "ansys",
        "thermodynamics", "fluid mechanics",
        "heat transfer", "cad", "cam", "manufacturing",
        "production engineering", "mechanical design",
        "finite element analysis", "fea"
    ],

    # ================= ELECTRICAL =================
    "ELECTRICAL": [
        "circuit design", "power systems", "control systems",
        "matlab", "simulink", "embedded systems",
        "vlsi", "microcontrollers", "pcb design",
        "electronics", "digital electronics", "analog electronics"
    ],

    # ================= SOFTWARE ENGINEERING =================
    "SOFTWARE": [
        "java", "c++", "c", "python", "oop",
        "data structures", "algorithms",
        "system design", "design patterns",
        "git", "github", "debugging", "testing",
        "unit testing", "software development"
    ],

    # ================= BUSINESS / MANAGEMENT =================
    "BUSINESS": [
        "project management", "agile", "scrum",
        "business analysis", "product management",
        "market research", "stakeholder management",
        "leadership", "communication"
    ]
}


app = FastAPI(title="AI Resume Matcher API")


model = SentenceTransformer("model")


class MatchRequest(BaseModel):
    resume: str
    job: str


DOMAIN_SKILLS = {
    "AI": [
        "python", "machine learning", "deep learning", "nlp",
        "tensorflow", "pytorch", "keras", "scikit", "numpy", "pandas"
    ],
    
    "WEB_DEV": [
        "html", "css", "javascript", "react", "node", "express",
        "mongodb", "frontend", "backend"
    ],
    
    "DATA_SCIENCE": [
        "data analysis", "pandas", "numpy", "matplotlib",
        "seaborn", "statistics", "sql"
    ],
    
    "MECHANICAL": [
        "autocad", "catia", "solidworks",
        "thermodynamics", "manufacturing"
    ],
    
    "ELECTRICAL": [
        "circuit", "pcb", "vlsi", "embedded",
        "microcontroller", "arduino"
    ]
}
ROLE_KEYWORDS = {
    "AI": [
        "ai engineer", "ml engineer", "data scientist",
        "nlp engineer", "computer vision"
    ],
    
    "WEB_DEV": [
        "frontend developer", "backend developer",
        "full stack developer", "web developer"
    ],
    
    "DATA_SCIENCE": [
        "data analyst", "data scientist"
    ],
    
    "MECHANICAL": [
        "mechanical engineer"
    ],
    
    "ELECTRICAL": [
        "electrical engineer", "embedded engineer"
    ]
}


def contains_term(text, term):
    pattern = rf"(?<!\w){re.escape(term)}(?!\w)"
    return re.search(pattern, text) is not None


def detect_domain(text):
    text = text.lower()

    if any(
        contains_term(text, keyword)
        for keyword in [
            "natural language processing",
            "ml",
            "dl",
            "machine learning",
            "deep learning",
            "nlp",
        ]
    ):
        return "AI"

    if any(
        contains_term(text, keyword)
        for keyword in ["html", "css", "javascript", "react"]
    ):
        return "WEB_DEV"

    if any(
        contains_term(text, keyword)
        for keyword in ["autocad", "catia", "solidworks"]
    ):
        return "MECHANICAL"

    if any(
        contains_term(text, keyword)
        for keyword in ["data analysis", "pandas", "numpy"]
    ):
        return "DATA_SCIENCE"

    for domain, roles in ROLE_KEYWORDS.items():
        if any(contains_term(text, role) for role in roles):
            return domain

    scores = {}
    for domain, skills in DOMAIN_SKILLS.items():
        scores[domain] = sum(contains_term(text, skill) for skill in skills)

    best_domain = max(scores, key=scores.get)

    if scores[best_domain] == 0:
        return "UNKNOWN"

    return best_domain

def extract_skills(text):
    text = text.lower()
    found_skills = set()

    for skills in SKILLS_DB.values():
        for skill in skills:
            if contains_term(text, skill):
                found_skills.add(skill)

    return list(found_skills)

def get_skill_match(resume_text, job_text):
    resume_skills = set(extract_skills(resume_text))
    job_skills = set(extract_skills(job_text))

    matched = resume_skills.intersection(job_skills)
    missing = job_skills - resume_skills

    return list(matched), list(missing)

# ===============================
# LABEL FUNCTION
# ===============================
def get_label(score):
    if score >= 0.65:
        return "GOOD"
    elif score >= 0.45:
        return "PARTIAL"
    else:
        return "POOR"

# ===============================
# ROOT ROUTE
# ===============================
@app.get("/")
def home():
    return {"message": "Resume Matcher API is running"}


@app.post("/match")
def match(data: MatchRequest):
    resume = data.resume
    job = data.job

    emb1 = model.encode(resume, convert_to_tensor=True)
    emb2 = model.encode(job, convert_to_tensor=True)

    score = util.cos_sim(emb1, emb2).item()

    resume_domain = detect_domain(resume)
    job_domain = detect_domain(job)

    if resume_domain != job_domain:
        reason = f"Domain mismatch: {resume_domain} vs {job_domain}"
    else:
        reason = "Strong domain alignment"

    label = get_label(score)

    matched_skills, missing_skills = get_skill_match(resume, job)


    return {
        "score": score,
        "label": label,
        "resume_domain": resume_domain,
        "job_domain": job_domain,
        "reason": reason,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills
    }
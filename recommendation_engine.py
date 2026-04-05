import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

career_skill_map = {

    # ---------- TECH ----------
    "bca": ["html", "css", "javascript", "python", "databases"],
    "b.sc computer science": ["programming", "data structures", "python", "java"],
    "b.tech computer science": ["dsa", "java", "python", "system design"],
    "b.tech ai": ["python", "machine learning", "deep learning"],
    "b.tech data science": ["python", "statistics", "machine learning"],
    "b.sc data science": ["python", "data analysis", "statistics"],
    "b.tech cybersecurity": ["network security", "ethical hacking"],
    "b.tech software engineering": ["oop", "dsa", "software design"],
    "ui/ux design": ["figma", "wireframing", "design thinking"],
    "graphic designing": ["photoshop", "illustrator", "creativity"],
    "animation": ["3d tools", "animation", "creativity"],

    # ---------- BUSINESS ----------
    "bba": ["management", "communication", "marketing"],
    "bms": ["management", "leadership", "business strategy"],
    "bbm": ["management", "operations", "teamwork"],
    "digital marketing": ["seo", "social media", "analytics"],
    "event management": ["planning", "coordination", "communication"],

    # ---------- COMMERCE ----------
    "b.com": ["accounting", "finance", "excel"],
    "baf": ["finance", "accounting"],
    "bbi": ["banking", "finance"],
    "bfm": ["finance", "investment"],
    "ca": ["accounting", "taxation"],
    "cs": ["law", "corporate law"],
    "cma": ["cost accounting"],

    # ---------- MEDICAL ----------
    "mbbs": ["biology", "patient care"],
    "bds": ["dentistry", "biology"],
    "bams": ["ayurveda", "biology"],
    "bhms": ["homeopathy", "biology"],
    "bpt": ["physiotherapy"],
    "b.sc nursing": ["patient care"],
    "b.pharm": ["chemistry", "pharmacy"],
    "biotechnology": ["lab skills", "research"],
    "microbiology": ["lab work", "research"],

    # ---------- ARTS ----------
    "ba psychology": ["human behavior", "analysis"],
    "ba english": ["writing", "communication"],
    "ba history": ["research", "analysis"],
    "ba political science": ["analysis", "governance"],
    "ba sociology": ["social analysis"],
    "bjmc": ["journalism", "communication"],
    "bsw": ["social work", "empathy"],

    # ---------- CREATIVE ----------
    "bfa": ["drawing", "creativity"],
    "content creation": ["video editing", "creativity"],
    "travel & tourism": ["communication", "planning"],
    "hotel management": ["hospitality", "management"]
}

# ---------------- LOAD DATASET ----------------
def load_dataset():
    return pd.read_csv("data/logical_nextpath_dataset.csv")


# ---------------- WEIGHTS ----------------
WEIGHTS = {
    "interest": 0.25,
    "marks": 0.20,
    "goal": 0.15,
    "stream": 0.15,
    "activities": 0.10,
    "exam": 0.10,
    "program": 0.05
}


# ---------------- MARKS SCORE ----------------
def get_marks_score(marks):
    if marks >= 85:
        return 1
    elif marks >= 70:
        return 0.7
    elif marks >= 50:
        return 0.4
    else:
        return 0


def calculate_score(student, career):

    score = 0

    # ---------------- STREAM FILTER (STRICT) ----------------
    if (
    student["stream"].lower() not in str(career["preferred_stream"]).lower()
    and "all streams" not in str(career["preferred_stream"]).lower()
):  return 0
    
    score += 20  # strong base score

    # ---------------- SUBJECT MARKS (MOST IMPORTANT) ----------------
    subject_score = 0
    match_count = 0

    for subject, marks in student["subject_scores"].items():
        if subject.lower() in str(career["key_subjects"]).lower():

            match_count += 1

            if marks >= 85:
                subject_score += 20
            elif marks >= 70:
                subject_score += 15
            elif marks >= 50:
                subject_score += 8
            else:
                subject_score += 2

    if match_count > 0:
        subject_score = subject_score / match_count

    score += subject_score

    # ---------------- INTEREST MATCH (VERY IMPORTANT) ----------------
    career_interests = str(career["interests"]).lower().split(",")

    interest_matches = 0
    for interest in student["interests"]:
        if interest.lower() in career_interests:
            interest_matches += 1
            
    if len(student["interests"]) > 0:
        interest_score = (interest_matches / len(student["interests"])) * 25
        score += interest_score

    # ---------------- STRENGTH / DOMAIN ----------------
    if str(student["strength"]).lower() in str(career["strengths_required"]).lower():
        score += 15

    # ---------------- GOAL MATCH ----------------
    if str(student["goal"]).lower() in str(career["long_term_goals"]).lower():
        score += 15

    # ---------------- EXAM MATCH ----------------
    if "exam" in student:
        if student["exam"].lower() in str(career["competitive_exam"]).lower():
            score += 10

    # ---------------- PROGRAM BOOST ----------------
    if "program" in student:
        if student["program"].lower() in str(career["program_name"]).lower():
            score += 15

    return round(score, 2)

# ---------------- RECOMMENDATION ----------------
def get_recommendations(student_data):

    df = load_dataset()

    # -------- CREATE STUDENT TEXT --------
    student_text = create_student_text(student_data)

    # -------- CREATE CAREER TEXT --------
    career_texts = []

    for _, row in df.iterrows():

        text = (
            str(row["program_name"]) + " " +
            str(row["description"]) + " " +
            str(row["required_skills"]) + " " +
            str(row["interests"]) + " " +
            str(row["preferred_stream"])
        )

        career_texts.append(text.lower())

    # -------- TF-IDF --------
    vectorizer = TfidfVectorizer()

    vectors = vectorizer.fit_transform([student_text] + career_texts)

    # -------- SIMILARITY --------
    similarity = cosine_similarity(vectors[0:1], vectors[1:]).flatten()

    # -------- STORE RESULTS --------
    results = []

    for i, score in enumerate(similarity):

        results.append({
            "career": df.iloc[i]["program_name"],
            "score": round(score * 100, 2),
            "description": df.iloc[i]["description"],
            "skills": df.iloc[i]["required_skills"]
        })

    # -------- SORT --------
    
    results = sorted(results, key=lambda x: x["score"], reverse=True)

    # REMOVE DUPLICATES
    unique_results = []
    seen = set()

    for r in results:
        if r["career"] not in seen:
            unique_results.append(r)
            seen.add(r["career"])

        if len(unique_results) == 3:
            break

    return unique_results[0], unique_results[1], unique_results[2]

def generate_explanation(student, result):

    explanation = []

    career = result["career"]

    # ---------------- STREAM ----------------
    if student["stream"].lower() in career.lower():
        explanation.append(f"Your stream ({student['stream']}) strongly aligns with this program.")
    else:
        explanation.append(f"This program is still accessible from your stream ({student['stream']}).")

    # ---------------- SUBJECT MATCH ----------------
    strong_subjects = []

    for sub, marks in student["subject_scores"].items():
        if marks >= 75:
            strong_subjects.append(sub)

    if strong_subjects:
        explanation.append(f"Your strong performance in {', '.join(strong_subjects)} supports this field.")

    # ---------------- INTEREST MATCH ----------------
    matched_interests = []

    for i in student["interests"]:
        if i.lower() in result["description"].lower():
            matched_interests.append(i)

    if matched_interests:
        explanation.append(f"Your interests like {', '.join(matched_interests)} align well with this program.")
    else:
        explanation.append("This program can help you explore new domains beyond your current interests.")

    # ---------------- GOAL ----------------
    explanation.append(f"This path supports your goal of {student['goal']}.")

    # ---------------- UNIQUE TOUCH ----------------
    explanation.append(f"Overall, this program fits your academic strengths and future vision better than other options.")

    return " ".join(explanation)

def generate_skill_gap(student, result):

    career_name = result["career"].lower()

    required_skills = []

    # find matching skill set
    for key in career_skill_map:
        if key in career_name:
            required_skills = career_skill_map[key]
            break

    # fallback if not found
    if not required_skills:
        required_skills = [s.strip().lower() for s in result["skills"].split(",")]

    user_skills = [i.lower() for i in student["interests"]]

    missing = [s for s in required_skills if s not in user_skills]

    if not missing:
        return "You already have most required skills 🎉"

    # priority output
    output = []

    for i, skill in enumerate(missing):
        if i < 2:
            output.append(f"🔴 High: {skill}")
        elif i < 4:
            output.append(f"🟡 Medium: {skill}")
        else:
            output.append(f"🟢 Low: {skill}")

    return "\n".join(output)

def create_student_text(student):

    text = ""

    text += student["stream"] + " "
    text += " ".join(student["interests"]) + " "
    text += student["goal"] + " "

    # subjects with good marks
    for sub, marks in student["subject_scores"].items():
        if marks >= 70:
            text += sub + " "

    if "program" in student:
        text += student["program"] + " "

    if "exam" in student:
        text += student["exam"] + " "

    return text.lower()
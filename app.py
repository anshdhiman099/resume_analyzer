import streamlit as st
import PyPDF2
import ollama

# 🎨 Page Configuration
st.set_page_config(
    page_title="AI Resume Analyzer",
    layout="centered"
)

# 📄 Extract text from PDF
def extract_text_from_pdf(file):

    reader = PyPDF2.PdfReader(file)
    text = ""

    for page in reader.pages:
        extracted = page.extract_text()

        if extracted:
            text += extracted

    return text


# 🧠 Skill Analysis
def analyze_resume(text):

    text = text.lower()

    score = 0
    found_items = []

    # General Resume Sections
    sections = {
        "Education": ["education", "university", "college", "school"],
        "Experience": ["experience", "internship", "work"],
        "Skills": ["skills"],
        "Projects": ["project", "projects"],
        "Certifications": ["certificate", "certification"],
        "Achievements": ["achievement", "award"],
        "Communication": ["communication", "teamwork", "leadership"]
    }

    for category, keywords in sections.items():

        for keyword in keywords:

            if keyword in text:

                found_items.append(category)

                score += 10

                break

    return found_items, min(score, 100)


# 🤖 AI Feedback using TinyLlama

def get_ai_feedback(text):

    prompt = f"""
    You are ONLY a Resume Analyzer AI.

    Your job is to review resumes professionally.

    IMPORTANT RULES:
    - Do NOT act like the candidate.
    - Do NOT ask questions.
    - Do NOT continue conversations.
    - ONLY analyze the resume.
    - ALWAYS provide a score out of 100.
    - Keep response short and structured.

    Give response EXACTLY in this format:

    ✅ Strengths:
    - point 1
    - point 2

    ❌ Weaknesses:
    - point 1
    - point 2

    💡 Suggestions:
    - point 1
    - point 2

    📊 Resume Score:
    XX/100

    Resume:
    {text}
    """

    try:

        response = ollama.chat(
            model='tinyllama',
            messages=[
                {
                    'role': 'user',
                    'content': prompt
                }
            ],
            options={
                "temperature": 0.3
            }
        )

        return response['message']['content']

    except Exception as e:

        return f"Error: {str(e)}"

# 🌐 UI
st.title("📄 AI Resume Analyzer")

st.write("Upload your resume and get AI-based feedback instantly.")

uploaded_file = st.file_uploader(
    "Upload Resume (PDF)",
    type=["pdf"]
)

# 🚀 Resume Processing
if uploaded_file is not None:

    # Extract Resume Text
    text = extract_text_from_pdf(uploaded_file)

    st.subheader("📌 Extracted Resume Text")

    st.write(text[:1000])

    # Analyze Skills
    skills, score = analyze_resume(text)

    st.subheader("✅ Skills Found")

    if skills:
        st.write(skills)
    else:
        st.warning("No matching skills detected.")

    # Score
    st.subheader("📊 Resume Score")

    st.progress(score / 100)

    st.write(f"{score}/100")

    # AI Feedback
    st.subheader("🤖 AI Feedback")

    if st.button("Analyze with AI"):

        with st.spinner("Analyzing Resume..."):

            feedback = get_ai_feedback(text)

            st.write(feedback)
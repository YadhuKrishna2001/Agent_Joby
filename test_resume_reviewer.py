from utils.pdf_reader import extract_text_from_pdf
from agents.resume_tailor import tailor_resume
from agents.resume_reviewer import review_tailored_resume

resume_path = "resume.pdf"

job_description = """
AI/ML Engineer Intern

Requirements:
Python
LLM applications
Prompt engineering
RAG
FastAPI
AWS
PyTorch
Gemini
"""

resume_text = extract_text_from_pdf(resume_path)

tailored_resume = tailor_resume(
    resume_text,
    job_description
)

if not tailored_resume:

    print("Resume tailoring failed.")

else:

    review = review_tailored_resume(
        resume_text,
        tailored_resume,
        job_description
    )

    print("\n===== STRUCTURED REVIEW =====\n")

    print(review)

    print("\n===== STATUS =====")

    print(review["status"])
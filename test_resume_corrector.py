from utils.pdf_reader import extract_text_from_pdf

from agents.resume_tailor import tailor_resume
from agents.resume_reviewer import review_tailored_resume
from agents.resume_corrector import correct_tailored_resume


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


# ==============================
# READ RESUME
# ==============================

resume_text = extract_text_from_pdf(
    resume_path
)


# ==============================
# TAILOR RESUME
# ==============================

tailored_resume = tailor_resume(
    resume_text,
    job_description
)

if not tailored_resume:

    print("Resume tailoring failed.")

    exit()


print("\n===== INITIAL TAILORED RESUME =====\n")

print(tailored_resume)


# ==============================
# FIRST REVIEW
# ==============================

review = review_tailored_resume(
    resume_text,
    tailored_resume,
    job_description
)

print("\n===== FIRST REVIEW =====\n")

print(review)


# ==============================
# CORRECTION
# ==============================

if review["status"] == "NEEDS REVIEW":

    print(
        "\n⚠️ Reviewer found unsupported claims."
    )

    corrected_resume = correct_tailored_resume(
        resume_text,
        tailored_resume,
        review,
        job_description
    )

    if not corrected_resume:

        print(
            "❌ Resume correction failed."
        )

        exit()

    print(
        "\n===== CORRECTED RESUME =====\n"
    )

    print(corrected_resume)


    # ==============================
    # SECOND REVIEW
    # ==============================

    second_review = review_tailored_resume(
        resume_text,
        corrected_resume,
        job_description
    )

    print(
        "\n===== SECOND REVIEW =====\n"
    )

    print(second_review)

    print(
        "\n===== FINAL STATUS ====="
    )

    print(
        second_review["status"]
    )

else:

    print(
        "\n✅ Resume already approved."
    )
from utils.pdf_reader import extract_text_from_pdf
from agents.resume_tailor import tailor_resume


# Read resume
resume_text = extract_text_from_pdf("resume.pdf")


# Read job description
with open("job_description.txt", "r", encoding="utf-8") as file:
    job_description = file.read()


# Tailor resume
tailored_resume = tailor_resume(
    resume_text,
    job_description
)


print("\n===== AGENT JOBY TAILORED RESUME =====\n")

print(tailored_resume)
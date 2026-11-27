from utils.pdf_reader import extract_text_from_pdf
from agents.job_matcher import match_resume_to_job


# Read resume
resume_text = extract_text_from_pdf("resume.pdf")


# Read job description
with open("job_description.txt", "r", encoding="utf-8") as file:
    job_description = file.read()


# Match resume with job
match_result = match_resume_to_job(
    resume_text,
    job_description
)


print("\n===== AGENT JOBY RESUME-JOB MATCH =====\n")

print(match_result)
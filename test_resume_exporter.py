from utils.pdf_reader import extract_text_from_pdf
from agents.resume_tailor import tailor_resume
from agents.resume_exporter import (
    export_resume_to_docx,
    export_resume_to_pdf
)


resume_text = extract_text_from_pdf("resume.pdf")


with open("job_description.txt", "r", encoding="utf-8") as file:
    job_description = file.read()


tailored_resume = tailor_resume(
    resume_text,
    job_description
)


if not tailored_resume:

    print("Resume generation failed.")
    print("Files were not created.")

else:

    export_resume_to_docx(
        tailored_resume,
        "tailored_resume.docx"
    )

    export_resume_to_pdf(
        tailored_resume,
        "tailored_resume.pdf"
    )

    print("Resume files generated successfully.")
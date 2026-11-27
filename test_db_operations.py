
from database.db_operations import save_resume, save_job


resume_id = save_resume(
    "test_resume.pdf",
    "Test resume text for Agent Joby."
)

job_id = save_job(
    "AI Engineer Intern",
    "Test Company",
    "Looking for Python and machine learning skills."
)

print("Resume saved. ID:", resume_id)
print("Job saved. ID:", job_id)

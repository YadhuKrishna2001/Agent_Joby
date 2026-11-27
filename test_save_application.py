
from database.db_operations import save_application

application_id = save_application(
    resume_id=1,
    job_id=1,
    match_score=78.00,
    tailored_resume="Test tailored resume text.",
    review_status="APPROVED",
)

print("Application saved. ID:", application_id)

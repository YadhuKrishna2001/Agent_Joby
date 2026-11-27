from database.db import get_connection


def save_resume(file_name, original_text):
    """Save an uploaded resume and return its database ID."""

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO resumes (file_name, original_text)
                VALUES (%s, %s)
                RETURNING id;
                """,
                (file_name, original_text),
            )

            resume_id = cursor.fetchone()[0]

    return resume_id


def save_job(job_title, company_name, job_description):
    """Save a job description and return its database ID."""

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO jobs (
                    job_title,
                    company_name,
                    job_description
                )
                VALUES (%s, %s, %s)
                RETURNING id;
                """,
                (job_title, company_name, job_description),
            )

            job_id = cursor.fetchone()[0]

    return job_id


def save_application(
        resume_id,
        job_id,
        match_score,
        tailored_resume,
        review_status,
):
    """Save the result of a resume-to-job application."""

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO applications (
                    resume_id,
                    job_id,
                    match_score,
                    tailored_resume,
                    review_status
                )
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id;
                """,
                (
                    resume_id,
                    job_id,
                    match_score,
                    tailored_resume,
                    review_status,
                ),
            )

            application_id = cursor.fetchone()[0]

    return application_id


def get_application_history():
    """Retrieve saved applications, newest first."""

    from database.db import get_connection

    query = """
        SELECT
            a.id AS application_id,
            r.file_name,
            j.job_title,
            j.company_name,
            j.job_description,
            a.match_score,
            a.tailored_resume,
            a.review_status,
            a.created_at
        FROM applications AS a
        JOIN resumes AS r
            ON a.resume_id = r.id
        JOIN jobs AS j
            ON a.job_id = j.id
        ORDER BY a.created_at DESC, a.id DESC;
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)

            column_names = [
                column.name
                for column in cursor.description
            ]

            rows = cursor.fetchall()

    return [
        dict(zip(column_names, row))
        for row in rows
    ]

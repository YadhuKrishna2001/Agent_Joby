from agents.job_agent import analyze_job_description


with open("job_description.txt", "r", encoding="utf-8") as file:
    job_description = file.read()


analysis = analyze_job_description(job_description)


print("\n===== AGENT JOBY JOB ANALYSIS =====\n")

print(analysis)
from utils.pdf_reader import extract_text_from_pdf
from agents.resume_agent import analyze_resume


pdf_path = "resume.pdf"

resume_text = extract_text_from_pdf(pdf_path)

analysis = analyze_resume(resume_text)

print("\n===== AGENT JOBY RESUME ANALYSIS =====\n")

print(analysis)
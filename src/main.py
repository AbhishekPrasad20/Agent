import os
from crewai import Agent, Task, Crew, LLM
from crewai.tools import BaseTool
from langchain_google_community import GoogleSearchAPIWrapper
import PyPDF2
import requests
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from dotenv import load_dotenv

load_dotenv()

# Initialize LLM
llm = LLM(model="gemini/gemini-2.5-flash", api_key=os.getenv("GEMINI_API_KEY"))

# Custom Google Search Tool for CrewAI
class GoogleSearchTool(BaseTool):
    name: str = "Google Search"
    description: str = "Useful for searching the web for company information."

    def _run(self, query: str) -> str:
        search = GoogleSearchAPIWrapper()
        return search.run(query)

def extract_resume_text(file_path):
    with open(file_path, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        text = ""
        for page in reader.pages:
            text += page.extract_text()
    return text

def fetch_job_description(url_or_text):
    if url_or_text.startswith('http'):
        response = requests.get(url_or_text)
        return response.text
    return url_or_text

def send_email(subject, body, to_email):
    from_email = os.getenv('EMAIL_USER')
    password = os.getenv('EMAIL_PASS')
    msg = MIMEMultipart()
    msg['From'] = from_email
    msg['To'] = to_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))
    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()
    server.login(from_email, password)
    text = msg.as_string()
    server.sendmail(from_email, to_email, text)
    server.quit()

# Agents
resume_analyzer = Agent(
    role="Resume Analyzer",
    goal="Analyze the resume and suggest improvements.",
    backstory="You are an expert in resume optimization.",
    llm=llm,
    tools=[]
)

job_tailor = Agent(
    role="Job Tailor",
    goal="Tailor the resume and create a cover letter for the job.",
    backstory="You specialize in customizing applications to job descriptions.",
    llm=llm,
    tools=[]
)

company_researcher = Agent(
    role="Company Researcher",
    goal="Research the company for latest news, culture, etc.",
    backstory="You are a business intelligence expert.",
    llm=llm,
    tools=[GoogleSearchTool()]
)

interview_prep = Agent(
    role="Interview Prep",
    goal="Generate interview questions and mock answers.",
    backstory="You prepare candidates for interviews.",
    llm=llm,
    tools=[]
)

action_extractor = Agent(
    role="Action Extractor",
    goal="Extract action items from the job description.",
    backstory="You identify key actions like application deadlines.",
    llm=llm,
    tools=[]
)

email_sender = Agent(
    role="Email Sender",
    goal="Compile and email the full package.",
    backstory="You handle communication and delivery.",
    llm=llm,
    tools=[]
)

# Tasks
analyze_resume_task = Task(
    description="Analyze the provided resume text: {resume} and suggest improvements for better job applications.",
    agent=resume_analyzer,
    expected_output="A detailed summary of resume strengths and actionable suggestions for improvement."
)

tailor_job_task = Task(
    description="Based on the resume: {resume} and job description: {job_description}, create a tailored resume and cover letter optimized for this specific position.",
    agent=job_tailor,
    expected_output="Tailored resume content and a compelling cover letter."
)

research_company_task = Task(
    description="Research Google (the company from job description: {job_description}) for latest news, company culture, values, and recent developments.",
    agent=company_researcher,
    expected_output="Comprehensive company research including recent news, culture insights, and strategic information."
)

prep_interview_task = Task(
    description="Generate specific interview questions and detailed mock answers for the position: {job_description} at Google, considering the candidate's background from: {resume}.",
    agent=interview_prep,
    expected_output="List of targeted interview questions with well-crafted sample answers using STAR method."
)

extract_actions_task = Task(
    description="Extract specific action items, deadlines, application requirements, and next steps from: {job_description}.",
    agent=action_extractor,
    expected_output="Clear list of action items with deadlines and application steps."
)

send_email_task = Task(
    description="Compile all previous task outputs (resume analysis, tailored content, company research, interview prep, and action items) into a comprehensive career package and send to: {email}.",
    agent=email_sender,
    expected_output="Confirmation that email with complete career package was sent successfully."
)

# Crew
crew = Crew(
    agents=[resume_analyzer, job_tailor, company_researcher, interview_prep, action_extractor, email_sender],
    tasks=[analyze_resume_task, tailor_job_task, research_company_task, prep_interview_task, extract_actions_task, send_email_task],
    verbose=True
)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--resume', required=True, help='Path to resume PDF')
    parser.add_argument('--job', required=True, help='Job description text or URL')
    parser.add_argument('--email', required=True, help='Your email to send the package')
    args = parser.parse_args()

    resume_text = extract_resume_text(args.resume)
    job_desc = fetch_job_description(args.job)

    # Run crew with context
    result = crew.kickoff(inputs={'resume': resume_text, 'job_description': job_desc, 'email': args.email})
    print(result)
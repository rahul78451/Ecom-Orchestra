import os
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM

load_dotenv()

llm = LLM(
    model="gemini/gemini-3.5-flash",
    api_key=os.environ["GEMINI_API_KEY"],
)

researcher = Agent(
    role="Market Research Analyst",
    goal="Identify target audience and competitive positioning",
    backstory="Expert at analyzing e-commerce trends and customer demographics",
    llm=llm,
    verbose=True,
)

copywriter = Agent(
    role="Product Copywriter",
    goal="Create compelling, SEO-optimized product listings",
    backstory="Seasoned e-commerce copywriter with conversion expertise",
    llm=llm,
    verbose=True,
)

reviewer = Agent(
    role="Content Quality Reviewer",
    goal="Ensure accuracy, brand consistency, and SEO best practices",
    backstory="Editorial expert who maintains content standards",
    llm=llm,
    verbose=True,
)

research_task = Task(
    description="Research the target market for a new yoga mat product",
    expected_output="Market analysis with target demographics and positioning",
    agent=researcher,
)

writing_task = Task(
    description="Write product listing using the research insights",
    expected_output="Complete product title, description, and bullet points",
    agent=copywriter,
)

review_task = Task(
    description="Review and polish the product listing",
    expected_output="Final approved product listing",
    agent=reviewer,
)

product_launch_crew = Crew(
    agents=[researcher, copywriter, reviewer],
    tasks=[research_task, writing_task, review_task],
    process=Process.sequential,
    max_rpm=10,   # stay under Gemini free-tier limits
    verbose=True,
)

result = product_launch_crew.kickoff()
print(result)
import os
from crewai import Crew, Process
from agents import (product_researcher, feedback_analyst, pricing_strategist,
                    product_copywriter, marketing_content_creator)
from tasks import research_task, review_task, pricing_task, copy_task, marketing_task

os.makedirs("outputs", exist_ok=True)

crew = Crew(
    agents=[product_researcher, feedback_analyst, pricing_strategist,
            product_copywriter, marketing_content_creator],
    tasks=[research_task, review_task, pricing_task, copy_task, marketing_task],
    process=Process.sequential,
    max_rpm=10,
    verbose=True,
)

result = crew.kickoff(inputs={"product_id": "SKU-12345"})
print(result)
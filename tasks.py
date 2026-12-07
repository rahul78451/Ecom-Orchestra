from crewai import Task
from agents import (product_researcher, feedback_analyst, pricing_strategist,
                    product_copywriter, marketing_content_creator)
from tools import (get_product_info, check_competitor_prices,
                   get_customer_reviews, analyze_seo_keywords)

research_task = Task(
    description=("Research product {product_id}. Get its details and competitor prices, "
                 "then summarize key selling points and positioning."),
    expected_output="Product brief with specs, competitor price range, and top selling points",
    agent=product_researcher,
    tools=[get_product_info, check_competitor_prices],
)

review_task = Task(
    description="Analyze customer reviews for {product_id}. Find themes, praises, and complaints.",
    expected_output="Top praises, top complaints, overall sentiment",
    agent=feedback_analyst,
    tools=[get_customer_reviews],
)

pricing_task = Task(
    description=("Recommend a price for {product_id}. Use the research. "
                 "Never go below a 30% margin over cost. Explain your reasoning."),
    expected_output="Recommended price, margin %, reasoning, risks",
    agent=pricing_strategist,
    context=[research_task],
)

copy_task = Task(
    description=("Write a product listing for {product_id}: SEO keywords first, then a title "
                 "(max 80 chars), 5 benefit bullets, and a 150-word description. "
                 "Address common complaints honestly and highlight praises."),
    expected_output="Title, 5 bullets, description, recommended tags",
    agent=product_copywriter,
    tools=[analyze_seo_keywords],
    context=[research_task, review_task, pricing_task],
)

marketing_task = Task(
    description="Create 1 email (subject + body), 3 social posts, and 2 ad headlines for {product_id}.",
    expected_output="Campaign content for email, social, and ads",
    agent=marketing_content_creator,
    context=[copy_task, review_task],
    output_file="outputs/campaign.md",
)
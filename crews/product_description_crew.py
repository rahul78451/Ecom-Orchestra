# product_description_crew.py
import json
from crewai import Agent, Task, Crew, Process
from crewai.tools import tool
from config import llm

# ---------- Tools (mock data) ----------
@tool("Product Database")
def get_product_details(product_id: str) -> str:
    """Get product details (name, brand, price, features, colors) by ID, e.g. 'PROD-12345'."""
    products = {
        "PROD-12345": {
            "name": "CloudWalk Pro Running Shoes", "brand": "AthleteEdge",
            "price": 129.99, "category": "Footwear > Running",
            "features": ["CloudFoam cushioning", "Breathable mesh upper",
                         "Reflective details", "8.5 oz lightweight", "10mm drop"],
            "available_colors": ["Midnight Black", "Ocean Blue", "Solar Red"],
        }
    }
    p = products.get(product_id)
    return json.dumps(p, indent=2) if p else f"Product {product_id} not found"

@tool("Competitor Analyzer")
def analyze_competitors(product_category: str) -> str:
    """Get competitor products, positioning, and market gaps for a product category."""
    return json.dumps({
        "competitors": [
            {"brand": "Nike", "product": "Air Zoom Pegasus", "price": 139.99},
            {"brand": "Adidas", "product": "Ultraboost Light", "price": 189.99},
            {"brand": "Brooks", "product": "Ghost 15", "price": 139.95},
        ],
        "market_gaps": ["Lightweight with max cushion is rare",
                        "Reflective features underemphasized"],
    }, indent=2)

@tool("SEO Keyword Research")
def research_seo_keywords(product_type: str) -> str:
    """Get primary, long-tail, and tag keywords for a product type."""
    return json.dumps({
        "primary_keywords": ["running shoes", "cushioned running shoes", "lightweight running shoes"],
        "long_tail_keywords": ["running shoes for night running", "best running shoes for beginners"],
        "recommended_tags": ["running shoes", "cushioned", "lightweight", "reflective"],
    }, indent=2)

@tool("Brand Guidelines")
def get_brand_guidelines(brand_name: str) -> str:
    """Get brand voice, tone, and formatting rules for a brand."""
    return json.dumps({
        "brand_voice": "Confident, encouraging, performance-driven",
        "principles": ["Lead with benefits", "Use action verbs", "Speak to 'you'", "Max 20 words per sentence"],
        "words_to_avoid": ["cheap", "basic", "just", "only", "simple"],
        "formatting": {"title_max_chars": 80, "bullets": 5, "description_words": "150-200"},
    }, indent=2)

# ---------- Agents ----------
product_researcher = Agent(
    role="Product Research Analyst",
    goal="Gather product data, competitive insights, and audience information for compelling copy",
    backstory="You are a senior e-commerce product analyst. You find the unique value "
              "proposition and explain WHY features matter, using only the data provided.",
    tools=[get_product_details, analyze_competitors],
    llm=llm, verbose=True, allow_delegation=False,
)

seo_strategist = Agent(
    role="E-commerce SEO Specialist",
    goal="Choose high-value keywords that boost search visibility without hurting readability",
    backstory="You match search intent, never stuff keywords: primary keyword in the title, "
              "long-tail keywords in bullets, semantic variations throughout.",
    tools=[research_seo_keywords],
    llm=llm, verbose=True, allow_delegation=False,
)

product_copywriter = Agent(
    role="Senior E-commerce Copywriter",
    goal="Turn research and SEO strategy into conversion-focused product listings",
    backstory="You write benefit-first copy: features tell, benefits sell. You never invent "
              "specs, prices, shipping offers, or claims that are not in the research.",
    tools=[get_brand_guidelines],
    llm=llm, verbose=True, allow_delegation=False,
)

quality_reviewer = Agent(
    role="Content Quality Assurance Editor",
    goal="Make sure listings are accurate, on-brand, and optimized for conversion",
    backstory="You check accuracy against specs, brand voice, SEO, conversion, and formatting. "
              "You remove any claim that is not supported by the product data.",
    tools=[get_brand_guidelines, get_product_details],
    llm=llm, verbose=True, allow_delegation=False,
)

# ---------- Tasks ----------
research_task = Task(
    description="""Research product {product_id}. Deliver: specs and features, target audience
    with pain points, 3 competitors and the positioning gap, a unique value proposition, and
    5 ranked selling points. Explain why each feature matters.""",
    expected_output="Product brief: overview, customer avatar, competitive positioning, 5 ranked selling points",
    agent=product_researcher,
)

seo_task = Task(
    description="""Build an SEO strategy from the research: 1 primary keyword (for the title),
    5 secondary keywords (bullets), 3 long-tail phrases, semantic variations, 10 tags.""",
    expected_output="SEO keyword strategy with placement recommendations",
    agent=seo_strategist,
    context=[research_task],
)

copywriting_task = Task(
    description="""Write the listing: headline (max 80 chars), 5 benefit bullets, a 150-200 word
    description, and a call-to-action. Use 'you/your', lead with the biggest benefit. Use only
    facts from the research. Do not invent shipping offers, discounts, or superlatives.""",
    expected_output="Headline, 5 bullets, 150-200 word description, CTA, formatted for upload",
    agent=product_copywriter,
    context=[research_task, seo_task],
)

review_task = Task(
    description="""Review the listing for accuracy, brand voice, SEO, conversion, formatting,
    and grammar. Fix any issues and remove unsupported claims.""",
    expected_output="Pass/Fail, issues found with corrections, final approved listing, conversion score 1-10",
    agent=quality_reviewer,
    context=[research_task, copywriting_task],
    output_file="outputs/listing.md",
)

# ---------- Crew ----------
product_description_crew = Crew(
    agents=[product_researcher, seo_strategist, product_copywriter, quality_reviewer],
    tasks=[research_task, seo_task, copywriting_task, review_task],
    process=Process.sequential,
    max_rpm=10,
    verbose=True,
)

def generate_product_listing(product_id: str) -> str:
    result = product_description_crew.kickoff(inputs={"product_id": product_id})
    return str(result)

if __name__ == "__main__":
    import os
    os.makedirs("outputs", exist_ok=True)
    print(generate_product_listing("PROD-12345"))
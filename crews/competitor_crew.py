# competitor_crew.py
import json
import os
from crewai import Agent, Task, Crew, Process
from crewai.tools import tool
from config import llm

OUR_PRICE = 129.99

# ---------- Mock data (replace with CSV / real sources later) ----------
COMPETITORS = [
    {"name": "Brand A", "product": "Model A1", "current_price": 139.99, "previous_price": 139.99, "in_stock": True,  "promo": None},
    {"name": "Brand B", "product": "Model B1", "current_price": 169.99, "previous_price": 189.99, "in_stock": True,  "promo": "Spring sale"},
    {"name": "Brand C", "product": "Model C1", "current_price": 139.95, "previous_price": 139.95, "in_stock": True,  "promo": None},
    {"name": "Brand D", "product": "Model D1", "current_price": 159.95, "previous_price": 159.95, "in_stock": False, "promo": None},
    {"name": "Brand E", "product": "Model E1", "current_price": 164.99, "previous_price": 164.99, "in_stock": True,  "promo": None},
]

def price_snapshot() -> dict:
    """All numbers are computed in Python, never by the LLM."""
    rows = []
    for c in COMPETITORS:
        change = round(c["current_price"] - c["previous_price"], 2)
        pct = round(change / c["previous_price"] * 100, 1)
        rows.append({**c, "change": change, "change_pct": pct})
    prices = [c["current_price"] for c in COMPETITORS]
    return {
        "data_source": "MOCK SAMPLE DATA (not real market data)",
        "our_price": OUR_PRICE,
        "competitors": rows,
        "competitor_average": round(sum(prices) / len(prices), 2),
        "competitor_lowest": min(prices),
        "competitor_highest": max(prices),
        "our_gap_vs_average_pct": round((OUR_PRICE / (sum(prices) / len(prices)) - 1) * 100, 1),
    }


# ---------- Tools ----------
@tool("Competitor Price Tracker")
def track_competitor_prices(product_category: str) -> str:
    """Get competitor prices, price changes, promotions, stock status and market averages for a product category."""
    return json.dumps(price_snapshot(), indent=2)

@tool("Product Catalog Monitor")
def monitor_competitor_products(competitor: str) -> str:
    """Get new launches, discontinued items and inventory signals for a competitor name (e.g. 'Brand A')."""
    return json.dumps({
        "data_source": "MOCK SAMPLE DATA",
        "competitor": competitor,
        "new_products": [{"name": "Premium variant", "price": 159.99,
                          "positioning": "Premium tier, style-focused"}],
        "discontinued": [{"name": "Previous model", "clearance_price": 89.99}],
        "inventory_signals": ["Low stock in several sizes on one model"],
    }, indent=2)

@tool("Competitor Review Analyzer")
def analyze_competitor_reviews(competitor: str) -> str:
    """Get review sentiment, top praises and top complaints for a competitor name."""
    return json.dumps({
        "data_source": "MOCK SAMPLE DATA",
        "competitor": competitor,
        "average_rating": 4.3, "rating_trend": "slightly declining",
        "top_praises": ["Responsiveness", "Durability", "Style options"],
        "top_complaints": ["Long break-in period", "Narrow fit", "Price increase vs. old version"],
    }, indent=2)

@tool("Marketing Campaign Tracker")
def track_competitor_marketing(competitor: str) -> str:
    """Get a competitor's active campaigns, offers, channels and messaging themes."""
    return json.dumps({
        "data_source": "MOCK SAMPLE DATA",
        "competitor": competitor,
        "active_campaigns": [{"name": "Spring sale", "offer": "20% off",
                              "channels": ["Facebook", "Instagram", "Google", "Email"],
                              "theme": "Fresh start for spring"}],
        "email_frequency": "2-3 per week",
        "observations": ["Heavy spring promotion", "Higher email frequency"],
    }, indent=2)


# ---------- Agents ----------
price_tracker = Agent(
    role="Competitive Price Intelligence Analyst",
    goal="Identify pricing opportunities and threats from competitor prices",
    backstory="You spot price patterns and promotions and know that not every competitor "
              "drop needs matching. You use only tool data and quote numbers exactly.",
    tools=[track_competitor_prices], llm=llm, verbose=True, allow_delegation=False,
)

product_scout = Agent(
    role="Competitive Product Intelligence Scout",
    goal="Track competitor launches, discontinuations and inventory signals",
    backstory="You connect product moves to competitive strategy. You clearly separate "
              "facts from your own speculation and label speculation as such.",
    tools=[monitor_competitor_products], llm=llm, verbose=True, allow_delegation=False,
)

review_analyst = Agent(
    role="Competitor Customer Sentiment Analyst",
    goal="Find competitor weaknesses and unmet customer needs from their reviews",
    backstory="You look past star ratings to specific complaints and translate them into "
              "opportunities. You never invent counts or quotes.",
    tools=[analyze_competitor_reviews], llm=llm, verbose=True, allow_delegation=False,
)

marketing_monitor = Agent(
    role="Competitive Marketing Intelligence Analyst",
    goal="Decode competitor priorities from their campaigns and offers",
    backstory="You analyze campaign themes, channels and promotions. You do not state "
              "spend figures unless the tool provides them.",
    tools=[track_competitor_marketing], llm=llm, verbose=True, allow_delegation=False,
)

strategic_synthesizer = Agent(
    role="Competitive Strategy Synthesizer",
    goal="Turn all competitive intelligence into prioritized, actionable recommendations",
    backstory="You write short decision-ready briefs. You state that the underlying data is "
              "sample data when it is, and you flag assumptions.",
    llm=llm, verbose=True, allow_delegation=False,
)

# ---------- Tasks ----------
price_task = Task(
    description="""Analyze the competitive pricing landscape for {product_category}: competitor
    prices vs. ours, recent changes, active promotions, our position (premium/value/parity),
    and price-war risk. Use the exact numbers from the tool.""",
    expected_output="Price comparison table, notable changes, position assessment, suggested response",
    agent=price_tracker,
)

product_task = Task(
    description="""Check Brand A and Brand B for new launches, discontinuations and inventory
    signals in {product_category}. Explain implications for our product strategy.""",
    expected_output="Launches, discontinuation signals, inventory insights, implications",
    agent=product_scout,
)

sentiment_task = Task(
    description="""Analyze reviews for Brand A and Brand B in {product_category}. For each: sentiment
    trend, top complaints we could address, unmet needs, and messaging opportunities.""",
    expected_output="Per-competitor sentiment summary, complaints and our opportunity, unmet needs",
    agent=review_analyst,
)

marketing_task = Task(
    description="""Analyze the marketing of Brand B and Brand C for {product_category}: campaigns,
    channels, offers, messaging themes, and what they suggest about strategy.""",
    expected_output="Campaign summary, messaging themes, channel assessment, implications",
    agent=marketing_monitor,
)

synthesis_task = Task(
    description="""Write a strategic brief for leadership: 3-bullet executive summary, immediate
    threats, emerging opportunities, 5 prioritized recommendations, and a watch list. Mention
    that the data is sample data. Mark speculation as speculation.""",
    expected_output="Executive summary, threats, opportunities, 5 recommendations, watch list",
    agent=strategic_synthesizer,
    context=[price_task, product_task, sentiment_task, marketing_task],
    output_file="outputs/competitive_brief.md",
)

# ---------- Crew ----------
competitor_crew = Crew(
    agents=[price_tracker, product_scout, review_analyst, marketing_monitor, strategic_synthesizer],
    tasks=[price_task, product_task, sentiment_task, marketing_task, synthesis_task],
    process=Process.sequential,
    max_rpm=10,
    verbose=True,
)

def run_competitive_analysis(product_category: str) -> str:
    return str(competitor_crew.kickoff(inputs={"product_category": product_category}))


if __name__ == "__main__":
    os.makedirs("outputs", exist_ok=True)
    report = run_competitive_analysis("running shoes")
    print("\n" + "=" * 60 + "\nCOMPETITIVE INTELLIGENCE BRIEF\n" + "=" * 60)
    print(report)
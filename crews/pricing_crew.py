# pricing_crew.py
import json
import os
from crewai import Agent, Task, Crew, Process
from crewai.tools import tool
from config import llm

MIN_NET_MARGIN_PCT = 15.0   # hard floor, enforced in code, not by the LLM


# ---------- Plain helper (used by the tool AND the guardrail) ----------
def compute_margins(proposed_price: float) -> dict:
    cogs, inbound, fulfillment = 65.00, 3.50, 5.00
    payment = proposed_price * 0.029 + 0.30
    returns = proposed_price * 0.05
    marketing = proposed_price * 0.10
    total_cost = cogs + inbound + fulfillment + payment + returns + marketing
    net = proposed_price - total_cost
    return {
        "proposed_price": proposed_price,
        "total_cost": round(total_cost, 2),
        "net_margin": round(net, 2),
        "net_margin_pct": round(net / proposed_price * 100, 1),
        "break_even_price": round(total_cost, 2),
    }


# ---------- Tools (mock data) ----------
@tool("Competitor Price Monitor")
def get_competitor_prices(product_id: str) -> str:
    """Get current competitor prices, shipping, stock status and 7-day trend for a product ID."""
    return json.dumps({
        "product_id": product_id,
        "our_current_price": 129.99,
        "competitors": [
            {"name": "Competitor A", "price": 134.99, "shipping": "Free", "in_stock": True,
             "price_history_7d": [139.99, 139.99, 134.99, 134.99, 134.99, 134.99, 134.99]},
            {"name": "Competitor B", "price": 127.99, "shipping": "Free over $35", "in_stock": True,
             "price_history_7d": [129.99, 129.99, 127.99, 127.99, 127.99, 127.99, 127.99]},
            {"name": "Competitor C", "price": 139.99, "shipping": "$5.99", "in_stock": True,
             "price_history_7d": [139.99] * 7},
            {"name": "Competitor D", "price": 129.99, "shipping": "Free over $49", "in_stock": False,
             "price_history_7d": [129.99] * 7},
        ],
    }, indent=2)

@tool("Sales History Analyzer")
def get_sales_history(product_id: str) -> str:
    """Get 30-day sales, sales volume at different prices, demand elasticity, and inventory for a product ID."""
    return json.dumps({
        "product_id": product_id, "period": "Last 30 days",
        "total_units_sold": 847, "daily_average": 28.2,
        "price_performance": [
            {"price": 119.99, "avg_daily_sales": 42},
            {"price": 129.99, "avg_daily_sales": 28},
            {"price": 139.99, "avg_daily_sales": 18},
            {"price": 149.99, "avg_daily_sales": 11},
        ],
        "demand_elasticity": -1.8,
        "seasonal_factor": 1.2,
        "inventory": {"current_stock": 234, "days_of_supply": 8.3},
    }, indent=2)

@tool("Margin Calculator")
def calculate_margins(product_id: str, proposed_price: float) -> str:
    """Calculate cost breakdown, net margin and break-even price for a proposed selling price."""
    return json.dumps(compute_margins(proposed_price), indent=2)

@tool("Price History Database")
def get_price_history(product_id: str) -> str:
    """Get past price changes and their measured impact for a product ID."""
    return json.dumps({
        "product_id": product_id,
        "price_changes": [
            {"date": "2025-01-15", "old": 139.99, "new": 129.99, "impact": "+35% volume"},
            {"date": "2024-11-30", "old": 99.99, "new": 129.99, "impact": "volume normalized after 5 days"},
            {"date": "2024-11-28", "old": 129.99, "new": 99.99, "impact": "+280% volume (Black Friday)"},
        ],
        "insights": ["Price-sensitive (elasticity -1.8)", "$10 drops raise volume 30-40%"],
    }, indent=2)


# ---------- Agents ----------
competitor_monitor = Agent(
    role="Competitive Intelligence Analyst",
    goal="Monitor competitor prices and identify pricing opportunities and threats",
    backstory="You analyze price trends, promotional cycles and market positioning. "
              "The lowest price doesn't always win, so you also weigh shipping and availability. "
              "You use only the data returned by your tools.",
    tools=[get_competitor_prices], llm=llm, verbose=True, allow_delegation=False,
)

demand_analyst = Agent(
    role="Demand Forecasting Analyst",
    goal="Predict how price changes affect volume and revenue",
    backstory="You analyze price-volume relationships, seasonality, and inventory constraints. "
              "You show your calculations and never invent numbers.",
    tools=[get_sales_history], llm=llm, verbose=True, allow_delegation=False,
)

risk_analyst = Agent(
    role="Pricing Risk Analyst",
    goal="Identify risks of pricing decisions before they cause damage",
    backstory="You evaluate price-war risk, margin sustainability, brand perception and "
              "customer expectations. You are the voice of caution.",
    tools=[calculate_margins, get_price_history], llm=llm, verbose=True, allow_delegation=False,
)

pricing_strategist = Agent(
    role="Dynamic Pricing Strategist",
    goal="Recommend the price that balances profit, volume and market position",
    backstory="You believe price signals value. Every recommendation needs a clear rationale, "
              "and you never recommend a price whose net margin is below "
              f"{MIN_NET_MARGIN_PCT}%. You verify margins with the Margin Calculator.",
    tools=[calculate_margins], llm=llm, verbose=True, allow_delegation=False,
)

# ---------- Tasks ----------
competitive_task = Task(
    description="""Analyze the competitive pricing landscape for {product_id}: competitor prices,
    our position, shipping and stock factors, 7-day trends, opportunities and threats.""",
    expected_output="Price comparison, our market position, competitor moves, price-war risk",
    agent=competitor_monitor,
)

demand_task = Task(
    description="""Analyze demand and price sensitivity for {product_id}: sales at each price point,
    elasticity, seasonality, inventory. Estimate daily revenue for at least 3 price scenarios.""",
    expected_output="Elasticity summary, revenue estimates for 3+ prices, optimal price range",
    agent=demand_analyst,
    context=[competitive_task],
)

risk_task = Task(
    description="""Assess risks for candidate prices for {product_id}: competitive, margin, brand,
    customer behavior, operational. Use the Margin Calculator for each candidate price.""",
    expected_output="Risk score per price point, margin check, mitigation strategies",
    agent=risk_analyst,
    context=[competitive_task, demand_task],
)

recommendation_task = Task(
    description=f"""Give a final pricing recommendation for {{product_id}} with: recommended price,
    rationale, expected impact, implementation steps, KPIs to monitor. Verify the net margin with
    the Margin Calculator; it must be at least {MIN_NET_MARGIN_PCT}%. Mark every projection as an
    estimate. End with the line: RECOMMENDED_PRICE: <number only>""",
    expected_output="Recommendation with price, rationale, aggressive/conservative alternatives, "
                    "30-day estimate, KPIs, 2-3 sentence summary, final RECOMMENDED_PRICE line",
    agent=pricing_strategist,
    context=[competitive_task, demand_task, risk_task],
    output_file="outputs/pricing_recommendation.md",
)

# ---------- Crew ----------
pricing_crew = Crew(
    agents=[competitor_monitor, demand_analyst, risk_analyst, pricing_strategist],
    tasks=[competitive_task, demand_task, risk_task, recommendation_task],
    process=Process.sequential,
    max_rpm=10,
    verbose=True,
)


def guardrail_check(text: str) -> str:
    """Hard check in Python: never trust the LLM alone with margin rules."""
    for line in reversed(text.splitlines()):
        if line.strip().upper().startswith("RECOMMENDED_PRICE:"):
            try:
                price = float(line.split(":")[1].replace("$", "").strip())
            except ValueError:
                return "REVIEW NEEDED: could not parse the recommended price."
            m = compute_margins(price)
            if m["net_margin_pct"] < MIN_NET_MARGIN_PCT:
                return f"BLOCKED: ${price} gives {m['net_margin_pct']}% margin (min {MIN_NET_MARGIN_PCT}%)."
            return f"OK for human approval: ${price}, net margin {m['net_margin_pct']}%."
    return "REVIEW NEEDED: no RECOMMENDED_PRICE line found."


def get_pricing_recommendation(product_id: str) -> str:
    return str(pricing_crew.kickoff(inputs={"product_id": product_id}))


if __name__ == "__main__":
    os.makedirs("outputs", exist_ok=True)
    rec = get_pricing_recommendation("PROD-12345")
    print("\n" + "=" * 60 + "\nPRICING RECOMMENDATION\n" + "=" * 60)
    print(rec)
    print("\nGUARDRAIL:", guardrail_check(rec))
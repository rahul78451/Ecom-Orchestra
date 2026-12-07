# feedback_crew.py
import json
import os
from crewai import Agent, Task, Crew, Process
from crewai.tools import tool
from config import llm

SAFETY_KEYWORDS = ["overheat", "burning", "smoke", "fire", "hot while charging",
                    "injury", "injured", "burn", "shock", "hazard", "explod"]

# ---------- Mock data (replace with CSV / platform API later) ----------
REVIEWS = [
    {"id": "REV-001", "rating": 5, "platform": "Marketplace A",
     "text": "Incredible noise cancellation. I use them daily for work calls. Battery lasts a week."},
    {"id": "REV-002", "rating": 4, "platform": "Marketplace A",
     "text": "Great sound and ANC. After about 3 hours the ear cups feel tight. I have a larger head."},
    {"id": "REV-003", "rating": 2, "platform": "Marketplace A",
     "text": "Left earcup stopped producing sound after 2 months. Support said I'm outside the return window."},
    {"id": "REV-004", "rating": 1, "platform": "Direct Website",
     "text": "After 3 weeks the right earcup became extremely hot while charging and I smelled burning plastic. Safety hazard!"},
    {"id": "REV-005", "rating": 5, "platform": "Marketplace B",
     "text": "Perfect for remote work. ANC blocks almost everything and the mic is clear on video calls."},
    {"id": "REV-006", "rating": 3, "platform": "Marketplace A",
     "text": "Decent sound, okay noise cancellation. Expected better bass for the price. App is clunky."},
    {"id": "REV-007", "rating": 5, "platform": "Direct Website",
     "text": "Comfortable on long flights, battery lasted my whole trip. Wish a carrying case was included."},
    {"id": "REV-008", "rating": 4, "platform": "Marketplace A",
     "text": "Great headphones, but the box arrived crushed and the headband slightly bent."},
]
RESPONDED = {"REV-001", "REV-004"}   # reviews that already have a reply


# ---------- Plain-Python safety guardrail (does not depend on the LLM) ----------
def find_safety_reviews() -> list[dict]:
    return [r for r in REVIEWS if any(k in r["text"].lower() for k in SAFETY_KEYWORDS)]


# ---------- Tools ----------
@tool("Review Fetcher")
def fetch_product_reviews(product_id: str) -> str:
    """Get recent customer reviews (id, rating, platform, text) with a rating summary for a product ID."""
    avg = round(sum(r["rating"] for r in REVIEWS) / len(REVIEWS), 1)
    return json.dumps({"product_id": product_id, "total_reviews": len(REVIEWS),
                       "average_rating": avg, "reviews": REVIEWS}, indent=2)

@tool("Response Status Checker")
def check_existing_responses(product_id: str) -> str:
    """Show which review IDs already have a reply and which still need one, for a product ID."""
    return json.dumps({r["id"]: {"has_response": r["id"] in RESPONDED} for r in REVIEWS}, indent=2)

@tool("Brand Response Templates")
def get_response_templates(scenario_type: str) -> str:
    """Get a response template. scenario_type is one of: positive, negative_quality,
    negative_shipping, safety_critical, neutral_constructive."""
    templates = {
        "positive": "Warm and grateful. Thank them, mention what they praised.",
        "negative_quality": "Empathetic. Apologize, acknowledge the issue, offer support contact.",
        "negative_shipping": "Apologetic. Explain action taken, offer support contact.",
        "safety_critical": "Serious and urgent. Ask them to stop using the product and contact "
                           "the safety team. Do NOT promise exchanges, refunds, or admit fault. "
                           "Always route to a human.",
        "neutral_constructive": "Appreciative. Thank them for honest feedback, acknowledge valid points.",
    }
    return json.dumps({"scenario": scenario_type,
                       "guidance": templates.get(scenario_type, templates["positive"]),
                       "contact_placeholder": "[SUPPORT EMAIL]"}, indent=2)


# ---------- Agents ----------
review_collector = Agent(
    role="Review Collection Specialist",
    goal="Gather reviews, find which still need a reply, and flag urgent items",
    backstory="You organize reviews from all platforms, spot unanswered reviews, and flag "
              "safety issues for escalation. You use only the data your tools return.",
    tools=[fetch_product_reviews, check_existing_responses],
    llm=llm, verbose=True, allow_delegation=False,
)

sentiment_analyst = Agent(
    role="Customer Sentiment Analyst",
    goal="Classify sentiment, emotions, and themes in each review",
    backstory="You go beyond positive/negative: emotions, mentioned features and issues, "
              "and recurring patterns. You count mentions exactly and never inflate them.",
    llm=llm, verbose=True, allow_delegation=False,
)

insight_synthesizer = Agent(
    role="Customer Insight Strategist",
    goal="Turn review analysis into prioritized, actionable recommendations",
    backstory="You connect feedback to specific product and service actions, prioritized by "
              "customer impact. You only cite evidence from the reviews.",
    llm=llm, verbose=True, allow_delegation=False,
)

response_drafter = Agent(
    role="Customer Response Specialist",
    goal="Draft short, on-brand review replies that resolve issues",
    backstory="You personalize replies, acknowledge the specific issue, offer a concrete next "
              "step, and are never defensive. You never invent policies, phone numbers, or "
              "emails: use the placeholders [SUPPORT EMAIL] and [PHONE].",
    tools=[get_response_templates],
    llm=llm, verbose=True, allow_delegation=False,
)

# ---------- Tasks ----------
collection_task = Task(
    description="""Collect and organize reviews for {product_id}. Fetch the reviews, check which
    already have replies, flag any SAFETY-CRITICAL review (overheating, burning smell, injury)
    as URGENT ESCALATION, and rank the rest by priority (unreplied negative first).""",
    expected_output="Source breakdown, unreplied reviews, priority ranking, urgent escalations",
    agent=review_collector,
)

analysis_task = Task(
    description="""Analyze the collected reviews. Per review: sentiment, emotions, features or
    issues mentioned, urgency. Across reviews: common themes, recurring complaints, most praised
    features. Count mentions accurately from the actual review text.""",
    expected_output="Per-review sentiment table, theme counts, top 3 complaints, top 3 praises",
    agent=sentiment_analyst,
    context=[collection_task],
)

insights_task = Task(
    description="""Create: a 3-bullet executive summary, product insights, service insights
    (shipping, support, packaging), 5 prioritized recommendations, and trend alerts.""",
    expected_output="Insights report with summary, insights, 5 recommendations, trend alerts",
    agent=insight_synthesizer,
    context=[collection_task, analysis_task],
    output_file="outputs/feedback_insights.md",
)

response_task = Task(
    description="""Draft replies (under 100 words each) for reviews WITHOUT an existing reply.
    Safety issues: urgent, concerned tone, ask them to stop using the product and contact the
    safety team, no promises of refunds or fault. Quality and shipping complaints: empathetic,
    concrete next step. Positive and neutral: grateful and specific. Use placeholders for
    contact details. Mark safety drafts 'HUMAN REVIEW REQUIRED'.""",
    expected_output="Draft replies per unreplied review, escalation notes, priority order",
    agent=response_drafter,
    context=[collection_task, analysis_task],
    output_file="outputs/feedback_responses.md",
)

# ---------- Crew ----------
feedback_crew = Crew(
    agents=[review_collector, sentiment_analyst, insight_synthesizer, response_drafter],
    tasks=[collection_task, analysis_task, insights_task, response_task],
    process=Process.sequential,
    max_rpm=10,
    verbose=True,
)

def analyze_product_feedback(product_id: str) -> str:
    return str(feedback_crew.kickoff(inputs={"product_id": product_id}))


if __name__ == "__main__":
    os.makedirs("outputs", exist_ok=True)

    # Safety check runs in Python BEFORE the LLM, so it can never be skipped
    for r in find_safety_reviews():
        print(f"\n*** SAFETY ALERT: {r['id']} ({r['platform']}) -> send to Safety/Legal team ***")

    report = analyze_product_feedback("PROD-12345")
    print("\n" + "=" * 60 + "\nCUSTOMER FEEDBACK ANALYSIS\n" + "=" * 60)
    print(report)
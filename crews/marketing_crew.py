# marketing_crew.py
import json
import os
from crewai import Agent, Task, Crew, Process
from crewai.tools import tool
from config import llm

# Phrases that need substantiation: flagged in Python after the LLM runs
RISKY_CLAIMS = ["lightest", "best in class", "#1", "clinically", "proven",
                "prevents injury", "cures", "joint pain", "joints will thank"]
GOOGLE_HEADLINE_MAX = 30


# ---------- Tools (mock data) ----------
@tool("Campaign Brief")
def get_campaign_brief(campaign_id: str) -> str:
    """Get the campaign brief: goals, product, audience, brand voice, channels and offers."""
    return json.dumps({
        "campaign_id": campaign_id,
        "campaign_name": "Spring Running Launch",
        "objective": "Drive sales of CloudWalk Pro Running Shoes",
        "product": {
            "name": "CloudWalk Pro Running Shoes", "price": "$129.99",
            "key_features": ["CloudFoam cushioning", "8.5 oz weight",
                             "Reflective safety details", "Breathable mesh upper"],
            "unique_value_prop": "Lightweight cushioning for everyday runners",
        },
        "target_audience": {
            "primary": "Recreational runners, 28-45, health-conscious",
            "pain_points": ["Heavy shoes cause fatigue", "Safety concerns on evening runs"],
        },
        "brand_voice": {
            "tone": "Energetic, encouraging, expert but approachable",
            "avoid": ["Aggressive sales language", "Jargon", "Cliches", "Medical claims"],
        },
        "channels": ["Email", "Instagram", "TikTok", "Google Ads", "Facebook"],
        "offers": {"launch_discount": "15% off with code SPRINGRUN",
                   "free_shipping": "Orders over $75",
                   "returns": "60-day returns"},
    }, indent=2)

@tool("Channel Performance Data")
def get_channel_performance(channel: str) -> str:
    """Get best practices and limits for a channel: email, instagram, facebook or google_ads."""
    data = {
        "email": {"optimal_length": "150-200 words", "cta": "One clear CTA button",
                  "subject_max_chars": 50},
        "instagram": {"formats": ["Reels", "Carousel", "Stories"],
                      "hashtags": "5-10 relevant", "caption_hook": "first 125 characters"},
        "facebook": {"headline_max_chars": 40, "primary_text": "about 125 characters"},
        "google_ads": {"headline_max_chars": GOOGLE_HEADLINE_MAX, "description_max_chars": 90,
                       "tip": "Include price, offer and a clear CTA"},
    }
    return json.dumps(data.get(channel.lower(), {"note": "unknown channel"}), indent=2)

@tool("Competitor Ads Research")
def get_competitor_ads(category: str) -> str:
    """Get general competitor advertising themes and the differentiation opportunity for a category."""
    return json.dumps({
        "common_themes": ["Lightweight", "Cushioning", "Energy return"],
        "differentiation_opportunity": "Reflective safety features are underemphasized",
        "rule": "Do not name or directly compare to competitors",
    }, indent=2)


# ---------- Agents ----------
campaign_strategist = Agent(
    role="Marketing Campaign Strategist",
    goal="Build one cohesive campaign strategy and messaging framework for all channels",
    backstory="You start with the customer, define one core message that flexes across "
              "channels, and make every piece drive the campaign goal. You use only facts "
              "from the campaign brief.",
    tools=[get_campaign_brief], llm=llm, verbose=True, allow_delegation=False,
)

email_writer = Agent(
    role="Email Marketing Specialist",
    goal="Write emails that earn opens and clicks while feeling personal",
    backstory="You write to one person, give value before the ask, and use one clear CTA. "
              "You never invent offers, discounts, stats or product specs.",
    tools=[get_channel_performance], llm=llm, verbose=True, allow_delegation=False,
)

social_creator = Agent(
    role="Social Media Content Strategist",
    goal="Create social content that stops the scroll and builds community",
    backstory="You know each platform has its own language: stop the scroll first, sell "
              "second. You use only product facts from the brief and avoid health claims.",
    tools=[get_channel_performance], llm=llm, verbose=True, allow_delegation=False,
)

ad_copywriter = Agent(
    role="Performance Marketing Copywriter",
    goal="Write ad copy that drives clicks within each platform's character limits",
    backstory="Every word earns its place. You lead with benefit, create urgency without "
              "manipulation, and write multiple variations. You never exceed character limits "
              "and never make claims that are not in the brief.",
    tools=[get_channel_performance, get_competitor_ads],
    llm=llm, verbose=True, allow_delegation=False,
)

brand_editor = Agent(
    role="Brand Consistency Editor",
    goal="Make sure all content matches brand voice, the strategy, and the facts in the brief",
    backstory="You check voice, message alignment, grammar, platform fit, and compliance. "
              "You flag or remove any claim not supported by the campaign brief, including "
              "superlatives and health claims.",
    tools=[get_campaign_brief], llm=llm, verbose=True, allow_delegation=False,
)

# ---------- Tasks ----------
strategy_task = Task(
    description="""Develop the strategy for campaign {campaign_id}: one-sentence hook, 3-5 key
    messages with proof points taken from the brief, primary CTA, urgency drivers, and the angle
    for each channel.""",
    expected_output="Hook, key messages with proof points, CTAs, urgency drivers, channel angles",
    agent=campaign_strategist,
)

email_task = Task(
    description="""Write a 3-email sequence: (1) announcement, (2) social proof / benefits,
    (3) last chance. For each: subject line (max 50 chars) plus 2 A/B variations, preview text
    (max 90 chars), body (150-200 words), CTA button text. Do not invent customer quotes or
    statistics; for the social-proof email focus on product benefits.""",
    expected_output="3 emails with subject variations, preview text, body copy, CTA, send timing",
    agent=email_writer,
    context=[strategy_task],
)

social_task = Task(
    description="""Create 3 Instagram posts (visual concept, caption, 8-10 hashtags) and
    2 TikTok concepts (hook for the first 3 seconds, 15-30 second script, hashtags).
    Avoid health claims.""",
    expected_output="3 Instagram posts and 2 TikTok concepts with captions and hashtags",
    agent=social_creator,
    context=[strategy_task],
)

ads_task = Task(
    description=f"""Write 3 Google Search ads (3 headlines of max {GOOGLE_HEADLINE_MAX} characters
    and 2 descriptions of max 90 characters each) and 3 Facebook/Instagram ads (primary text
    around 125 characters, headline max 40 characters). Use the offers in the brief exactly as
    written. Cover emotional, logical and urgency angles.""",
    expected_output="3 Google ads and 3 Facebook/Instagram ads, with A/B testing priorities",
    agent=ad_copywriter,
    context=[strategy_task],
)

review_task = Task(
    description="""Review all content: brand voice, message alignment, grammar, platform fit,
    and claims. Compare every product claim and offer against the campaign brief. For each piece
    give Approved or Needs Revision with specific corrections.""",
    expected_output="Per-piece status, corrections, brand consistency score 1-10, readiness verdict",
    agent=brand_editor,
    context=[strategy_task, email_task, social_task, ads_task],
    output_file="outputs/campaign_review.md",
)

# ---------- Crew ----------
marketing_crew = Crew(
    agents=[campaign_strategist, email_writer, social_creator, ad_copywriter, brand_editor],
    tasks=[strategy_task, email_task, social_task, ads_task, review_task],
    process=Process.sequential,
    max_rpm=10,
    verbose=True,
)

def generate_campaign_content(campaign_id: str) -> dict:
    marketing_crew.kickoff(inputs={"campaign_id": campaign_id})
    return {
        "strategy": str(strategy_task.output),
        "email": str(email_task.output),
        "social": str(social_task.output),
        "ads": str(ads_task.output),
        "review": str(review_task.output),
    }


def scan_risky_claims(text: str) -> list[str]:
    """Plain-Python check: list risky phrases found in the generated content."""
    lower = text.lower()
    return [c for c in RISKY_CLAIMS if c in lower]


if __name__ == "__main__":
    os.makedirs("outputs", exist_ok=True)
    content = generate_campaign_content("CAMP-SPRING-001")

    # Save each part so a human can review it
    for name, text in content.items():
        with open(f"outputs/campaign_{name}.md", "w", encoding="utf-8") as f:
            f.write(text)

    print("\n" + "=" * 60 + "\nMARKETING CAMPAIGN REVIEW\n" + "=" * 60)
    print(content["review"])

    all_text = "\n".join(content[k] for k in ("email", "social", "ads"))
    flagged = scan_risky_claims(all_text)
    print("\nCLAIM CHECK:",
          f"needs human review, found: {flagged}" if flagged else "no risky phrases found")
    print("Content saved to the outputs/ folder. Do not publish without human approval.")
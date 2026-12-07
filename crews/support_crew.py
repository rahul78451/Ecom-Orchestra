# support_crew.py
import json
import os
from crewai import Agent, Task, Crew, Process
from crewai.tools import tool
from config import llm

# ---------- Tools (mock data; replace with your order system) ----------
@tool("Order Status Lookup")
def get_order_status(order_id: str) -> str:
    """Get order status, shipping method and tracking state for an order ID like '12345'."""
    return json.dumps({
        "data_source": "MOCK SAMPLE DATA",
        "order_id": order_id,
        "status": "processing",
        "shipping_method": "express",
        "days_since_order": 5,
        "note": "Delayed at warehouse. Express shipping fee may be refundable per policy.",
    }, indent=2)

@tool("Price Match Policy")
def get_price_match_policy(question: str) -> str:
    """Get the store's price-match and price-adjustment policy."""
    return json.dumps({
        "data_source": "MOCK SAMPLE POLICY (replace with your real policy)",
        "price_adjustment_window_days": 14,
        "requires_human_approval": True,
        "rule": "Agents may explain the policy but must not approve refunds themselves.",
    }, indent=2)

# ---------- Specialist agents ----------
shipping_expert = Agent(
    role="Shipping Specialist",
    goal="Report order and delivery status accurately",
    backstory="You answer shipping questions using only the Order Status tool. "
              "If data is missing, say so instead of guessing.",
    tools=[get_order_status], llm=llm, verbose=True, allow_delegation=False,
)

pricing_expert = Agent(
    role="Pricing Policy Specialist",
    goal="Explain price-adjustment and price-match policy accurately",
    backstory="You explain policy from the Price Match Policy tool. You never approve "
              "refunds yourself; you state what a human agent must approve.",
    tools=[get_price_match_policy], llm=llm, verbose=True, allow_delegation=False,
)

support_expert = Agent(
    role="Customer Support Specialist",
    goal="Write empathetic, clear customer-facing replies",
    backstory="You turn specialist findings into a warm, concise reply. You never "
              "promise refunds, dates or outcomes that the specialists did not confirm.",
    llm=llm, verbose=True, allow_delegation=False,
)

# ---------- Manager (NOT in the agents list) ----------
customer_service_manager = Agent(
    role="Customer Service Manager",
    goal="Route each customer issue to the right specialists and combine their findings",
    backstory="You identify which expertise an issue needs, delegate to the specialists, "
              "and assemble one complete draft reply. You only include facts the "
              "specialists confirmed, and you flag anything that needs human approval.",
    llm=llm, verbose=True, allow_delegation=True,
)

# ---------- Task (no agent: the manager decides who works on it) ----------
resolve_customer_issue = Task(
    description="""Resolve this customer issue:

    {customer_issue}

    Delegate to the relevant specialists, then write a DRAFT reply. Use only confirmed facts.
    List separately any refund or exception that a human must approve.""",
    expected_output="Draft customer reply, plus a 'Needs human approval' list",
    output_file="outputs/support_reply.md",
)

# ---------- Hierarchical crew ----------
customer_service_crew = Crew(
    agents=[shipping_expert, pricing_expert, support_expert],  # manager is NOT here
    tasks=[resolve_customer_issue],
    process=Process.hierarchical,
    manager_agent=customer_service_manager,
    max_rpm=10,
    verbose=True,
)

RISKY_PROMISES = ["refund approved", "i guarantee", "will arrive by", "we will refund"]

if __name__ == "__main__":
    os.makedirs("outputs", exist_ok=True)
    result = str(customer_service_crew.kickoff(inputs={
        "customer_issue": (
            "I ordered a laptop 5 days ago (Order #12345) with express shipping. "
            "Tracking still says 'processing' and I need it by Friday. "
            "Also, it's now listed for $50 less. Can I get the difference refunded?"
        )
    }))
    print("\n" + "=" * 60 + "\nDRAFT REPLY (needs human approval)\n" + "=" * 60)
    print(result)
    found = [p for p in RISKY_PROMISES if p in result.lower()]
    print("\nPROMISE CHECK:", f"review these phrases: {found}" if found else "none found")
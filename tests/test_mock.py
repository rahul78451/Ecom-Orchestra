"""Fake Gemini for testing the agent conversation without spending API credits.
Run:  python test_mock.py
"""
import json
from agent_chat import run, SAMPLE_PRODUCT, SAMPLE_REVIEWS, LABEL


def _out(msgs, deliverable, price=None):
    return json.dumps({"messages": msgs, "deliverable": deliverable, "price_inr": price})


def mock_llm(prompt):
    if "You are the Reviews agent" in prompt:
        return _out([{"to": "all", "text": "Buyers like the soft cotton and the print. 2 reviews say sizes run small, 1 mentions fading.", "needs_reply": False}],
                    {"praise": ["Soft cotton", "Block print looks good"], "complaints": ["Sizes run small (2 reviews)", "Fading after washing (1 review)"], "safety": "none"})
    if "You are the Prices agent" in prompt:
        if "Can we offer a discount" in prompt:
            return _out([{"to": "marketing", "text": "Margin allows a launch offer of up to 5%.", "needs_reply": False}],
                        {"price_inr": 849, "reasoning": "Below all three competitors, 35% margin.", "discount_room": "Up to 5%"}, 849)
        if "Rejected" in prompt:
            return _out([{"to": "seo", "text": "Final price is 849.", "needs_reply": False},
                         {"to": "marketing", "text": "Price is 849. Ask me before promising any discount.", "needs_reply": False}],
                        {"price_inr": 849, "reasoning": "Below all three competitors.", "discount_room": "Ask first"}, 849)
        return _out([], {"price_inr": 500, "reasoning": "Cheap", "discount_room": "none"}, 500)
    if "You are the SEO copy agent" in prompt:
        title = "Handmade Cotton Kurti with Block Print" if "Your title is" in prompt else "Handmade Cotton Kurti with Hand Block Print, Soft Breathable Fabric for All Day Comfort"
        return _out([{"to": "marketing", "text": "Main message: soft cotton, honest sizing. Keywords: cotton kurti, block print.", "needs_reply": False}],
                    {"title": title, "bullets": ["100% cotton", "Hand block print", "Machine washable", "Size note: order one size up", "Breathable for summer"],
                     "description": "A soft, breathable cotton kurti.", "tags": ["cotton kurti", "block print"]})
    if "You are the Marketing agent" in prompt:
        return _out([{"to": "prices", "text": "Can we offer a discount of 10% at launch?", "needs_reply": True}],
                    {"email_subject": "Soft cotton, made to last", "email_body": "The lightest kurti you will own.",
                     "social_posts": ["New drop", "Block print, hand made"], "ad_headline": "Handmade cotton kurti"})
    return _out([], {})


if __name__ == "__main__":
    events = list(run(SAMPLE_PRODUCT, SAMPLE_REVIEWS, mock_llm))
    for e in events:
        if e["type"] == "message":
            print(f"[{LABEL[e['from']]} -> {LABEL[e['to']]}] {e['text']}")
        elif e["type"] == "guardrail":
            print(f"   CHECK {e['kind']}: {'ok' if e['ok'] else 'FLAG'}  {e['text']}")
    done = events[-1]["result"]
    kinds = [(e["kind"], e["ok"]) for e in events if e["type"] == "guardrail"]
    assert ("margin", False) in kinds, "margin guard should reject the 500 price"
    assert ("format", False) in kinds and done["format_ok"], "title was too long, then fixed"
    assert done["price_ok"] and done["price_inr"] == 849
    assert any(e["type"] == "message" and e["from"] == "prices" and e["to"] == "marketing" for e in events)
    assert ("claims", False) in kinds, "claim scan should flag 'lightest'"
    print("\nOK:", done["message_count"], "messages,", done["llm_calls"], "model calls. Margin loop, length fix, reply and claim scan all worked.")
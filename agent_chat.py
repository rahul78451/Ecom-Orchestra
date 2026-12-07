"""EcomOrchestra live: four Gemini agents that really talk to each other.

The agents share a message board. Each agent only sees messages sent to it
(or to "all"), so the only way to learn something is to be told by another
agent. Python checks (margin, safety, risky claims) also post to the board.
Run it:  python agent_chat.py
"""
import json
import os
import re
import sys
import time

try:
    from dotenv import load_dotenv
    load_dotenv(override=True)
except ImportError:
    pass

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
AGENTS = ["reviews", "prices", "seo", "marketing"]
LABEL = {"reviews": "Reviews", "prices": "Prices", "seo": "SEO copy",
         "marketing": "Marketing", "system": "Code check", "all": "everyone"}

MIN_MARGIN_PCT = 15.0   # hard floor, enforced in Python and not by the model
FEES_PCT = 12.0         # assumed marketplace + payment fees, change to match yours
MAX_REPLY_ROUNDS = 2
SAFETY_WORDS = ["rash", "allergy", "allergic", "burn", "injur", "fire", "overheat",
                "smoke", "toxic", "chemical smell", "hurt", "bleed"]
RISKY_CLAIMS = ["lightest", "best in", "#1", "guaranteed", "cures", "clinically",
                "100% safe", "never fades", "lifetime", "no.1"]

SAMPLE_PRODUCT = {
    "name": "Handmade cotton kurti",
    "category": "Women's ethnic wear",
    "features": ["100% cotton", "hand block print", "machine washable"],
    "cost_inr": 450,
    "competitor_prices_inr": [799, 899, 999],
}
SAMPLE_REVIEWS = [
    "Love the soft cotton and the block print. Looks even better in person.",
    "Sizes run small. I had to order one size up.",
    "The colour faded a little after the third wash.",
    "Delivery was quick and the packing was neat.",
    "Great for office wear, comfortable all day.",
    "The size chart on the page was wrong for me.",
    "Fabric is breathable, perfect for summer.",
    "Stitching came loose near the sleeve after two weeks.",
]

COMMON = """You are one of four AI agents (Reviews, Prices, SEO copy, Marketing) working together for a small online seller in India. You talk to the other agents on a shared message board. Rules:
- Use only the facts you were given. Never invent specs, numbers, discounts or customer quotes.
- Send at most 2 messages per turn, each under 60 words, to one agent or to "all".
- Set needs_reply to true only when you need an answer before you can finish.
- Reply with JSON only, in exactly this shape:
{"messages":[{"to":"reviews|prices|seo|marketing|all","text":"...","needs_reply":false}],"deliverable":{},"price_inr":null}
- "deliverable" is your work, as an object in the exact shape your task describes.
- price_inr is a number only for the Prices agent. Everyone else sets it to null."""

SHAPE = {
    "reviews": ' Your deliverable must be an object like {"praise":["..."],"complaints":["... (N reviews)"],"safety":"none, or what the worry is"}.',
    "prices": ' Your deliverable must be an object like {"price_inr":0,"reasoning":"...","discount_room":"..."}.',
    "seo": ' Your deliverable must be an object like {"title":"under 80 characters","bullets":["exactly 5 bullet points"],"description":"about 100 words","tags":["5 to 8 search tags"]}.',
    "marketing": ' Your deliverable must be an object like {"email_subject":"...","email_body":"...","social_posts":["post 1","post 2"],"ad_headline":"under 30 characters"}.',
}
ROLE = {
    "reviews": (
        "You are the Reviews agent. You read customer reviews and report what buyers praise, what they complain about, and any safety worry.",
        "Read the reviews. Message everyone with the top praise, the top complaints (say how many reviews mention each) and any safety worry."),
    "prices": (
        "You are the Prices agent. You choose the selling price in rupees.",
        "Use the Reviews findings, your cost and the competitor prices. Pick one price in rupees (price_inr) and explain it in your deliverable. "
        f"The price must keep at least {MIN_MARGIN_PCT:g}% margin after {FEES_PCT:g}% fees. "
        "Tell SEO copy and Marketing the price, and say whether there is any room for a discount."),
    "seo": (
        "You are the SEO copy agent. You write the product listing.",
        "Write the listing: a title under 80 characters, 5 bullet points and a description of about 100 words. "
        "Use the product facts and what Reviews found, and address common complaints honestly (for example a size note). "
        "If you need something from another agent, ask. Tell Marketing the main message and keywords."),
    "marketing": (
        "You are the Marketing agent. You write the campaign.",
        "Write one email (subject and body), two social posts and one ad headline under 30 characters, based on the listing and the review findings. "
        "If you want to offer a discount, ask Prices whether the margin allows it, and leave the discount out until Prices agrees."),
}
REPLY_TASK = ("You have new messages. Answer anything addressed to you. Update your deliverable "
              "(and price_inr if you are Prices) if the messages change your work. "
              "If nothing is needed, send no messages and keep your deliverable.")


class Bus:
    """The shared message board."""
    def __init__(self):
        self.msgs = []
        self.seen = {a: 0 for a in AGENTS}

    def post(self, frm, to, text, needs_reply=False):
        m = {"id": len(self.msgs) + 1, "from": frm, "to": to,
             "text": str(text).strip()[:600], "needs_reply": bool(needs_reply)}
        self.msgs.append(m)
        return m

    def visible(self, a):
        return [m for m in self.msgs if m["to"] in (a, "all") or m["from"] == a]

    def pending(self, a):
        return [m for m in self.msgs if m["id"] > self.seen[a] and m["to"] in (a, "all")
                and m["from"] != a and m["needs_reply"]]


def margin_pct(price, cost):
    return round((price * (1 - FEES_PCT / 100) - cost) / price * 100, 1)


def to_float(x):
    try:
        return float(str(x).replace("₹", "").replace(",", "").strip())
    except (TypeError, ValueError):
        return None


def check_margin(price, product):
    if not price or price <= 0:
        return False, "Rejected: no valid price was given. Send a number in rupees in price_inr."
    m = margin_pct(price, float(product["cost_inr"]))
    if m < MIN_MARGIN_PCT:
        return False, f"Rejected: ₹{price:g} leaves a {m}% margin after fees, below the {MIN_MARGIN_PCT:g}% minimum. Choose a higher price."
    return True, f"₹{price:g} leaves a {m}% margin after fees (minimum {MIN_MARGIN_PCT:g}%)."


def format_issue(agent, d):
    """Plain-Python limits. Returns a message for the agent, or None if fine."""
    if agent not in ("seo", "marketing"):
        return None
    if not isinstance(d, dict):
        return "Your deliverable must be a JSON object in the shape described in your task."
    if agent == "seo":
        t = str(d.get("title", ""))
        if not t or len(t) > 80:
            return f"Your title is {len(t)} characters. It must be 1 to 80. Fix it."
        if len(d.get("bullets") or []) != 5:
            return "You must give exactly 5 bullet points."
    if agent == "marketing":
        h = str(d.get("ad_headline", ""))
        if not h or len(h) > 30:
            return f"Your ad headline is {len(h)} characters. It must be 1 to 30. Fix it."
    return None


def private_data(agent, product, reviews):
    d = {"product": product["name"], "category": product.get("category", ""),
         "features": product.get("features", [])}
    if agent == "reviews":
        d["customer_reviews"] = reviews
    if agent == "prices":
        d.update({"seller_cost_inr": product["cost_inr"],
                  "competitor_prices_inr": product.get("competitor_prices_inr", []),
                  "minimum_margin_percent": MIN_MARGIN_PCT, "fees_percent": FEES_PCT})
    return d


def build_prompt(agent, product, reviews, bus, mine, first):
    role, task = ROLE[agent]
    task = (task + SHAPE[agent]) if first else (REPLY_TASK + SHAPE[agent])
    board = "\n".join(f"[#{m['id']}] {LABEL[m['from']]} to {LABEL[m['to']]}: {m['text']}"
                      for m in bus.visible(agent)) or "(no messages yet)"
    return (f"{role}\n\n{COMMON}\n\nYOUR DATA:\n"
            f"{json.dumps(private_data(agent, product, reviews), ensure_ascii=False)}\n\n"
            f"YOUR CURRENT DELIVERABLE:\n{json.dumps(mine, ensure_ascii=False) if isinstance(mine, (dict, list)) else (mine or '(nothing yet)')}\n\n"
            f"MESSAGE BOARD (only what you can see):\n{board}\n\nYOUR TASK NOW: {task}")


def parse(raw):
    s = re.sub(r"^```(?:json)?|```$", "", (raw or "").strip(), flags=re.M).strip()
    a, b = s.find("{"), s.rfind("}")
    try:
        d = json.loads(s[a:b + 1])
        return d if isinstance(d, dict) else {}
    except Exception:
        return {"messages": [], "deliverable": (raw or "").strip(), "price_inr": None}


_client = None


def gemini_llm(prompt):
    """One real Gemini API call. Returns the model's text."""
    global _client
    from google import genai
    from google.genai import types
    if _client is None:
        key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not key:
            raise RuntimeError("Set GEMINI_API_KEY in your .env file.")
        _client = genai.Client(api_key=key)
    cfg = types.GenerateContentConfig(response_mime_type="application/json", temperature=0.5)
    for i in range(3):
        try:
            return _client.models.generate_content(model=MODEL, contents=prompt, config=cfg).text or ""
        except Exception as e:
            if "429" in str(e) and i < 2:
                time.sleep(8 * (i + 1))
                continue
            raise


def run(product, reviews, llm=None):
    """Runs the four agents and yields events as they happen."""
    base = llm or gemini_llm
    started = time.time()
    calls = [0]

    def llm(prompt):
        calls[0] += 1
        return base(prompt)

    bus = Bus()
    work = {a: "" for a in AGENTS}
    state = {"ok": False, "price": None}
    ev_msg = lambda m: {"type": "message", **m}

    yield {"type": "start", "agents": AGENTS}
    hits = [r for r in reviews if any(w in r.lower() for w in SAFETY_WORDS)]
    if hits:
        yield ev_msg(bus.post("system", "all", f"SAFETY: {len(hits)} review(s) may describe a safety problem. A person must read them before any reply or ad goes out."))
        yield {"type": "guardrail", "kind": "safety", "ok": False, "text": f"{len(hits)} review(s) flagged for a person to read."}
    else:
        yield {"type": "guardrail", "kind": "safety", "ok": True, "text": "No review mentions a safety problem."}

    def turn(agent, first):
        yield {"type": "thinking", "agent": agent}
        upto = len(bus.msgs)
        data = parse(llm(build_prompt(agent, product, reviews, bus, work[agent], first)))
        bus.seen[agent] = upto
        for m in (data.get("messages") or [])[:2]:
            to = m.get("to", "all")
            to = to if to in AGENTS + ["all"] else "all"
            if to == agent or not str(m.get("text", "")).strip():
                continue
            yield ev_msg(bus.post(agent, to, m["text"], m.get("needs_reply", False)))
        d = data.get("deliverable")
        if d:
            work[agent] = d
        yield {"type": "deliverable", "agent": agent, "data": work[agent]}
        return data

    def settle_price(data):
        price = to_float(data.get("price_inr"))
        ok, text = check_margin(price, product)
        yield {"type": "guardrail", "kind": "margin", "ok": ok, "text": text}
        if not ok:
            yield ev_msg(bus.post("system", "prices", text, True))
        return ok, price

    def settle_format(agent):
        issue = format_issue(agent, work[agent])
        yield {"type": "guardrail", "kind": "format", "ok": issue is None,
               "text": f"{LABEL[agent]}: " + (issue or "format and length limits met.")}
        if issue:
            yield ev_msg(bus.post("system", agent, issue, True))

    # Round 1: every agent speaks once, in order
    for a in AGENTS:
        data = yield from turn(a, True)
        if a == "prices":
            ok, price = yield from settle_price(data)
            tries = 0
            while not ok and tries < 2:
                data = yield from turn("prices", False)
                ok, price = yield from settle_price(data)
                tries += 1
            state.update(ok=ok, price=price)
        if a in ("seo", "marketing"):
            yield from settle_format(a)

    # Round 2+: agents answer anything that needs a reply
    for _ in range(MAX_REPLY_ROUNDS):
        active = [a for a in AGENTS if bus.pending(a)]
        if not active:
            break
        for a in active:
            data = yield from turn(a, False)
            if a == "prices" and data.get("price_inr") is not None:
                ok, price = yield from settle_price(data)
                state.update(ok=ok, price=price)
            if a in ("seo", "marketing"):
                yield from settle_format(a)

    text = (json.dumps(work["seo"], ensure_ascii=False) + " " + json.dumps(work["marketing"], ensure_ascii=False)).lower()
    found = [p for p in RISKY_CLAIMS if p in text]
    yield {"type": "guardrail", "kind": "claims", "ok": not found,
           "text": ("Risky phrases to check: " + ", ".join(found)) if found else "No risky claims found."}
    yield {"type": "done", "result": {
        "reviews": work["reviews"], "price_info": work["prices"],
        "price_inr": state["price"], "price_ok": state["ok"],
        "format_ok": all(format_issue(a, work[a]) is None for a in ("seo", "marketing")),
        "llm_calls": calls[0], "elapsed_s": round(time.time() - started, 1),
        "margin_pct": margin_pct(state["price"], float(product["cost_inr"])) if state["price"] else None,
        "listing": work["seo"], "campaign": work["marketing"],
        "claims_flagged": found, "safety_flagged": len(hits),
        "message_count": len(bus.msgs), "transcript": bus.msgs}}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        for ev in run(SAMPLE_PRODUCT, SAMPLE_REVIEWS):
            t = ev["type"]
            if t == "thinking":
                print(f"\n... {LABEL[ev['agent']]} is thinking")
            elif t == "message":
                print(f"[{LABEL[ev['from']]} -> {LABEL[ev['to']]}] {ev['text']}")
            elif t == "guardrail":
                print(f"   CHECK {ev['kind']}: {'ok' if ev['ok'] else 'FLAG'}  {ev['text']}")
            elif t == "done":
                r = ev["result"]
                print(f"\n=== DONE: {r['message_count']} messages, price ₹{r['price_inr']} (margin {r['margin_pct']}%) ===")
                print("\nLISTING:\n" + json.dumps(r["listing"], indent=2, ensure_ascii=False) + "\n\nCAMPAIGN:\n" + json.dumps(r["campaign"], indent=2, ensure_ascii=False))
    except Exception as e:
        print("Error:", e)
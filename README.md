<div align="center">

<!-- Animated Typing Header -->
<a href="https://ecom-orchestra-412375260200.asia-south1.run.app">
  <img src="https://readme-typing-svg.demolab.com?font=Poppins&weight=600&size=32&pause=1000&color=E8735A&center=true&vCenter=true&width=700&lines=EcomOrchestra+%F0%9F%9B%92;Multi-Agent+E-Commerce+Assistant;Powered+by+Google+Gemini+%26+FastAPI" alt="Typing SVG" />
</a>

<p align="center">
  <strong>Four specialist AI agents collaborate in real time to price, position, write, and market your products — with hard Python guardrails and human-in-the-loop approval.</strong>
</p>

<!-- Badges -->
<p align="center">
  <a href="https://ecom-orchestra-412375260200.asia-south1.run.app">
    <img src="https://img.shields.io/badge/Live%20App-Cloud%20Run-E8735A?style=for-the-badge&logo=googlecloud&logoColor=white" alt="Live App" />
  </a>
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Google%20Gemini-4285F4?style=for-the-badge&logo=google&logoColor=white" alt="Google Gemini" />
</p>

<h3>
  🚀 <a href="https://ecom-orchestra-412375260200.asia-south1.run.app">Try the Live App</a>
</h3>

</div>

---

## ✨ Overview

Running an online store means doing several different jobs for every product. **EcomOrchestra** gives each job to its own specialist AI agent, streams their live collaboration to your browser via **Server-Sent Events (SSE)**, enforces business rules in **Python code**, and lets you **approve and export** the final report as a **Word (`.doc`)** file.

> **Human-in-the-loop by design:** Nothing is published, repriced, or sent automatically. Every output is a draft for the seller to review.

---

## 🧠 How the Agents Work Together

<div align="center">
  <img src="https://readme-typing-svg.demolab.com?font=Poppins&weight=500&size=18&pause=1200&color=3FC6F0&center=true&vCenter=true&width=680&lines=1.+Reviews+scans+feedback+%26+safety+flags;2.+Prices+calculates+margin+%26+competitor+fit;3.+SEO+Copy+writes+title%2C+bullets+%26+tags;4.+Marketing+negotiates+discounts+%26+drafts+ads" alt="Agent Pipeline Animation" />
</div>

Each specialist agent has **one clear job**, **its own context**, and **real-time handoffs**. Instead of one overloaded prompt, the agents communicate on a shared message bus and stream every thought and message live to your browser via **Server-Sent Events (SSE)**.

### Real-Time Collaboration Sequence

```mermaid
sequenceDiagram
    autonumber
    actor Seller
    participant UI as Live Dashboard (SSE)
    participant R as ★ Reviews Agent
    participant P as ₹ Prices Agent
    participant S as ¶ SEO Copy Agent
    participant M as ↗ Marketing Agent
    participant G as 🛡️ Python Guardrails

    Seller->>UI: Submit product, cost, competitors & reviews
    UI->>R: Analyze customer reviews
    R-->>UI: Stream praise, complaints & safety status
    R->>P: Hand off customer value & sentiment
    P->>G: Check minimum 15% margin after 12% fees
    G-->>P: Margin verified ✅
    P-->>UI: Stream recommended price (₹) & discount room
    R->>S: Hand off real customer wording
    P->>S: Hand off approved price
    S->>G: Validate title (≤80 chars) & bullet count
    S-->>UI: Stream SEO title, 5 bullets, description & tags
    S->>M: Hand off product listing
    M->>P: Ask: Can we offer a launch discount?
    P-->>M: Reply with exact margin-safe discount room
    M->>G: Scan for risky claims & ad length limits
    M-->>UI: Stream email, social post & ad headline
    UI-->>Seller: Ready to Approve & Export (.doc)
```

### Detailed Agent Breakdown

<details open>
<summary><strong>#1 ★ Review Analysis Agent</strong> — Customer Sentiment & Safety Scanner</summary>

- **Receives:** Raw customer reviews (pasted text or uploaded CSV).
- **Does:** Separates genuine praise from recurring complaints and counts how many reviews mention each issue.
- **Passes on:** Real customer phrasing to **SEO Copy** and value perception to **Prices**.
- **Code Guardrail:** Python scans every review for safety-hazard keywords so no safety issue is ever missed.

</details>

<details open>
<summary><strong>#2 ₹ Pricing Strategy Agent</strong> — Margin-Safe Price Optimizer</summary>

- **Receives:** Seller cost, competitor prices, and customer sentiment from **Reviews**.
- **Does:** Recommends an optimal selling price (₹) and explains how much room exists for a promotional discount.
- **Passes on:** Approved price and margin room to **SEO Copy** and **Marketing**.
- **Code Guardrail:** Python enforces a strict **minimum 15% margin after 12% platform fees**.

</details>

<details open>
<summary><strong>#3 ¶ SEO Product Copy Agent</strong> — Conversion-Focused Listing Writer</summary>

- **Receives:** Product features, customer wording from **Reviews**, and price from **Prices**.
- **Does:** Crafts a scannable product title, 5 benefit-driven bullet points, a full description, and high-intent search tags.
- **Passes on:** The complete listing to **Marketing** so campaigns match the product page.
- **Code Guardrail:** Python validates title length (`≤ 80` characters) and listing structure.

</details>

<details open>
<summary><strong>#4 ↗ Marketing Campaign Agent</strong> — Multi-Channel Campaign Drafter</summary>

- **Receives:** The finished listing from **SEO Copy** and discount rules from **Prices**.
- **Does:** Coordinates with **Prices** on whether a discount is safe, then drafts an email subject & body, a social media post, and a short ad headline.
- **Passes on:** Final campaign drafts to the **Live Dashboard** for seller approval.
- **Code Guardrail:** Python checks ad headline length (`≤ 30` characters) and scans for risky or unverified claims.

</details>

---

## 🛡️ Safety Rules Stay in Code

AI models write and reason, while **deterministic Python code** enforces the rules that must never depend on a model's mood:

- **Minimum Margin Check:** Verifies the suggested price leaves at least a `15%` margin after `12%` fees.
- **Safety-Review Scan:** Flags any customer review mentioning safety hazards.
- **Format & Length Limits:** Validates character limits for SEO titles and ad headlines.
- **Risky-Claim Scan:** Flags unverified or risky marketing claims before you approve.

---

## 📁 Project Structure

```text
Ecom-Orchestra/
├── server.py              # FastAPI server, SSE streaming (/run), static file serving
├── agent_chat.py          # Multi-agent orchestration & Python guardrail checks
├── agents.py              # Agent definitions
├── tasks.py               # Task definitions
├── tools.py               # Custom tools
├── config.py              # Gemini LLM & environment configuration
├── main.py                # CLI entry point
├── crews/                 # Standalone crew modules
│   ├── competitor_crew.py
│   ├── feedback_crew.py
│   ├── marketing_crew.py
│   ├── pricing_crew.py
│   ├── product_description_crew.py
│   └── support_crew.py
├── tests/
│   └── test_mock.py       # Mock LLM for offline testing (ECOM_MOCK=1)
├── static/                # Frontend UI
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── Dockerfile             # Container config for Google Cloud Run
├── requirements.txt       # Python dependencies
└── .env.example           # Environment variable template
```

---

## 🚀 Run Locally

### 1. Clone & Install

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd YOUR_REPO
python -m venv .venv
```

Activate the virtual environment:
- **Windows (PowerShell):** `.venv\Scripts\Activate.ps1`
- **macOS / Linux:** `source .venv/bin/activate`

Install dependencies:
```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file from `.env.example` and add your Gemini API key:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### 3. Start the Server

```bash
uvicorn server:app --reload --port 8000
```

Open **http://127.0.0.1:8000** in your browser.

> **Tip:** To test without making Gemini API calls, set `ECOM_MOCK=1` before starting `uvicorn`.

---

## ☁️ Deploy to Google Cloud Run

```bash
gcloud run deploy ecom-orchestra \
  --source . \
  --region asia-south1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY=YOUR_ACTUAL_KEY
```

---

## 📄 Exportable Word Report

After reviewing and clicking **Approve** on any card, click **Download report (.doc)** to export a formatted Microsoft Word report containing:
- Suggested price & margin breakdown
- Approval status for each section
- Customer review insights, SEO listing, and marketing campaign
- All Python guardrail check results

---

<div align="center">
  <sub>Built with ❤️ using Python, FastAPI, Google Gemini, and Google Cloud Run</sub>
</div>

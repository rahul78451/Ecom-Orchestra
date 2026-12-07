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

```mermaid
flowchart LR
    U["Seller Input (Product, Cost, Competitors, Reviews)"] --> R["1. Review Analysis"]
    U --> P["2. Pricing Strategy"]
    R -->|Praise, Complaints & Safety| P
    R -->|Customer Wording| S["3. SEO Product Copy"]
    P -->|Approved Price & Margin| S
    S -->|Title, Bullets & Tags| M["4. Marketing Campaign"]
    M <-->|Discount Check| P
    R & P & S & M --> G["Python Code Guardrails"]
    G --> UI["Live Dashboard & Word (.doc) Export"]
```

### The Four Specialist Agents

| # | Agent | Role | Output |
|---|---|---|---|
| **#1** | **Review Analysis** | Reads customer reviews, groups praise & complaints, and flags potential safety issues. | Praise list, complaints list, safety flag |
| **#2** | **Pricing Strategy** | Suggests a competitive price from demand, competitor prices, and seller cost. | Recommended price (₹), margin %, discount room |
| **#3** | **SEO Product Copy** | Writes the product title, 5 bullet points, description, and search tags using real customer wording. | Title (≤80 chars), bullets, description, tags |
| **#4** | **Marketing Campaign** | Turns the listing and customer insights into email, social, and ad copy within channel limits. | Email subject & body, social post, ad headline |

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

# Q-Trust — Integrated QR Payment Protection MVP

Q-Trust combines QR decoding, URL/Quishing heuristics, UPI syntax checks, signed demo payment payloads, replay detection, explainable risk scoring, optional URL ML, optional LLM fraud triage, SQLite incident history, and an optional n8n webhook.

## What's integrated

| Capability | Implementation | Status |
|---|---|---|
| QR image decoding | OpenCV QRCodeDetector | Implemented |
| URL/Quishing signals | URL parsing + explainable heuristics | Implemented |
| UPI URI checks | Required-field/syntax validation | Implemented; not bank verification |
| Signed payment payload | HMAC-SHA256 demo signing and verification | Implemented; demo only |
| Replay detection | SQLite unique transaction IDs | Implemented; single-instance MVP |
| Risk engine | Deterministic SAFE / REVIEW / BLOCK | Implemented |
| URL ML | RandomForest training/evaluation script + optional model loader | Requires labelled CSV and training |
| AI Fraud Triage Agent | OpenAI structured output for severity, summary, escalation reason and recommended action | Requires API key |
| Agent safety | AI advisory only; deterministic verdict remains authoritative | Implemented |
| Audit trail | SQLite incident history | Implemented |
| n8n handoff | Optional POST webhook | Requires user's n8n workflow/webhook |
| Reference source code | Original projects and cookbook preserved in `reference_materials/` | Included |

## Run on Windows

```powershell
cd QTrust_Integrated
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
streamlit run app.py
```

Open the local URL shown by Streamlit.

## Enable the AI Fraud Triage Agent

1. Open `.env`.
2. Add your OpenAI API key to `OPENAI_API_KEY`.
3. Keep `QTRUST_LLM_MODEL=gpt-4o-mini` or set a model available to your API account.
4. Restart Streamlit.

The agent returns structured fields: severity, summary, escalation_reason, recommended_action, confidence and human_review_required. It is an analyst assistant, not an autonomous payment approver. If the key is missing or the API fails, the core scanner still works and reports AI triage as unavailable.

## Optional URL ML model

A trained model is **not included** because the uploaded QuishGuard source did not include its `data.csv` or `phishing_model.pkl`. This project supplies a safer training workflow with a train/test split and evaluation metrics.

Prepare a CSV with columns `url,label` where labels include `bad/good` (or `phishing/benign`, `1/0`), then run:

```powershell
python scripts/train_url_model.py path\to\data.csv
```

The output is `models/url_risk_model.pkl`. The application loads it if present. Only load model files you trained or trust. The ML output is advisory and cannot override hard security blocks.

## Optional n8n workflow

The supplied GenAI Fraud Triage workflow JSON is preserved at:

`reference_materials/AI-agent1/genai-fraud-triage-risk-orchestration/workflow/Phase 1 - Fraud Triage.json`

Import it into n8n, configure the required credentials and endpoints, activate it, then set `N8N_WEBHOOK_URL` in `.env` to the webhook URL that accepts Q-Trust incident JSON. The workflow may need node/version/credential adjustments in your n8n instance; it is not auto-activated by this Python app.

## Demo signed payment

```powershell
python scripts/create_demo_payload.py
```

Copy the printed JSON into the Streamlit payload box. The default secret is for local demonstration only. Change it in `.env` and regenerate the sample if you change it.

## Tests

```powershell
pytest -q
```

## Security boundaries — read before presenting

- HMAC uses a shared secret. It is not a bank/PSP public-key signature or proof of merchant identity.
- Merchant identity is not checked against an authoritative registry. A correctly signed demo payload is therefore still REVIEW.
- UPI parsing checks syntax only; it does not verify VPA ownership, bank status, or settlement.
- Replay protection uses a local SQLite database and is not distributed/production-grade.
- URL heuristics and ML are indicators, not proof. No DNS, browser, threat-intelligence or destination-page fetch is performed.
- The optional ML model is not bundled and must be trained with a representative, legally usable dataset. Validate precision, recall, F1, false-positive rate and PR-AUC before relying on it.
- The LLM can be wrong or unavailable. It must not authorize payments or override deterministic BLOCK/REVIEW results.
- `SAFE` means only that the checks implemented here did not detect configured indicators. It is not a guarantee.

This is a hackathon MVP, not a production banking security product.

## Project structure

```text
QTrust_Integrated/
├── app.py
├── qtrust/
│   ├── analyzers.py
│   ├── payments.py
│   ├── risk.py
│   ├── store.py
│   ├── ml.py
│   └── ai_agent.py
├── scripts/
│   ├── create_demo_payload.py
│   └── train_url_model.py
├── tests/
├── reference_materials/
│   ├── AI-agent1/       # GenAI Fraud Triage + n8n workflow
│   ├── ai-cookbook/     # agent, memory, tools, RAG, MCP and workflow examples
│   ├── no ag/           # SecurePay Shield
│   └── q/               # QuishGuard
└── README.md
```

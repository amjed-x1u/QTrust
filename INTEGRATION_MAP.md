# Integration map: supplied sources → Q-Trust

| Supplied source | Concepts reused | Where in Q-Trust |
|---|---|---|
| SecurePay Shield | QR security pipeline, URL features/signals, UPI parsing, risk scoring, SQLite history | `qtrust/analyzers.py`, `qtrust/risk.py`, `qtrust/store.py`, `app.py` |
| QuishGuard | QR decode, URL feature extraction, RandomForest direction | `app.py`, `qtrust/analyzers.py`, `qtrust/ml.py`, `scripts/train_url_model.py` |
| GenAI Fraud Triage | Deterministic score + LLM analyst + structured verdict + escalation rationale + webhook handoff | `qtrust/ai_agent.py`, `app.py`, preserved n8n JSON in `reference_materials/AI-agent1/` |
| AI Cookbook: agent building blocks | Intelligence, memory/audit context, tools/workflow separation, schema validation, deterministic control, recovery, human review | `qtrust/ai_agent.py`, `qtrust/store.py`, `qtrust/risk.py`, UI review warnings |
| AI Cookbook: workflow patterns / multi-agent / RAG / MCP | Kept as reference patterns for future extensions; not falsely presented as active runtime features | `reference_materials/ai-cookbook/` |

## Deliberate design choices
- The LLM does not calculate the authoritative risk score and cannot change SAFE/REVIEW/BLOCK.
- There is no active multi-agent swarm in the MVP. The integrated AI component is one bounded fraud-triage analyst. Multi-agent examples remain in the reference cookbook.
- RAG, MCP servers, vector databases, and persistent semantic memory are not enabled in the MVP. They remain preserved as source examples because a payment-security decision should not retrieve arbitrary knowledge without source controls.
- The original QuishGuard model artifact and dataset were not present in the uploaded archive. The new training script does not fabricate a model.
- The original n8n workflow is preserved; importing and configuring it in the user's n8n instance is a separate manual step.

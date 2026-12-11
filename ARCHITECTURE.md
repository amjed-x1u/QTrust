# Q-Trust Architecture

```text
QR image / pasted payload
          |
          v
   QR decoder (OpenCV)
          |
          v
   Payload classifier
   |       |       |
  URL    UPI URI  Signed JSON
   |       |       |
URL rules  Syntax  HMAC + expiry
   |       |       |
Optional ML|       Replay store
   +-------+-------+
           |
           v
   Deterministic Risk Engine
           |
     SAFE / REVIEW / BLOCK
           |
           +----> SQLite audit
           |
           +----> Optional LLM Fraud Triage Agent
           |       structured analyst report only
           |
           +----> Optional n8n webhook
```

## Agent design

The AI agent follows the cookbook's foundational pattern: intelligence, structured validation, control, recovery and human feedback. Deterministic Python performs security checks and routing. The LLM receives the evidence and produces a validated structured triage report. It cannot call payment APIs, mark merchants trusted, or change the deterministic verdict. API failure degrades gracefully to a no-AI result.

## Why ML is optional

The QuishGuard repository expects a local dataset and pickle artifact which were not present in the uploaded source archive. We therefore provide an explicit training pipeline rather than inventing a trained model. The training script uses a stratified holdout split and reports classification metrics.

## Trust model

The prototype deliberately does not equate HTTPS, a valid QR syntax, or an HMAC demo signature with merchant trust. Production deployment would require bank/PSP-controlled asymmetric signing keys, merchant onboarding/registry, key rotation/revocation, server-side transaction state, anti-replay coordination, threat-intelligence integration, privacy/security review and independent testing.

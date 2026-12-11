import os, json, time, requests, streamlit as st
from dotenv import load_dotenv
from qtrust.analyzers import analyze_url, parse_upi
from qtrust.payments import verify_payment
from qtrust.risk import calculate_risk
from qtrust.store import Store
from qtrust.ai_agent import triage_case
from qtrust.ml import predict_url
load_dotenv()
st.set_page_config(page_title="Q-Trust | QR Payment Protection",page_icon="🛡️",layout="wide")
st.title("🛡️ Q-Trust")
st.caption("QR payment risk analysis • deterministic security controls • optional AI fraud triage")
store=Store(os.getenv("QTRUST_DB_PATH","qtrust.db"))
secret=os.getenv("QTRUST_DEMO_SECRET","change-this-demo-secret")
def analyze(raw):
    raw=(raw or "").strip()
    if not raw: return None
    url_result=payment_result=upi_result=ml_result=None
    try:
        obj=json.loads(raw)
        if isinstance(obj,dict) and obj.get("type")=="qtrust_payment":
            payment_result=verify_payment(obj,secret)
    except Exception: obj=None
    if raw.lower().startswith("upi://"):
        upi_result=parse_upi(raw)
    elif raw.lower().startswith(("http://","https://")) or (obj is None and "." in raw and " " not in raw):
        url_result=analyze_url(raw)
        ml_result=predict_url(raw)
    replayed=False
    if payment_result and payment_result.get("transaction_id") and payment_result.get("signature_valid") and not payment_result.get("expired"):
        replayed=store.mark_seen(payment_result["transaction_id"])
    risk=calculate_risk(url_result,payment_result,upi_result,replayed,ml_result)
    case={"raw_content":raw,"url_analysis":url_result,"payment_validation":payment_result,
          "upi_validation":upi_result,"ml_analysis":ml_result,"replayed":replayed,"risk":risk}
    ai=triage_case(case)
    store.add_incident(risk["verdict"],risk["score"],case,ai)
    webhook=os.getenv("N8N_WEBHOOK_URL")
    if webhook:
        try: requests.post(webhook,json={"case":case,"ai_triage":ai},timeout=5)
        except Exception: pass
    return case,ai
tab1,tab2,tab3=st.tabs(["Scan & Analyze","Incident History","Architecture & Setup"])
with tab1:
    st.subheader("Inspect a QR code or paste its contents")
    uploaded=st.file_uploader("Upload QR image",type=["png","jpg","jpeg","webp"])
    raw=st.text_area("Or paste QR payload / URL / UPI URI / Q-Trust JSON",height=120,placeholder="https://example.com or upi://pay?... ")
    if uploaded:
        try:
            import cv2, numpy as np
            image=np.frombuffer(uploaded.getvalue(),np.uint8)
            decoded,_,_=cv2.QRCodeDetector().detectAndDecode(cv2.imdecode(image,cv2.IMREAD_COLOR))
            if decoded:
                st.success("QR decoded. Review the content below before analysis.")
                raw=decoded
            else: st.warning("No readable QR code found in this image.")
        except Exception as e: st.error(f"QR decoding unavailable: {e}")
    if st.button("Analyze safely",type="primary"):
        if not raw.strip(): st.warning("Upload a QR image or paste content first.")
        else:
            result=analyze(raw)
            if result:
                case,ai=result; risk=case["risk"]
                col1,col2,col3=st.columns(3)
                col1.metric("Verdict",risk["verdict"])
                col2.metric("Risk score",f'{risk["score"]}/100')
                col3.metric("AI triage",ai.get("status","not available"))
                st.subheader("Why this result?")
                for reason in risk["reasons"]: st.write("•",reason)
                with st.expander("Technical evidence",expanded=True):
                    st.json(case)
                st.subheader("AI Fraud Triage Agent")
                if ai.get("available"):
                    st.write("**Severity:**",ai["severity"])
                    st.write("**Summary:**",ai["summary"])
                    st.write("**Escalation reason:**",ai["escalation_reason"])
                    st.write("**Recommended action:**",ai["recommended_action"])
                    st.write("**Human review required:**",ai["human_review_required"])
                    st.info("AI output is advisory. It cannot override the deterministic verdict or execute payments.")
                else: st.info(ai.get("message","AI triage not configured."))
                if risk["verdict"] in ("BLOCK","REVIEW"):
                    st.warning("Human analyst review is required before any real-world payment action.")
with tab2:
    st.subheader("Recent incidents")
    rows=store.recent(100)
    if rows:
        st.dataframe([{"ID":r["id"],"Time":time.strftime("%Y-%m-%d %H:%M:%S",time.localtime(r["created_at"])),"Verdict":r["verdict"],"Score":r["score"]} for r in rows],use_container_width=True)
        with st.expander("View latest incident details"): st.json(rows[0])
    else: st.caption("No incidents recorded yet.")
with tab3:
    st.markdown("""
### Processing pipeline
1. QR image decoding (OpenCV) or manual payload input.
2. Payload classification: URL, UPI URI, or signed Q-Trust payment JSON.
3. Deterministic checks: URL signals, payment signature/expiry, UPI syntax and replay.
4. Optional RandomForest URL estimate (only if you train and provide a model file).
5. Deterministic risk engine produces SAFE / REVIEW / BLOCK.
6. Optional LLM Fraud Triage Agent creates structured analyst notes.
7. SQLite audit trail; optional n8n webhook for external workflow routing.

**Important:** SAFE means no configured indicator fired; it is not a guarantee that a QR or merchant is safe.
""")
    st.markdown("### Configuration")
    st.code("Copy .env.example to .env and set the values you need. OPENAI_API_KEY enables AI triage; N8N_WEBHOOK_URL enables optional n8n handoff.")
    st.markdown("### Source inspirations")
    st.write("SecurePay Shield, QuishGuard, GenAI Fraud Triage Risk Orchestration, and selected AI Cookbook patterns are preserved under `reference_materials/`.")

def calculate_risk(url_result=None,payment_result=None,upi_result=None,replayed=False,ml_result=None):
    score=0; reasons=[]; force_block=False
    if url_result:
        contribution=min(50,int(url_result.get("score",0))//2)
        score+=contribution
        for s in url_result.get("signals",[]):
            if s.get("triggered"): reasons.append(s.get("detail",s.get("name","URL risk")))
    if payment_result:
        if not payment_result.get("signature_valid",False):
            score+=65; force_block=True; reasons.append("Payment payload signature is invalid.")
        if payment_result.get("expired"):
            score+=65; force_block=True; reasons.append("Payment request has expired.")
        if payment_result.get("errors"):
            score+=15; reasons.extend(payment_result["errors"])
        score+=25; reasons.append("Merchant identity is not checked against an authoritative registry.")
    if upi_result and upi_result.get("is_upi"):
        score+=12; reasons.append(upi_result.get("warning","UPI payee identity is not verified."))
        if not upi_result.get("valid_syntax"): score+=20; reasons.extend(upi_result.get("errors",[]))
    if replayed:
        score+=80; force_block=True; reasons.append("Transaction ID has already been seen (possible replay).")
    if ml_result and ml_result.get("available"):
        # ML is advisory and bounded; deterministic hard blocks remain in force.
        score+=min(20,max(0,int(float(ml_result.get("risk_probability",0))*20)))
        reasons.append(f"Optional URL ML model risk estimate: {ml_result.get('risk_probability',0):.1%}.")
    score=min(100,score)
    verdict="BLOCK" if force_block or score>=60 else "REVIEW" if score>=25 else "SAFE"
    if not reasons: reasons.append("No configured risk indicators were triggered; this is not a safety guarantee.")
    return {"score":score,"verdict":verdict,"reasons":reasons}

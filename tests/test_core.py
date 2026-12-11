import time
from qtrust.analyzers import analyze_url,parse_upi
from qtrust.payments import sign_payload,verify_payment
from qtrust.risk import calculate_risk
from qtrust.store import Store
def payload():
    p={"type":"qtrust_payment","version":"1","transaction_id":"T-1","merchant_id":"M-1",
       "merchant_name":"Demo","payee":"demo@bank","amount":"12","currency":"DZD","expires_at":str(int(time.time())+60)}
    p["signature"]=sign_payload(p,"secret"); return p
def test_url_heuristic_detects_signals():
    r=analyze_url("http://192.0.2.1/login/verify")
    assert r["score"]>0
    assert any(s["triggered"] for s in r["signals"])
def test_valid_demo_signature_still_requires_merchant_review():
    r=verify_payment(payload(),"secret")
    assert r["signature_valid"] and r["valid"]
    assert calculate_risk(payment_result=r)["verdict"]=="REVIEW"
def test_tamper_invalidates_signature():
    p=payload(); p["amount"]="900"
    assert not verify_payment(p,"secret")["signature_valid"]
def test_expired_payment():
    p=payload(); p["expires_at"]=str(int(time.time())-10); p["signature"]=sign_payload(p,"secret")
    assert verify_payment(p,"secret")["expired"]
def test_upi_syntax():
    assert parse_upi("upi://pay?pa=abc%40bank&pn=Demo&am=10&tr=TX1")["valid_syntax"]
def test_replay_blocks():
    assert calculate_risk(replayed=True)["verdict"]=="BLOCK"
def test_store_replay(tmp_path):
    s=Store(str(tmp_path/"test.db"))
    assert not s.mark_seen("TX")
    assert s.mark_seen("TX")
def test_invalid_signature_blocks():
    r=verify_payment(payload(),"wrong")
    assert calculate_risk(payment_result=r)["verdict"]=="BLOCK"

import json, hmac, hashlib, time
REQUIRED=("type","version","transaction_id","merchant_id","merchant_name","payee","amount","currency","expires_at")
def canonical(payload):
    data={k:v for k,v in payload.items() if k!="signature"}
    return json.dumps(data,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sign_payload(payload,secret):
    return hmac.new(secret.encode(),canonical(payload),hashlib.sha256).hexdigest()
def verify_payment(payload,secret,now=None):
    errors=[]
    for k in REQUIRED:
        if k not in payload: errors.append(f"Missing field: {k}")
    if errors: return {"valid":False,"signature_valid":False,"expired":False,"errors":errors}
    try: amount=float(payload["amount"])
    except Exception: amount=0
    if amount<=0: errors.append("Amount must be positive.")
    if payload.get("type")!="qtrust_payment": errors.append("Unsupported payload type.")
    if payload.get("version")!="1": errors.append("Unsupported payload version.")
    now=int(now if now is not None else time.time())
    try: expired=int(payload["expires_at"])<now
    except Exception: expired=True; errors.append("Invalid expiry timestamp.")
    expected=sign_payload(payload,secret)
    supplied=str(payload.get("signature",""))
    sig_ok=bool(supplied) and hmac.compare_digest(expected,supplied)
    if not sig_ok: errors.append("Invalid or missing HMAC signature.")
    return {"valid":not errors and sig_ok and not expired,"signature_valid":sig_ok,
            "expired":expired,"errors":errors,"transaction_id":str(payload["transaction_id"]),
            "merchant_id":str(payload["merchant_id"]),"amount":amount,"currency":str(payload["currency"]),
            "merchant_name":str(payload["merchant_name"]),"payee":str(payload["payee"]),
            "warning":"Demo HMAC shared-secret signature; not bank-grade merchant authentication."}

import os, json, time, sys
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from qtrust.payments import sign_payload
secret=os.getenv("QTRUST_DEMO_SECRET","change-this-demo-secret")
payload={"type":"qtrust_payment","version":"1","transaction_id":"QT-DEMO-0001",
"merchant_id":"DEMO-MERCHANT-01","merchant_name":"Demo Store","payee":"demo@bank",
"amount":"125.00","currency":"DZD","expires_at":str(int(time.time())+600)}
payload["signature"]=sign_payload(payload,secret)
print(json.dumps(payload,ensure_ascii=False,indent=2))

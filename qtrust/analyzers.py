import re, ipaddress
from urllib.parse import urlsplit, parse_qs
from dataclasses import dataclass, asdict

SHORTENERS={"bit.ly","tinyurl.com","t.co","goo.gl","ow.ly","is.gd","cutt.ly","rb.gy"}
SUSPICIOUS={"verify","secure","update","confirm","login","signin","kyc","refund","cashback","urgent","prize","winner","account-locked"}
BRANDS={"sbi":"onlinesbi.sbi","hdfc":"hdfcbank.com","icici":"icicibank.com","axis":"axisbank.com",
        "paytm":"paytm.com","phonepe":"phonepe.com","googlepay":"pay.google.com","amazon":"amazon.com"}

@dataclass
class Signal:
    name: str
    triggered: bool
    weight: int
    detail: str

def url_features(raw):
    raw=(raw or "").strip()
    candidate=raw if "://" in raw else "http://"+raw
    p=urlsplit(candidate)
    host=(p.hostname or "").lower()
    try: ipaddress.ip_address(host); is_ip=True
    except ValueError: is_ip=False
    return {"url_length":len(raw),"dots":host.count("."),"at_count":raw.count("@"),
            "hyphens":host.count("-"),"https":int(p.scheme.lower()=="https"),
            "digits":sum(c.isdigit() for c in raw),"is_ip":int(is_ip),
            "subdomains":max(0,len(host.split("."))-2),"host":host,"scheme":p.scheme.lower(),
            "username":bool(p.username or p.password),"query_length":len(p.query)}

def analyze_url(raw):
    f=url_features(raw); host=f["host"]; low=(raw or "").lower()
    signals=[
      Signal("non_https",f["scheme"]!="https",8,"The link does not use HTTPS; HTTPS alone would not prove legitimacy."),
      Signal("ip_host",bool(f["is_ip"] and host),22,"The URL uses an IP address instead of a domain."),
      Signal("userinfo",f["username"],25,"The URL contains user-info credentials before the host."),
      Signal("shortener",host in SHORTENERS,12,"A URL shortener hides the final destination."),
      Signal("many_subdomains",f["subdomains"]>=3,10,"The hostname has an unusually deep subdomain chain."),
      Signal("many_hyphens",f["hyphens"]>=3,8,"The hostname contains several hyphens."),
      Signal("suspicious_keyword",any(k in low for k in SUSPICIOUS),10,"The URL contains a credential/payment urgency keyword."),
      Signal("long_url",f["url_length"]>100,6,"The URL is unusually long."),
    ]
    for brand,official in BRANDS.items():
        mentioned=brand in low
        if mentioned and host and not (host==official or host.endswith("."+official)):
            signals.append(Signal("possible_brand_impersonation",True,25,
                f"The URL mentions {brand} but the host is not {official}."))
            break
    return {"url":raw,"features":f,"signals":[asdict(s) for s in signals],
            "score":min(100,sum(s.weight for s in signals if s.triggered))}

def parse_upi(raw):
    p=urlsplit(raw)
    if p.scheme.lower()!="upi" or p.netloc.lower()!="pay":
        return {"is_upi":False,"valid_syntax":False,"errors":["Not a UPI pay URI."]}
    q=parse_qs(p.query)
    pa=(q.get("pa") or [""])[0]; pn=(q.get("pn") or [""])[0]
    am=(q.get("am") or [""])[0]; tr=(q.get("tr") or [""])[0]
    errors=[]
    if not pa: errors.append("Missing payee address (pa).")
    if not pn: errors.append("Missing payee name (pn).")
    try:
        if float(am)<=0: errors.append("Amount must be positive.")
    except Exception: errors.append("Missing or invalid amount (am).")
    if not tr: errors.append("Missing transaction reference (tr).")
    return {"is_upi":True,"valid_syntax":not errors,"payee_address":pa,"payee_name":pn,
            "amount":am,"transaction_ref":tr,"errors":errors,
            "warning":"Syntax validation only; this does not verify the payee with a bank or PSP."}

"""Optional RandomForest URL classifier. No trained model is bundled unless you train one."""
import os, pickle
from .analyzers import url_features
MODEL_PATH=os.getenv("QTRUST_ML_MODEL","models/url_risk_model.pkl")
def predict_url(raw):
    if not os.path.exists(MODEL_PATH): return {"available":False,"status":"model_not_found"}
    try:
        with open(MODEL_PATH,"rb") as f: model=pickle.load(f)  # Only load trusted, locally-created artifacts.
        fts=url_features(raw)
        vector=[[fts[k] for k in ("url_length","dots","at_count","hyphens","https","digits","is_ip","subdomains","query_length")]]
        probs=model.predict_proba(vector)[0]
        classes=list(model.classes_)
        bad_index=classes.index(1) if 1 in classes else -1
        return {"available":True,"risk_probability":float(probs[bad_index]),"label":"phishing" if probs[bad_index]>=0.5 else "likely_legitimate"}
    except Exception as exc: return {"available":False,"status":"error","message":str(exc)}

"""Train an optional RandomForest model from a CSV with columns: url,label (bad/good or 1/0)."""
import argparse, os, pickle
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
from qtrust.analyzers import url_features
FEATURES=["url_length","dots","at_count","hyphens","https","digits","is_ip","subdomains","query_length"]
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("csv"); ap.add_argument("--output",default="models/url_risk_model.pkl")
    args=ap.parse_args()
    df=pd.read_csv(args.csv)
    if not {"url","label"}.issubset(df.columns): raise SystemExit("CSV must contain url,label columns")
    X=pd.DataFrame([{k:url_features(str(u))[k] for k in FEATURES} for u in df.url])
    y=df.label.map(lambda v: 1 if str(v).strip().lower() in {"bad","phishing","malicious","1"} else 0)
    if y.nunique()!=2: raise SystemExit("Dataset must contain both benign and phishing labels.")
    Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,random_state=42,stratify=y)
    model=RandomForestClassifier(n_estimators=200,class_weight="balanced",random_state=42)
    model.fit(Xtr,ytr); pred=model.predict(Xte); proba=model.predict_proba(Xte)[:,list(model.classes_).index(1)]
    print(classification_report(yte,pred,target_names=["benign","phishing"]))
    print("Confusion matrix:\n",confusion_matrix(yte,pred))
    print("ROC-AUC:",round(roc_auc_score(yte,proba),4))
    os.makedirs(os.path.dirname(args.output) or ".",exist_ok=True)
    with open(args.output,"wb") as f: pickle.dump(model,f)
    print("Saved:",args.output)
if __name__=="__main__": main()

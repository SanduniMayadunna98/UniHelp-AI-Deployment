"""Model training, evaluation and gate. No hosted-service claims."""
import json, hashlib, math
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.naive_bayes import ComplementNB
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
MIN_ACCURACY=.85
MIN_MACRO_F1=.80
def registration_gate(metrics):
    values=[metrics.get("accuracy"),metrics.get("macro_f1")]
    return all(type(v) in (int,float) and math.isfinite(v) and 0<=v<=1 for v in values) and round(values[0],12)>=MIN_ACCURACY and round(values[1],12)>=MIN_MACRO_F1
def conditional_registration(metrics, register):
    if not registration_gate(metrics): return False
    register(); return True
def weights(groups):
    w=1/groups.map(groups.value_counts()); return w/w.mean()
def build(kind):
    if kind=="baseline":
        return Pipeline([("tfidf",TfidfVectorizer(ngram_range=(1,2),max_features=5000)),("classifier",LogisticRegression(max_iter=1000,random_state=42))])
    classifiers={"Logistic Regression":LogisticRegression(max_iter=2000,C=4,random_state=42),"Linear SVM":LinearSVC(C=1,random_state=42,max_iter=10000),"Complement Naive Bayes":ComplementNB(alpha=.5)}
    return Pipeline([("features",FeatureUnion([("word",TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True)),("char",TfidfVectorizer(analyzer="char_wb",ngram_range=(3,5),sublinear_tf=True))])),("classifier",classifiers[kind])])
def evaluate(model,df):
    pred=model.predict(df.description); y=df.category
    return {"accuracy":round(float(accuracy_score(y,pred)),12),"macro_precision":round(float(precision_score(y,pred,average="macro",zero_division=0)),12),"macro_recall":round(float(recall_score(y,pred,average="macro",zero_division=0)),12),"macro_f1":round(float(f1_score(y,pred,average="macro",zero_division=0)),12),"n":len(df),"labels":list(model.classes_),"confusion_matrix":confusion_matrix(y,pred,labels=model.classes_).tolist()},pred
def digest(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def train(data=Path("data"),output=Path("build")):
    data,output=Path(data),Path(output); output.mkdir(parents=True,exist_ok=True)
    train=pd.read_csv(data/"train.csv")
    aug=pd.read_csv(data/"augmentation.csv")
    val=pd.read_csv(data/"validation.csv")
    test=pd.read_csv(data/"test.csv")
    bench=pd.read_csv(data/"release_benchmark.csv")
    full=pd.concat([train,aug],ignore_index=True).drop_duplicates("description")
    assert not(set(full.template_group)&set(test.template_group))
    assert not(set(full.description.str.lower().str.strip())&set(bench.description.str.lower().str.strip()))
    baseline=build("baseline"); baseline.fit(train.description,train.category)
    base,_=evaluate(baseline,val)
    cv=StratifiedGroupKFold(n_splits=5,shuffle=True,random_state=42)
    scores=[]
    for kind in ["Logistic Regression","Linear SVM","Complement Naive Bayes"]:
        acc=[]; f1=[]
        for i,j in cv.split(full.description,full.category,full.template_group):
            x,z=full.iloc[i],full.iloc[j]
            m=build(kind); m.fit(x.description,x.category,classifier__sample_weight=weights(x.template_group))
            pred=m.predict(z.description)
            acc.append(accuracy_score(z.category,pred,sample_weight=weights(z.template_group)))
            f1.append(f1_score(z.category,pred,average="macro",sample_weight=weights(z.template_group),zero_division=0))
        scores.append({"algorithm":kind,"cv_accuracy":float(np.mean(acc)),"cv_macro_f1":float(np.mean(f1))})
    chosen=max(scores,key=lambda x:(x["cv_macro_f1"],x["cv_accuracy"]))["algorithm"]
    model=build(chosen); model.fit(full.description,full.category,classifier__sample_weight=weights(full.template_group))
    model_path=output/"model.joblib"; joblib.dump(model,model_path)
    metrics={}
    for key,df in [("validation",val),("release_benchmark",bench),("held_out_test",test)]:
        metrics[key],pred=evaluate(model,df)
        df.assign(prediction=pred,correct=df.category==pred).to_csv(output/f"{key}_predictions.csv",index=False)
    report={"training_records":len(full),"selected_algorithm":chosen,"cv":scores,"baseline_validation":base,"candidate":metrics,"artifact_sha256":digest(model_path)}
    report["baseline_gate"]=registration_gate(base)
    report["benchmark_gate"]=registration_gate(metrics["release_benchmark"])
    report["held_out_gate"]=registration_gate(metrics["held_out_test"])
    # Conservative combined release rule: both benchmark AND hold-out must pass.
    report["release_eligible"]=report["benchmark_gate"] and report["held_out_gate"]
    (output/"evaluation.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
    return report
if __name__=="__main__": train()

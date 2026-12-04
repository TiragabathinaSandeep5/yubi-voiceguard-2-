"""TF-IDF + Logistic Regression baseline for review prioritization."""
import csv
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
DEFAULT_TRAINING_PATH=Path(__file__).resolve().parents[1]/"data"/"training_data.csv"
def load_training_data(path=DEFAULT_TRAINING_PATH):
    texts=[]; labels=[]
    with Path(path).open(encoding="utf-8",newline="") as handle:
        reader=csv.DictReader(handle)
        if not {"transcript","label"}.issubset(reader.fieldnames or []): raise ValueError("training CSV needs transcript and label")
        for row in reader:
            text=(row.get("transcript") or "").strip(); label=(row.get("label") or "").strip().lower()
            if text and label in {"safe","review"}: texts.append(text); labels.append(label)
    if len(set(labels))!=2: raise ValueError("training data must contain safe and review labels")
    return texts,labels
def train_classifier(path=DEFAULT_TRAINING_PATH):
    texts,labels=load_training_data(path)
    model=Pipeline([("tfidf",TfidfVectorizer(ngram_range=(1,2),min_df=1,max_features=8000,strip_accents="unicode",sublinear_tf=True)),
      ("classifier",LogisticRegression(max_iter=1000,class_weight="balanced",random_state=42))])
    return model.fit(texts,labels)
def batch_review_probabilities(model,transcripts):
    values=list(transcripts)
    if not values: return []
    matrix=model.predict_proba(values); classes=list(model.named_steps["classifier"].classes_)
    return [float(row[classes.index("review")]) for row in matrix]

from pathlib import Path
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

RAW_CSV = Path("spam.csv")
FEATURES_CSV = Path("spam_features.csv")
MODEL_PATH = Path("spam-model.joblib")


def main():
    df = pd.read_csv(RAW_CSV, encoding="latin-1")
    df = df[["v1", "v2"]].rename(columns={"v1": "label", "v2": "text"}).dropna()
    df["label"] = df["label"].str.strip().str.lower()
    df["target"] = df["label"].map({"ham": 0, "spam": 1})
    df = df.dropna(subset=["target"]).copy()
    df["target"] = df["target"].astype(int)

    # Save cleaned feature table matching the project layout
    features_out = pd.DataFrame({
        "char_len": df["text"].str.len(),
        "word_count": df["text"].str.split().str.len(),
        "text": df["text"],
        "label": df["label"],
        "target": df["target"],
    })
    features_out.to_csv(FEATURES_CSV, index=False)

    X_train, X_test, y_train, y_test = train_test_split(
        df["text"],
        df["target"],
        test_size=0.2,
        random_state=42,
        stratify=df["target"],
    )

    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(lowercase=True, stop_words="english", ngram_range=(1, 2))),
        ("clf", LogisticRegression(max_iter=1000, class_weight="balanced")),
    ])
    pipeline.fit(X_train, y_train)

    preds = pipeline.predict(X_test)
    probs = pipeline.predict_proba(X_test)[:, 1]

    print(f"Accuracy: {accuracy_score(y_test, preds):.4f}")
    print(f"ROC-AUC:  {roc_auc_score(y_test, probs):.4f}")
    print(classification_report(y_test, preds, target_names=["ham", "spam"]))

    joblib.dump(pipeline, MODEL_PATH)
    print(f"Saved {MODEL_PATH} and {FEATURES_CSV}")


if __name__ == "__main__":
    main()
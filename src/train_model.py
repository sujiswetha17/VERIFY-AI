
import os
import json
import joblib
import pandas as pd

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC


# -------------------------------
# 1. PATHS
# -------------------------------

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(ROOT, "dataset", "fake_job_postings.csv")
MODEL_DIR = os.path.join(ROOT, "models")
REPORT_DIR = os.path.join(ROOT, "reports")

os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)


# -------------------------------
# 2. LOAD DATA
# -------------------------------

print("Loading dataset...")

df = pd.read_csv(DATA_PATH)

print("Dataset shape:", df.shape)


# -------------------------------
# 3. SELECT FEATURES
# -------------------------------

text_columns = [
    "title",
    "company_profile",
    "description",
    "requirements",
    "benefits",
    "location",
    "department",
    "salary_range",
    "employment_type",
    "required_experience",
    "required_education",
    "industry",
    "function"
]

# Use only available columns
text_columns = [col for col in text_columns if col in df.columns]

# Combine text information
df["combined_text"] = df[text_columns].fillna("").astype(str).agg(" ".join, axis=1)

# Remove empty text records
df = df[df["combined_text"].str.strip() != ""]

# Target
y = df["fraudulent"].astype(int)
X = df["combined_text"]


# -------------------------------
# 4. TRAIN / TEST SPLIT
# -------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("Training samples:", len(X_train))
print("Testing samples:", len(X_test))


# -------------------------------
# 5. DEFINE MODELS
# -------------------------------

models = {
    "Logistic Regression": LogisticRegression(
        max_iter=1000,
        class_weight="balanced"
    ),

    "Multinomial Naive Bayes": MultinomialNB(
        alpha=0.5
    ),

    "Linear SVM": LinearSVC(
        class_weight="balanced"
    )
}


# -------------------------------
# 6. TRAIN & COMPARE
# -------------------------------

results = {}
best_model = None
best_f1 = -1
best_model_name = None

print("\nTraining models...\n")

for name, classifier in models.items():

    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(
            max_features=50000,
            ngram_range=(1, 2),
            stop_words="english",
            min_df=2
        )),
        ("classifier", classifier)
    ])

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)
    precision = precision_score(y_test, predictions, pos_label=1, zero_division=0)
    recall = recall_score(y_test, predictions, pos_label=1, zero_division=0)
    f1 = f1_score(y_test, predictions, pos_label=1, zero_division=0)

    results[name] = {
        "accuracy": float(accuracy),
        "fraud_precision": float(precision),
        "fraud_recall": float(recall),
        "fraud_f1": float(f1)
    }

    print("=" * 50)
    print(name)
    print(f"Accuracy       : {accuracy:.4f}")
    print(f"Fraud Precision: {precision:.4f}")
    print(f"Fraud Recall   : {recall:.4f}")
    print(f"Fraud F1      : {f1:.4f}")

    # Choose based on fraud-class F1
    if f1 > best_f1:
        best_f1 = f1
        best_model = pipeline
        best_model_name = name
        best_predictions = predictions


# -------------------------------
# 7. SAVE BEST MODEL
# -------------------------------

model_path = os.path.join(MODEL_DIR, "verityai_job_model.joblib")

joblib.dump(best_model, model_path)

print("\nBest model:", best_model_name)
print("Saved model:", model_path)


# -------------------------------
# 8. SAVE METRICS
# -------------------------------

metrics = {
    "best_model": best_model_name,
    "selection_metric": "fraud_class_f1",
    "best_fraud_f1": float(best_f1),
    "dataset_rows_used": int(len(df)),
    "training_samples": int(len(X_train)),
    "testing_samples": int(len(X_test)),
    "model_comparison": results
}

metrics_path = os.path.join(REPORT_DIR, "model_metrics.json")

with open(metrics_path, "w") as f:
    json.dump(metrics, f, indent=4)

print("\nModel comparison:")
print(pd.DataFrame(results).T)


# -------------------------------
# 9. CLASSIFICATION REPORT
# -------------------------------

report = classification_report(
    y_test,
    best_predictions,
    target_names=["Genuine", "Fraudulent"],
    zero_division=0
)

report_path = os.path.join(REPORT_DIR, "classification_report.txt")

with open(report_path, "w") as f:
    f.write(f"Best model: {best_model_name}\n\n")
    f.write(report)

print("\nClassification Report:")
print(report)


# -------------------------------
# 10. CONFUSION MATRIX
# -------------------------------

cm = confusion_matrix(y_test, best_predictions)

display = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=["Genuine", "Fraudulent"]
)

display.plot(cmap="Blues", values_format="d")

plt.title(f"VerityAI - {best_model_name}")
plt.tight_layout()

cm_path = os.path.join(REPORT_DIR, "confusion_matrix.png")
plt.savefig(cm_path, dpi=300)
plt.close()

print("\nConfusion matrix saved:", cm_path)


# -------------------------------
# 11. FINAL
# -------------------------------

print("\n" + "=" * 50)
print("VERITYAI TRAINING COMPLETED")
print("=" * 50)
print("Best model:", best_model_name)
print("Fraud F1-score:", round(best_f1, 4))
print("Model location:", model_path)
print("Metrics location:", metrics_path)

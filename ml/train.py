"""
Train a RandomForest churn model on behavioral features:
  session_count_7d, event_count, avg_duration, days_since_last_activity

Run: python ml/train.py
"""
import os
import pickle
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.metrics import accuracy_score, roc_auc_score

MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.pkl")
ENC_PATH   = os.path.join(os.path.dirname(__file__), "encoders.pkl")


def train_model():
    np.random.seed(42)
    N = 5000

    session_count_7d = np.concatenate([
        np.random.randint(5, 20, N // 4),
        np.random.randint(2, 8, N // 4),
        np.random.randint(0, 3, N // 4),
        np.random.randint(0, 1, N // 4),
    ])
    event_count = np.concatenate([
        np.random.randint(20, 80, N // 4),
        np.random.randint(8, 30, N // 4),
        np.random.randint(1, 10, N // 4),
        np.random.randint(0, 3, N // 4),
    ])
    avg_duration = np.concatenate([
        np.random.uniform(600, 3000, N // 4),
        np.random.uniform(300, 1500, N // 4),
        np.random.uniform(60, 600, N // 4),
        np.random.uniform(0, 200, N // 4),
    ])
    days_since_last_activity = np.concatenate([
        np.random.randint(0, 3, N // 4),
        np.random.randint(2, 10, N // 4),
        np.random.randint(7, 21, N // 4),
        np.random.randint(14, 999, N // 4),
    ])

    churn = np.concatenate([
        np.random.choice([0, 1], N // 4, p=[0.90, 0.10]),
        np.random.choice([0, 1], N // 4, p=[0.70, 0.30]),
        np.random.choice([0, 1], N // 4, p=[0.35, 0.65]),
        np.random.choice([0, 1], N // 4, p=[0.10, 0.90]),
    ])

    df = pd.DataFrame({
        'session_count_7d': session_count_7d,
        'event_count': event_count,
        'avg_duration': avg_duration.astype(float),
        'days_since_last_activity': days_since_last_activity,
    })

    X = df
    y = churn.astype(int)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=8,
        min_samples_split=10,
        min_samples_leaf=5,
        random_state=42,
        n_jobs=1
    )

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(model, X_train, y_train, cv=cv, scoring='roc_auc', n_jobs=1)
    print(f"CV ROC-AUC (5-fold): mean={np.mean(cv_scores):.4f} std={np.std(cv_scores):.4f}")

    model.fit(X_train, y_train)

    y_proba_train = model.predict_proba(X_train)[:, 1]
    y_proba = model.predict_proba(X_test)[:, 1]
    print(f"Train Accuracy: {accuracy_score(y_train, model.predict(X_train)):.4f}  ROC-AUC: {roc_auc_score(y_train, y_proba_train):.4f}")
    print(f"Test  Accuracy: {accuracy_score(y_test, model.predict(X_test)):.4f}  ROC-AUC: {roc_auc_score(y_test, y_proba):.4f}")

    with open(MODEL_PATH, "wb") as f:
        pickle.dump(model, f)

    encoders = {"ordinal": None, "columns": []}
    with open(ENC_PATH, "wb") as f:
        pickle.dump(encoders, f)

    print(f"Model saved   -> {MODEL_PATH}")
    print(f"Encoders saved -> {ENC_PATH}")
    return model, encoders


if __name__ == "__main__":
    train_model()

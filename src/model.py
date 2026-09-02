import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import confusion_matrix
import joblib


def train_model():
    df = pd.read_csv("data/transactions.csv")
    X = df[
        [
            "order_value",
            "discount",
            "payment_method",
            "previous_refunds",
            "cart_abandoned",
        ]
    ]

    y = df["purchased"]

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "payment",
                OneHotEncoder(handle_unknown="ignore"),
                ["payment_method"]
            )
        ],
        remainder="passthrough"
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    model = LogisticRegression(max_iter=1000)

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", model)
        ]
    )
    pipeline.fit(X_train, y_train)
    joblib.dump(pipeline, "models/purchase_model.joblib")
    print("\nModel saved successfully!")

    score = pipeline.score(X_test, y_test)

    print("Model Accuracy:", round(score * 100, 2), "%")

    print("\nPurchase Distribution:")
    print(y.value_counts(normalize=True) * 100)

    predictions = pipeline.predict(X_test)

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, predictions))

    probabilities = pipeline.predict_proba(X_test)[:, 1]

    print("\nFirst 10 Purchase Probabilities:")
    print(probabilities[:10])

if __name__ == "__main__":
    train_model()
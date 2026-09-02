import numpy as np
import pandas as pd


def make_transactions(n=5000):
    np.random.seed(42)

    data = {
        "transaction_id": range(1, n + 1),
        "order_value": np.round(
            np.random.uniform(200, 5000, n), 2
        ),
        "discount": np.random.choice(
            [0, 5, 10, 15], n, p=[0.55, 0.20, 0.20, 0.05]
        ),
        "cart_abandoned": np.random.choice(
            [True, False], n, p=[0.30, 0.70]
        ),
        "payment_method": np.random.choice(
            ["UPI", "Card", "NetBanking", "Wallet"],
            n
        ),
        "previous_refunds": np.random.poisson(0.5, n),
    }

    df = pd.DataFrame(data)

    df["cost"] = np.round(
        df["order_value"] * np.random.uniform(0.55, 0.80, n), 2
    )

    purchase_probability = (
    0.50
    + (df["discount"] / 100)
    - (df["order_value"] > 3500) * 0.05
    )

    purchase_probability = np.clip(
        purchase_probability,
        0.05,
        0.90
    )
    df["purchased"] = np.where(
    df["cart_abandoned"],
    False,
    np.random.random(n) < purchase_probability
    )

    refund_probability = 0.05 + (df["previous_refunds"] * 0.03)

    refund_probability = np.clip(
        refund_probability,
        0.05,
        0.20
    )

    df["refunded"] = (
    np.random.random(n) < refund_probability
    )

    df["profit"] = np.round(
        df["order_value"] * (1 - df["discount"] / 100)
        - df["cost"],
        2
    )

    return df

if __name__ == "__main__":
    transactions = make_transactions()

    transactions.to_csv(
        "data/transactions.csv",
        index=False
    )

    print("Transactions generated successfully!")
    print(transactions.head())
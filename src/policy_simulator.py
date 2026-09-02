import joblib
import pandas as pd
import numpy as np

model = joblib.load("models/purchase_model.joblib")

df = pd.read_csv("data/transactions.csv")

def run_simulation(
    discount_rate=None,
    target="abandoned",
    data=None
):
    simulation_data = (
        df.copy()
        if data is None
        else data.copy()
    )

    if target == "all":
        target_mask = pd.Series(
            True,
            index=simulation_data.index
        )

    elif target == "abandoned":
        target_mask = (
            simulation_data["cart_abandoned"] == 1
        )

    elif target == "high_value":
        target_mask = (
            simulation_data["order_value"] >= 3000
        )

    else:
        raise ValueError(
            "Invalid target. Use 'all', 'abandoned', or 'high_value'."
        )

    if discount_rate is not None:
        simulation_data.loc[
            target_mask,
            "discount"
        ] = discount_rate

    features = simulation_data[
        [
            "order_value",
            "discount",
            "payment_method",
            "previous_refunds",
            "cart_abandoned",
        ]
    ]

    probabilities = model.predict_proba(features)[:, 1]

    expected_revenue = (
        probabilities
        * simulation_data["order_value"]
        * (1 - simulation_data["discount"] / 100)
    )

    expected_profit = (
        probabilities
        * (
            simulation_data["order_value"]
            * (1 - simulation_data["discount"] / 100)
            - simulation_data["cost"]
        )
    )

    revenue = float(expected_revenue.sum())
    profit = float(expected_profit.sum())
    expected_purchases = float(probabilities.sum())

    purchase_rate = (
        expected_purchases
        / len(simulation_data)
        * 100
    )

    profit_margin = (
        profit / revenue * 100
        if revenue > 0
        else 0
    )

    return {
        "revenue": round(revenue, 2),
        "profit": round(profit, 2),
        "purchase_rate": round(purchase_rate, 2),
        "purchases": round(expected_purchases, 2),
        "targeted_customers": int(target_mask.sum()),
        "profit_margin": round(profit_margin, 2)
    }

def optimize_policy(data=None, target="abandoned"):
    baseline = run_simulation(data=data)

    discount_options = [5, 10, 15, 20]

    results = []

    for discount in discount_options:
        policy = run_simulation(
            discount_rate=discount,
            target=target,
            data=data
        )

        results.append({
            "discount": discount,
            "profit_change": round(
                policy["profit"] - baseline["profit"], 2
            ),
            "revenue_change": round(
                policy["revenue"] - baseline["revenue"], 2
            ),
            "additional_purchases": (
                policy["purchases"] - baseline["purchases"]
            ),
            "profit_margin": policy["profit_margin"]
        })

    best_policy = max(
        results,
        key=lambda x: x["profit_change"]
    )

    if best_policy["profit_change"] > 0:
        recommended_discount = best_policy["discount"]
    else:
        recommended_discount = None

    return {
        "recommended_discount": recommended_discount,
        "results": results
    }
from fastapi import FastAPI, UploadFile, File
import pandas as pd

from src.policy_simulator import run_simulation, optimize_policy

app = FastAPI()


@app.get("/")
def root():
    return {"message": "PolicyLab IQ API is running"}

@app.post("/simulate")
async def simulate(
    discount: float,
    target: str = "abandoned",
    file: UploadFile = File(...)
):
    contents = await file.read()

    from io import BytesIO

    merchant_data = pd.read_csv(
        BytesIO(contents)
    )

    baseline = run_simulation(
        data=merchant_data
    )

    policy = run_simulation(
        discount,
        target,
        merchant_data
    )

    return {
        "discount": discount,
        "target": target,
        "baseline": baseline,
        "policy": policy
    }

@app.post("/optimize")
async def optimize(
    target: str = "abandoned",
    file: UploadFile = File(...)
):
    contents = await file.read()

    from io import BytesIO

    merchant_data = pd.read_csv(
        BytesIO(contents)
    )

    result = optimize_policy(
        data=merchant_data,
        target=target
    )

    recommended_discount = result["recommended_discount"]

    if recommended_discount is not None:
        recommended = next(
            item
            for item in result["results"]
            if item["discount"] == recommended_discount
        )

        reason = (
            f"{recommended_discount}% discount "
            "generates the highest incremental profit."
        )
    else:
        recommended = max(
            result["results"],
            key=lambda x: x["profit_change"]
        )

        reason = (
            "No discount is recommended because all tested "
            "discount policies reduce profit compared with the baseline."
        )

    return {
        "target": target,
        "recommended_discount": recommended_discount,
        "reason": reason,
        "recommended_policy": recommended,
        "all_policies": result["results"]
    }
import streamlit as st
import pandas as pd
import requests

st.set_page_config(
    page_title="Merchant Lab",
    page_icon="📊",
    layout="wide"
)

st.title("Merchant Lab")
st.subheader("Merchant Discount Policy Simulator")

st.write(
    "Use data and machine learning to evaluate "
    "discount policies and maximize merchant profit."
)

st.divider()

st.subheader("📁 Merchant Data")

uploaded_file = st.file_uploader(
    "Upload your transaction CSV",
    type=["csv"]
)

if uploaded_file is None:
    st.info("Upload a merchant CSV above to run a simulation.")
    st.stop()

merchant_data = pd.read_csv(uploaded_file)

required_columns = [
    "order_value",
    "discount",
    "payment_method",
    "previous_refunds",
    "cart_abandoned",
    "cost"
]

missing_columns = [
    column
    for column in required_columns
    if column not in merchant_data.columns
]

if missing_columns:
    st.error(
        "Missing required columns: "
        + ", ".join(missing_columns)
    )
    st.stop()

st.success("Merchant data uploaded successfully!")

st.write("Preview of uploaded data:")
st.dataframe(merchant_data.head())

st.divider()

st.subheader("🎯 Select Customer Segment")

target = st.selectbox(
    "Apply and optimize discount for",
    [
        "Abandoned carts",
        "All customers",
        "High-value customers"
    ]
)

target_map = {
    "Abandoned carts": "abandoned",
    "All customers": "all",
    "High-value customers": "high_value"
}

selected_target = target_map[target]

try:
    response = requests.post(
        "http://127.0.0.1:8000/optimize",
        params={
            "target": selected_target
        },
        files={
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                "text/csv"
            )
        }
    )

    if response.status_code != 200:
        st.error(
            f"Optimization failed: {response.text}"
        )
        st.stop()

    result = response.json()

except requests.exceptions.RequestException as e:
    st.error(
        "Could not connect to the Merchant Lab API. "
        "Make sure FastAPI is running."
    )
    st.stop()

recommended_discount = result["recommended_discount"]
recommended_policy = result["recommended_policy"]

if recommended_discount is None:
    display_discount = "No discount"
else:
    display_discount = f"{recommended_discount}%"

st.divider()

st.subheader("🏆 Recommended Policy")

st.write(
    f"Optimized for: **{target}**"
)

st.metric(
    "Recommended Discount",
    display_discount
)


col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Incremental Profit",
    f"₹{recommended_policy['profit_change']:,.2f}"
)

col2.metric(
    "Revenue Change",
    f"₹{recommended_policy['revenue_change']:,.2f}"
)

col3.metric(
    "Additional Purchases",
    f"{recommended_policy['additional_purchases']:.2f}"
)

col4.metric(
    "Profit Margin",
    f"{recommended_policy['profit_margin']:.2f}%"
)

st.divider()

st.subheader("📊 Policy Comparison")

comparison_data = []

for policy in result["all_policies"]:
    comparison_data.append({
        "Discount": f"{policy['discount']}%",
        "Profit Change": f"₹{policy['profit_change']:,.2f}",
        "Revenue Change": f"₹{policy['revenue_change']:,.2f}",
        "Additional Purchases": f"{policy['additional_purchases']:.2f}",
        "Profit Margin": f"{policy['profit_margin']:.2f}%"
    })

st.table(comparison_data)

st.subheader("📈 Profit Change by Discount")

chart_data = pd.DataFrame({
    "Discount": [
        policy["discount"]
        for policy in result["all_policies"]
    ],
    "Profit Change": [
        policy["profit_change"]
        for policy in result["all_policies"]
    ]
})

st.bar_chart(
    chart_data,
    x="Discount",
    y="Profit Change"
)

st.divider()

st.subheader("🎯 Try a Discount Policy")

default_discount = (
    int(recommended_discount)
    if recommended_discount is not None
    else 0
)

discount = st.slider(
    "Select discount percentage",
    min_value=0,
    max_value=20,
    value=default_discount,
    step=5
)

try:
    simulate_response = requests.post(
        "http://127.0.0.1:8000/simulate",
        params={
            "discount": discount,
            "target": selected_target
        },
        files={
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                "text/csv"
            )
        }
    )

    if simulate_response.status_code != 200:
        st.error(
            f"Simulation failed: {simulate_response.text}"
        )
        st.stop()

    simulation = simulate_response.json()

except requests.exceptions.RequestException:
    st.error(
        "Could not connect to the MerchantLab API. "
        "Make sure FastAPI is running."
    )
    st.stop()

st.write(
    f"### {discount}% Discount Simulation"
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Revenue",
    f"₹{simulation['policy']['revenue']:,.2f}"
)

col2.metric(
    "Profit",
    f"₹{simulation['policy']['profit']:,.2f}"
)

col3.metric(
    "Purchase Rate",
    f"{simulation['policy']['purchase_rate']:.2f}%"
)

st.divider()

st.subheader("💡 Recommendation")

if recommended_discount is not None:
    st.success(
        f"Apply the {recommended_discount}% discount policy "
        f"for {target.lower()}. "
        f"It generates ₹{recommended_policy['profit_change']:,.2f} "
        f"higher profit than the baseline."
    )
else:
    st.warning(
        f"Do not apply a discount for {target.lower()}. "
        "All tested discount policies reduce profit compared with the baseline."
    )
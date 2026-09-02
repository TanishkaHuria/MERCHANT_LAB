# MerchantLab

MerchantLab is an ML-powered merchant discount policy simulator that helps merchants evaluate discount strategies and identify policies that can improve profitability.

The system uses transaction data and a machine learning model to estimate purchase probabilities, simulate different discount policies, and compare their impact on revenue and profit.

## Problem Statement

Merchants often use discounts to encourage customers to complete purchases. However, a higher discount does not necessarily lead to higher profit.

MerchantLab addresses this problem by evaluating different discount levels and selecting the policy that provides the highest incremental profit compared with the baseline.

## Solution

MerchantLab combines:

- Transaction data
- Machine learning
- Customer segmentation
- Discount simulation
- Profit-based policy optimization

The system evaluates discount levels of:

- 5%
- 10%
- 15%
- 20%

For each policy, it estimates:

- Revenue change
- Profit change
- Additional purchases
- Profit margin

If all tested discount policies reduce profit compared with the baseline, MerchantLab recommends no discount.

## How MerchantLab Works

1. The merchant uploads transaction data as a CSV file.
2. MerchantLab validates the required columns.
3. The merchant selects a customer segment.
4. The machine learning model predicts purchase probabilities.
5. MerchantLab applies the selected discount to the targeted customers.
6. The system estimates expected revenue and profit.
7. Multiple discount policies are evaluated.
8. The policy with the highest incremental profit is identified.
9. If every tested discount reduces profit, the system recommends no discount.
10. The Streamlit dashboard displays the results.

## Customer Segments

MerchantLab currently supports three targeting strategies.

### Abandoned Carts

Targets customers where:

    cart_abandoned = 1

This allows merchants to focus discounts on customers who have abandoned their carts.

### All Customers

Applies the discount policy to every customer in the uploaded dataset.

### High-Value Customers

Targets customers where:

    order_value >= 3000

This allows merchants to evaluate targeted discounts for higher-value transactions.

## Machine Learning Model

The machine learning model predicts the probability that a transaction will result in a purchase.

The model uses the following features:

- `order_value`
- `discount`
- `payment_method`
- `previous_refunds`
- `cart_abandoned`

The trained model is stored at:

    models/purchase_model.joblib

MerchantLab uses the predicted purchase probability to estimate expected revenue and expected profit under different discount policies.

## Profit Calculation

Expected revenue is calculated as:

    Expected Revenue =
    Purchase Probability × Order Value × (1 - Discount / 100)

Expected profit is calculated as:

    Expected Profit =
    Purchase Probability ×
    (Order Value × (1 - Discount / 100) - Cost)

MerchantLab compares each discount policy against the baseline.

The policy with the highest positive incremental profit is recommended.

If all tested policies produce negative incremental profit, MerchantLab recommends no discount.

## Input Data

The uploaded CSV must contain the following columns:

    order_value
    discount
    payment_method
    previous_refunds
    cart_abandoned
    cost

Example:

| order_value | discount | payment_method | previous_refunds | cart_abandoned | cost |
|------------:|---------:|----------------|-----------------:|---------------:|-----:|
| 2500 | 0 | UPI | 0 | 1 | 1600 |
| 4200 | 5 | Card | 1 | 0 | 2700 |
| 1800 | 0 | UPI | 0 | 1 | 1100 |

## Technology Stack

- Python
- Pandas
- NumPy
- Scikit-learn
- Joblib
- FastAPI
- Streamlit
- Requests

## Project Structure

    Merchant_Lab/
    │
    ├── app/
    │   ├── dashboard.py
    │   └── main.py
    │
    ├── data/
    │   ├── merchant_data.csv
    │   └── transactions.csv
    │
    ├── models/
    │   └── purchase_model.joblib
    │
    ├── src/
    │   ├── data_generator.py
    │   ├── model.py
    │   └── policy_simulator.py
    │
    ├── .venv/
    ├── requirements.txt
    └── README.md

## File Descriptions

### `src/data_generator.py`

Generates transaction data used for development and testing.

### `src/model.py`

Trains the machine learning purchase prediction model and saves the trained model.

### `src/policy_simulator.py`

Contains the simulation and optimization logic.

It:

- Loads the trained model
- Applies customer targeting
- Simulates discount policies
- Calculates expected revenue
- Calculates expected profit
- Compares discount levels
- Selects the best policy

### `app/main.py`

Contains the FastAPI backend for:

- Running discount simulations
- Optimizing discount policies

### `app/dashboard.py`

Contains the Streamlit dashboard used to interact with MerchantLab.

## Running the Project

### 1. Activate the Virtual Environment

On Windows PowerShell:

    .venv\Scripts\Activate.ps1

### 2. Start FastAPI

From the project root:

    python -m uvicorn app.main:app --reload

The API will run at:

    http://127.0.0.1:8000

### 3. Start Streamlit

Open another terminal in the project root:

    streamlit run app/dashboard.py

The dashboard will be available at:

    http://localhost:8501

Both FastAPI and Streamlit must be running for the complete application to work.

## API Endpoints

### GET `/`

Checks whether the MerchantLab API is running.

### POST `/simulate`

Runs a discount simulation for a selected discount and customer segment.

Parameters:

    discount
    target
    file

Supported targets:

    abandoned
    all
    high_value

### POST `/optimize`

Evaluates the available discount policies and identifies the best policy based on incremental profit.

Parameters:

    target
    file

## Dashboard Workflow

The dashboard provides the following workflow:

1. Upload a merchant CSV.
2. Preview the uploaded data.
3. Select a customer segment.
4. View the recommended policy.
5. Compare different discount levels.
6. View profit changes using the chart.
7. Test a specific discount using the interactive slider.
8. View the final recommendation.

## Business Interpretation

MerchantLab evaluates four discount policies:

    5%
    10%
    15%
    20%

If one of the policies produces positive incremental profit, MerchantLab recommends the policy with the highest incremental profit.

If all tested discounts produce negative incremental profit, MerchantLab recommends:

    No discount

This means the merchant is better off keeping the baseline pricing instead of offering a discount.

## Key Business Insight

A discount can increase revenue while still reducing profit.

Therefore, MerchantLab focuses on incremental profit rather than revenue alone when selecting a discount policy.

This helps merchants avoid unnecessarily large discounts that may increase sales volume but reduce overall profitability.

## Future Improvements

Potential future improvements include:

- More advanced customer segmentation
- Additional machine learning models
- More discount options
- A/B testing support
- Historical policy performance tracking
- Merchant-specific optimization objectives
- Real-time transaction integration
- More detailed model evaluation metrics

## Project Goal

MerchantLab demonstrates how machine learning can be combined with business simulation and optimization to support practical merchant decision-making.

The project focuses on turning transaction data into an actionable discount policy recommendation.
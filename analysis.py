"""
Telco Customer Churn Analysis
Run: python analysis.py --input data/Telco_Customer_Churn_Dataset.csv --output outputs
"""
import argparse
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def load_and_clean(path):
    data = pd.read_csv(path)
    data.columns = data.columns.str.strip().str.lower().str.replace(" ", "_")
    data["totalcharges"] = pd.to_numeric(data["totalcharges"], errors="coerce")
    data = data.drop_duplicates().copy()
    data["totalcharges"] = data["totalcharges"].fillna(data["monthlycharges"] * data["tenure"])
    data["churn_flag"] = data["churn"].str.lower().eq("yes").astype(int)
    data["tenure_group"] = pd.cut(
        data["tenure"], bins=[-1, 12, 36, float("inf")],
        labels=["0-12 months", "13-36 months", "37+ months"]
    )
    return data

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/Telco_Customer_Churn_Dataset.csv")
    parser.add_argument("--output", default="outputs")
    args = parser.parse_args()
    out = Path(args.output); out.mkdir(parents=True, exist_ok=True)
    data = load_and_clean(args.input)
    print("Shape:", data.shape)
    print("Churn rate:", round(data["churn_flag"].mean() * 100, 2), "%")
    print("\\nMissing values:\\n", data.isna().sum())
    summary = data.groupby("tenure_group", observed=False).agg(
        customers=("customerid", "count"),
        avg_monthly_charges=("monthlycharges", "mean"),
        churn_rate=("churn_flag", "mean")
    ).reset_index()
    summary.to_csv(out / "tenure_summary.csv", index=False)
    for column in ["contract", "paymentmethod", "gender", "internetservice"]:
        result = data.groupby(column).agg(
            customers=("customerid", "count"),
            churn_rate=("churn_flag", "mean")
        ).reset_index().sort_values("churn_rate", ascending=False)
        result.to_csv(out / f"churn_by_{column}.csv", index=False)
    data.to_csv(out / "telco_customer_churn_cleaned.csv", index=False)
    print("\\nSaved cleaned data and segment summaries to", out)

if __name__ == "__main__":
    main()

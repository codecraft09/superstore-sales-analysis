"""
Superstore Sales Performance Analysis
Run from the project root:  python src/analysis.py
"""
from pathlib import Path
import sys

import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "Sample - Superstore.csv"
IMG_DIR = ROOT / "images"
OUT_DIR = ROOT / "outputs"
IMG_DIR.mkdir(exist_ok=True)
OUT_DIR.mkdir(exist_ok=True)

plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False})


def load_data(path: Path) -> pd.DataFrame:
    if not path.exists():
        sys.exit(f"Dataset not found at {path}. See data/README.md for download steps.")
    return pd.read_csv(path, encoding="latin1")


def explore(df: pd.DataFrame) -> None:
    print("Shape:", df.shape)
    print("\nData types:\n", df.dtypes)
    print("\nMissing values:\n", df.isnull().sum())
    print("\nSummary statistics:\n", df[["Sales", "Quantity", "Discount", "Profit"]].describe())


def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    before = len(df)
    df = df.drop_duplicates()
    print(f"Removed {before - len(df)} duplicate rows")

    df["Order Date"] = pd.to_datetime(df["Order Date"])
    df["Ship Date"] = pd.to_datetime(df["Ship Date"])

    # Basic sanity checks
    bad_qty = (df["Quantity"] <= 0).sum()
    bad_sales = (df["Sales"] < 0).sum()
    print(f"Rows with non-positive quantity: {bad_qty}; negative sales: {bad_sales}")
    df = df[(df["Quantity"] > 0) & (df["Sales"] >= 0)]

    # Helpful derived columns
    df["Year"] = df["Order Date"].dt.year
    df["Month"] = df["Order Date"].dt.to_period("M").astype(str)
    df["Profit Margin %"] = (df["Profit"] / df["Sales"] * 100).round(2)
    return df


def answer_questions(df: pd.DataFrame) -> dict:
    r = {}
    r["total_sales"] = df["Sales"].sum()
    r["total_profit"] = df["Profit"].sum()
    r["overall_margin"] = r["total_profit"] / r["total_sales"] * 100
    r["by_category"] = df.groupby("Category")[["Sales", "Profit"]].sum().sort_values("Profit", ascending=False)
    r["by_subcat"] = df.groupby("Sub-Category")[["Sales", "Profit"]].sum().sort_values("Profit", ascending=False)
    r["by_region"] = df.groupby("Region")[["Sales", "Profit"]].sum().sort_values("Profit", ascending=False)
    r["by_segment"] = df.groupby("Segment")["Sales"].sum()
    r["monthly"] = df.groupby("Month")["Sales"].sum()
    r["yearly"] = df.groupby("Year")[["Sales", "Profit"]].sum()
    r["discount_corr"] = df["Discount"].corr(df["Profit"])
    r["by_discount"] = df.groupby("Discount")["Profit"].mean()
    r["top_customers"] = df.groupby("Customer Name")["Sales"].sum().nlargest(10)
    r["loss_products"] = (
        df.groupby("Product Name")["Profit"].sum().pipe(lambda s: s[s < 0]).sort_values().head(10)
    )
    return r


def make_charts(df: pd.DataFrame, r: dict) -> None:
    # 1. Monthly sales trend
    ax = r["monthly"].plot(figsize=(11, 4), marker="o", color="#2a6fdb")
    ax.set_title("Monthly Sales Trend"); ax.set_xlabel("Month"); ax.set_ylabel("Sales")
    plt.xticks(rotation=45); plt.tight_layout()
    plt.savefig(IMG_DIR / "01_monthly_sales.png"); plt.close()

    # 2. Profit by category
    ax = r["by_category"]["Profit"].plot(kind="bar", figsize=(6, 4), color="#2a9d8f")
    ax.set_title("Profit by Category"); ax.set_ylabel("Profit"); plt.xticks(rotation=0); plt.tight_layout()
    plt.savefig(IMG_DIR / "02_profit_by_category.png"); plt.close()

    # 3. Profit by region
    ax = r["by_region"]["Profit"].plot(kind="bar", figsize=(6, 4), color="#e9c46a")
    ax.set_title("Profit by Region"); ax.set_ylabel("Profit"); plt.xticks(rotation=0); plt.tight_layout()
    plt.savefig(IMG_DIR / "03_profit_by_region.png"); plt.close()

    # 4. Discount vs profit
    plt.figure(figsize=(7, 4.5))
    plt.scatter(df["Discount"], df["Profit"], alpha=0.3, s=10, color="#e76f51")
    plt.axhline(0, color="grey", lw=0.8)
    plt.title("Discount vs Profit"); plt.xlabel("Discount"); plt.ylabel("Profit"); plt.tight_layout()
    plt.savefig(IMG_DIR / "04_discount_vs_profit.png"); plt.close()

    # 5. Segment share donut
    plt.figure(figsize=(5, 5))
    plt.pie(r["by_segment"], labels=r["by_segment"].index, autopct="%1.1f%%",
            startangle=90, wedgeprops={"width": 0.45})
    plt.title("Sales Share by Segment"); plt.tight_layout()
    plt.savefig(IMG_DIR / "05_segment_share.png"); plt.close()

    # 6. Sub-category profit (shows losers)
    s = r["by_subcat"]["Profit"].sort_values()
    colors = ["#d62828" if v < 0 else "#2a9d8f" for v in s]
    ax = s.plot(kind="barh", figsize=(7, 6), color=colors)
    ax.set_title("Profit by Sub-Category"); ax.set_xlabel("Profit"); plt.tight_layout()
    plt.savefig(IMG_DIR / "06_profit_by_subcategory.png"); plt.close()


def print_report(r: dict) -> None:
    print("\n" + "=" * 60)
    print(f"Total sales : {r['total_sales']:,.2f}")
    print(f"Total profit: {r['total_profit']:,.2f}  (margin {r['overall_margin']:.2f}%)")
    print("\nBy category:\n", r["by_category"].round(2))
    print("\nTop 5 / bottom 5 sub-categories by profit:\n",
          r["by_subcat"].round(2).head(5), "\n", r["by_subcat"].round(2).tail(5))
    print("\nBy region:\n", r["by_region"].round(2))
    print("\nYearly:\n", r["yearly"].round(2))
    print(f"\nCorrelation (Discount vs Profit): {r['discount_corr']:.3f}")
    print("\nAverage profit by discount level:\n", r["by_discount"].round(2))
    print("\nTop 10 customers by sales:\n", r["top_customers"].round(2))
    print("\nTop loss-making products:\n", r["loss_products"].round(2))


def main() -> None:
    df = load_data(DATA_FILE)
    explore(df)
    df = clean(df)
    df.to_csv(OUT_DIR / "superstore_cleaned.csv", index=False)
    r = answer_questions(df)
    make_charts(df, r)
    print_report(r)
    print(f"\nCharts saved to {IMG_DIR}, cleaned data saved to {OUT_DIR}")


if __name__ == "__main__":
    main()

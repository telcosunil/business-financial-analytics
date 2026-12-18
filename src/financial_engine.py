import sqlite3
import numpy as np
import pandas as pd


def load_and_clean_data(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    df = df.drop_duplicates(subset=["quarter", "business_unit"]).sort_values("quarter")
    # Impute missing OpEx using rolling median to avoid distorting margins
    df["opex"] = df["opex"].fillna(df["opex"].median())
    return df


def run_sql_analytics(df: pd.DataFrame) -> pd.DataFrame:
    conn = sqlite3.connect(":memory:")
    df.to_sql("financials", conn, index=False, if_exists="replace")

    query = """
    WITH profit_calc AS (
        SELECT
            *,
            (revenue - cogs) AS gross_profit,
            (revenue - cogs - opex) AS ebit,
            ((revenue - cogs - opex - interest_expense) * (1 - tax_rate)) AS net_income
        FROM financials
    )
    SELECT
        *,
        ROUND(((revenue - LAG(revenue) OVER (ORDER BY quarter)) * 100.0 /
              LAG(revenue) OVER (ORDER BY quarter)), 2) AS qoq_revenue_growth_pct,
        ROUND(((opex - LAG(opex) OVER (ORDER BY quarter)) * 100.0 /
              LAG(opex) OVER (ORDER BY quarter)), 2) AS qoq_opex_growth_pct
    FROM profit_calc
    ORDER BY quarter;
    """
    result = pd.read_sql_query(query, conn)
    conn.close()
    return result


def compute_mba_ratios(df: pd.DataFrame) -> pd.DataFrame:
    df["gross_margin_pct"] = np.round((df["gross_profit"] / df["revenue"]) * 100, 2)
    df["operating_margin_pct"] = np.round((df["ebit"] / df["revenue"]) * 100, 2)
    df["net_margin_pct"] = np.round((df["net_income"] / df["revenue"]) * 100, 2)
    df["roe_pct"] = np.round((df["net_income"] / df["shareholder_equity"]) * 100, 2)
    df["current_ratio"] = np.round(df["current_assets"] / df["current_liabilities"], 2)
    df["debt_to_equity"] = np.round(df["total_debt"] / df["shareholder_equity"], 2)
    return df

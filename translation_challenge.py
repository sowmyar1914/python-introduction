"""Compare four sales analyses in SQLite and pandas."""

import sqlite3
from contextlib import closing

import pandas as pd


sales_data = [
    ("Widget A", "Electronics", 29.99, 150, "2025-Q1"),
    ("Widget B", "Electronics", 49.99, 89, "2025-Q1"),
    ("Gadget X", "Accessories", 15.99, 300, "2025-Q1"),
    ("Widget A", "Electronics", 29.99, 200, "2025-Q2"),
    ("Gadget Y", "Accessories", 22.99, 175, "2025-Q2"),
    ("Widget C", "Electronics", 79.99, 50, "2025-Q2"),
    ("Gadget X", "Accessories", 15.99, 280, "2025-Q2"),
    ("Widget B", "Electronics", 49.99, 120, "2025-Q3"),
]
columns = ["product", "category", "unit_price", "quantity", "quarter"]


def compare(connection, title, query, pandas_result):
    # Bonus: read_sql returns the SQL query result as a DataFrame.
    sql_result = pd.read_sql(query, connection)
    pd.testing.assert_frame_equal(sql_result, pandas_result, check_dtype=False)

    print(f"\n{title}")
    print("SQL".ljust(37) + " | pandas")
    sql_lines = sql_result.to_string(index=False, float_format="{:.2f}".format).splitlines()
    pandas_lines = pandas_result.to_string(index=False, float_format="{:.2f}".format).splitlines()
    for sql_line, pandas_line in zip(sql_lines, pandas_lines):
        print(f"{sql_line:<37} | {pandas_line}")


def main():
    sales = pd.DataFrame(sales_data, columns=columns)

    with closing(sqlite3.connect(":memory:")) as connection:
        sales.to_sql("sales", connection, index=False)

        # 1. Calculate each row's revenue before summing by product.
        revenue_sql = """
            SELECT product, SUM(unit_price * quantity) AS total_revenue
            FROM sales
            GROUP BY product
            ORDER BY product
        """
        revenue_pandas = (
            sales.assign(total_revenue=sales["unit_price"] * sales["quantity"])
            .groupby("product", as_index=False)["total_revenue"]
            .sum()
        )
        compare(connection, "1. Total revenue per product ($)", revenue_sql, revenue_pandas)

        # 2. Use the earliest quarter as a tiebreaker for equal totals.
        quarter_sql = """
            SELECT quarter, SUM(quantity) AS total_quantity
            FROM sales
            GROUP BY quarter
            ORDER BY total_quantity DESC, quarter
            LIMIT 1
        """
        quarter_pandas = (
            sales.groupby("quarter", as_index=False)["quantity"]
            .sum()
            .rename(columns={"quantity": "total_quantity"})
            .sort_values(["total_quantity", "quarter"], ascending=[False, True])
            .head(1)
            .reset_index(drop=True)
        )
        compare(connection, "2. Quarter with the most units sold", quarter_sql, quarter_pandas)

        # 3. Average the recorded unit prices within each category.
        average_sql = """
            SELECT category, AVG(unit_price) AS avg_unit_price
            FROM sales
            GROUP BY category
            ORDER BY category
        """
        average_pandas = (
            sales.groupby("category", as_index=False)["unit_price"]
            .mean()
            .rename(columns={"unit_price": "avg_unit_price"})
        )
        compare(connection, "3. Average unit price per category ($)", average_sql, average_pandas)

        # 4. Filter the product totals after grouping, just like SQL HAVING.
        quantity_sql = """
            SELECT product, SUM(quantity) AS total_quantity
            FROM sales
            GROUP BY product
            HAVING SUM(quantity) > 200
            ORDER BY total_quantity DESC, product
        """
        quantity_pandas = (
            sales.groupby("product", as_index=False)["quantity"]
            .sum()
            .rename(columns={"quantity": "total_quantity"})
            .query("total_quantity > 200")
            .sort_values(["total_quantity", "product"], ascending=[False, True])
            .reset_index(drop=True)
        )
        compare(connection, "4. Products with more than 200 units sold", quantity_sql, quantity_pandas)

    print("\nAll four SQL and pandas results match.")


if __name__ == "__main__":
    main()

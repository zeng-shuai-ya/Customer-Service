import os

import pandas as pd


CSV_PATH = "data/商品数据.csv"
OUTPUT_PATH = "mysql/init/02-data.sql"


def escape_sql(value) -> str:
    if pd.isna(value):
        return ""
    return str(value).replace("'", "\\'")


def main() -> None:
    df = pd.read_csv(CSV_PATH, encoding="utf-8")

    sql_lines = [
        "USE `ecommerce_db`;",
        "SET NAMES utf8mb4;",
        "SET CHARSET utf8mb4;",
        "",
        "-- 清空表数据（保留表结构）",
        "TRUNCATE TABLE products;",
        "",
    ]

    for _, row in df.iterrows():
        sql_lines.append(
            f"""INSERT INTO products (
        product_id, product_name, category, brand, specification, price, market_price,
        stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    ) VALUES (
        '{escape_sql(row['商品ID'])}',
        '{escape_sql(row['商品名称'])}',
        '{escape_sql(row['类目'])}',
        '{escape_sql(row['品牌'])}',
        '{escape_sql(row['规格'])}',
        {row['售价(元)']},
        {row['市场价(元)']},
        {row['库存']},
        {row['安全库存']},
        '{escape_sql(row['状态'])}',
        '{escape_sql(row['发货地'])}',
        {row['重量(g)']},
        '{escape_sql(row['条形码'])}',
        '{escape_sql(row['上架时间'])}',
        {row['退换货(天)']}
    );"""
        )

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n\n".join(sql_lines))

    print(f"SQL 文件已生成：{OUTPUT_PATH}")
    print(f"共生成 {len(df)} 条 INSERT 语句")


if __name__ == "__main__":
    main()

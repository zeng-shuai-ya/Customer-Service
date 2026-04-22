# src/product_store.py
import re
import pymysql

from src.config import MYSQL_CONFIG

MYSQL = dict(MYSQL_CONFIG)

def _conn():
    return pymysql.connect(**MYSQL)

def extract_product_id(text: str):
    m = re.search(r"\bSPU\d{4}\b", text.upper())
    return m.group(0) if m else None

def search_products(keyword: str, limit: int = 5):
    # 不删除"库存""价格"等词，直接用完整查询词搜索
    keyword = " ".join(keyword.split()).strip()
    if not keyword:
        return []

    sql = """
    SELECT product_id, product_name, category, brand, specification, price, market_price, stock, status, shipping_location
    FROM products
    WHERE product_name LIKE %s OR category LIKE %s OR brand LIKE %s
    ORDER BY stock DESC
    LIMIT %s;
    """
    like = "%" + keyword + "%"
    with _conn() as c:
        with c.cursor() as cur:
            cur.execute(sql, (like, like, like, limit))
            rows = cur.fetchall()

    # pymysql 默认返回 tuple，这里转 dict
    cols = ["product_id", "product_name", "category", "brand", "specification", "price", "market_price", "stock", "status", "shipping_location"]
    return [dict(zip(cols, r)) for r in rows]

def get_product_by_id(product_id: str):
    sql = """
    SELECT product_id, product_name, category, brand, specification, price, market_price,
           stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    FROM products WHERE product_id=%s LIMIT 1;
    """
    with _conn() as c:
        with c.cursor() as cur:
            cur.execute(sql, (product_id,))
            row = cur.fetchone()
    if not row:
        return None
    cols = ["product_id", "product_name", "category", "brand", "specification", "price", "market_price",
            "stock", "safety_stock", "status", "shipping_location", "weight", "barcode", "listing_date", "return_days"]
    return dict(zip(cols, row))

import argparse
import os
import sys
from functools import wraps
from html import escape

from flask import Flask, jsonify, redirect, render_template_string, request, session, url_for

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.service_store import (
    create_admin_user,
    create_product_for_admin,
    ensure_default_admin,
    get_dashboard_snapshot,
    list_admin_audits,
    list_admin_users,
    list_open_handoffs,
    list_open_sla,
    list_pending_refunds,
    list_products_for_admin,
    resolve_sla,
    update_admin_password,
    update_admin_user,
    update_handoff_status,
    update_product_for_admin,
    update_refund_status,
    verify_admin_login,
    write_admin_audit,
    delete_admin_user,
    delete_product_for_admin,
)

app = Flask(__name__)
app.secret_key = os.getenv("ADMIN_WEB_SECRET", "dev-admin-secret-change-me")


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get("admin_user"):
            return redirect(url_for("login_page"))
        return f(*args, **kwargs)

    return wrapper


def _table(rows, cols, actions=None):
    head = "".join(f"<th>{escape(c)}</th>" for c in cols)
    if actions:
        head += "<th>actions</th>"
    body = []
    for r in rows:
        tds = "".join(f"<td>{escape(str(r.get(c,'')))}</td>" for c in cols)
        action_html = actions(r) if actions else ""
        body.append(f"<tr>{tds}<td>{action_html}</td></tr>" if actions else f"<tr>{tds}</tr>")
    if not body:
        body.append(f"<tr><td colspan='{len(cols) + (1 if actions else 0)}'>No data</td></tr>")
    return f"<table><thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table>"


@app.get("/login")
def login_page():
    return render_template_string(
        """
        <!doctype html><html><head><meta charset="utf-8"><title>Admin Login</title>
        <style>
        body{font-family:Segoe UI,Microsoft YaHei,sans-serif;background:#f4f6fb;margin:0}
        .box{max-width:380px;margin:80px auto;background:#fff;border:1px solid #e5e9f0;border-radius:12px;padding:20px}
        input{width:100%;padding:10px;margin:8px 0;border:1px solid #d8dee9;border-radius:8px;box-sizing:border-box}
        button{width:100%;padding:10px;border:none;border-radius:8px;background:#0f62fe;color:#fff;font-weight:700}
        .hint{color:#6e7a8a;font-size:12px;margin-top:10px}
        </style></head><body>
        <div class="box">
          <h2>管理员登录</h2>
          <form method="post" action="/login">
            <input name="username" placeholder="用户名" required />
            <input type="password" name="password" placeholder="密码" required />
            <button type="submit">登录</button>
          </form>
          <div class="hint">默认账号：admin / admin123</div>
        </div>
        </body></html>
        """
    )


@app.post("/login")
def login_submit():
    username = (request.form.get("username") or "").strip()
    password = request.form.get("password") or ""
    if verify_admin_login(username, password):
        session["admin_user"] = username
        return redirect(url_for("admin_home"))
    return "登录失败：用户名或密码错误", 401


@app.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("login_page"))


@app.get("/")
@login_required
def admin_home():
    days = int(request.args.get("days", "7"))
    keyword = (request.args.get("keyword") or "").strip()
    snapshot = get_dashboard_snapshot(days=days)
    refunds = list_pending_refunds(limit=50)
    handoffs = list_open_handoffs(limit=50)
    slas = list_open_sla(limit=50)
    audits = list_admin_audits(limit=50)
    admins = list_admin_users(limit=100)
    products = list_products_for_admin(keyword=keyword, limit=200)

    refund_table = _table(
        refunds,
        ["request_no", "order_id", "user_id", "refund_reason", "refund_status", "created_at"],
        actions=lambda r: (
            f"<form method='post' action='/admin/refund/{escape(str(r.get('request_no')))}' style='display:inline'>"
            "<input type='hidden' name='status' value='APPROVED'/>"
            "<button>Approve</button></form> "
            f"<form method='post' action='/admin/refund/{escape(str(r.get('request_no')))}' style='display:inline'>"
            "<input type='hidden' name='status' value='REJECTED'/>"
            "<button>Reject</button></form>"
        ),
    )
    handoff_table = _table(
        handoffs,
        ["ticket_no", "user_id", "thread_id", "handoff_reason", "ticket_status", "created_at"],
        actions=lambda r: (
            f"<form method='post' action='/admin/handoff/{escape(str(r.get('ticket_no')))}' style='display:inline'>"
            "<input type='hidden' name='status' value='PROCESSING'/>"
            "<button>Take</button></form> "
            f"<form method='post' action='/admin/handoff/{escape(str(r.get('ticket_no')))}' style='display:inline'>"
            "<input type='hidden' name='status' value='CLOSED'/>"
            "<button>Close</button></form>"
        ),
    )
    sla_table = _table(
        slas,
        ["reminder_no", "object_type", "object_id", "user_id", "reminder_level", "message", "remind_at"],
        actions=lambda r: (
            f"<form method='post' action='/admin/sla/{escape(str(r.get('reminder_no')))}' style='display:inline'>"
            "<button>Resolve</button></form>"
        ),
    )
    admin_table = _table(
        admins,
        ["username", "display_name", "role", "is_active", "created_at"],
        actions=lambda r: (
            f"<form method='post' action='/admin/user/{escape(str(r.get('username')))}' style='display:inline'>"
            "<input type='hidden' name='op' value='toggle_active'/>"
            f"<input type='hidden' name='is_active' value='{'0' if int(r.get('is_active',1)) == 1 else '1'}'/>"
            "<button>Toggle</button></form> "
            f"<form method='post' action='/admin/user/{escape(str(r.get('username')))}' style='display:inline'>"
            "<input type='hidden' name='op' value='delete'/>"
            "<button>Delete</button></form>"
        ),
    )
    product_table = _table(
        products,
        ["product_id", "product_name", "category", "brand", "price", "stock", "status", "shipping_location"],
        actions=lambda r: (
            f"<form method='post' action='/admin/product/{escape(str(r.get('product_id')))}' style='display:inline'>"
            "<input type='hidden' name='op' value='delete'/>"
            "<button>Delete</button></form>"
        ),
    )
    audit_table = _table(audits, ["created_at", "admin_username", "action_type", "target_type", "target_id", "detail"])

    return render_template_string(
        """
        <!doctype html><html><head><meta charset="utf-8"><title>Admin Console</title>
        <style>
        body{font-family:Segoe UI,Microsoft YaHei,sans-serif;background:#f7f8fa;margin:0}
        .wrap{max-width:1300px;margin:16px auto;padding:0 14px 30px}
        .top{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:12px}
        .kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px}
        .card{background:#fff;border:1px solid #e5e9f0;border-radius:10px;padding:10px}
        .card h4{margin:0;color:#667}.card p{margin:8px 0 0;font-size:24px;font-weight:700}
        .panel{background:#fff;border:1px solid #e5e9f0;border-radius:10px;padding:10px;margin-top:10px;overflow:auto}
        table{width:100%;border-collapse:collapse;font-size:13px}
        th,td{border-bottom:1px solid #eef2f7;padding:8px;text-align:left;vertical-align:top}
        th{background:#fafbfd}
        button{border:none;background:#0f62fe;color:#fff;border-radius:6px;padding:6px 8px;cursor:pointer}
        .toolbar a{color:#0f62fe;text-decoration:none}
        .forms{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:10px}
        input{padding:6px 8px;border:1px solid #d8dee9;border-radius:6px;margin:4px 0}
        form.inline{display:inline}
        </style></head><body><div class="wrap">
        <div class="top">
          <h2>管理员系统</h2>
          <div class="toolbar">
            <span>当前管理员：{{ admin_user }}</span> |
            <a href="/api/snapshot?days={{ days }}">Snapshot API</a> |
            <a href="/logout">退出</a>
          </div>
        </div>
        <div class="kpi">
          <div class="card"><h4>Total Turns</h4><p>{{ s.total_turns }}</p></div>
          <div class="card"><h4>Handoff Count</h4><p>{{ s.handoff_count }}</p></div>
          <div class="card"><h4>Refund Count</h4><p>{{ s.refund_count }}</p></div>
          <div class="card"><h4>Retention Offers</h4><p>{{ s.retention_offer_count }}</p></div>
          <div class="card"><h4>Risk Events</h4><p>{{ s.risk_event_count }}</p></div>
          <div class="card"><h4>Handoff Rate</h4><p>{{ s.handoff_rate }}</p></div>
        </div>
        <div class="panel"><h3>待处理退款</h3>{{ refund_table|safe }}</div>
        <div class="panel"><h3>待处理转人工</h3>{{ handoff_table|safe }}</div>
        <div class="panel"><h3>SLA 超时提醒</h3>{{ sla_table|safe }}</div>

        <div class="panel">
          <h3>管理员用户管理</h3>
          <div class="forms">
            <form method="post" action="/admin/user/create">
              <h4>新增管理员</h4>
              <input name="username" placeholder="username" required />
              <input name="display_name" placeholder="display name" />
              <input name="password" type="password" placeholder="password" required />
              <input name="role" placeholder="role (admin)" />
              <button>创建管理员</button>
            </form>
            <form method="post" action="/admin/user/password">
              <h4>修改管理员密码</h4>
              <input name="username" placeholder="username" required />
              <input name="password" type="password" placeholder="new password" required />
              <button>更新密码</button>
            </form>
          </div>
          {{ admin_table|safe }}
        </div>

        <div class="panel">
          <h3>商品管理（增删改查）</h3>
          <form method="get" action="/">
            <input name="keyword" value="{{ keyword }}" placeholder="按商品ID/名称/类目/品牌搜索" />
            <input type="hidden" name="days" value="{{ days }}" />
            <button>搜索</button>
          </form>
          <div class="forms">
            <form method="post" action="/admin/product/create">
              <h4>新增商品</h4>
              <input name="product_id" placeholder="product_id (SPUxxxx)" required />
              <input name="product_name" placeholder="product_name" required />
              <input name="category" placeholder="category" />
              <input name="brand" placeholder="brand" />
              <input name="specification" placeholder="specification" />
              <input name="price" placeholder="price" />
              <input name="market_price" placeholder="market_price" />
              <input name="stock" placeholder="stock" />
              <input name="status" placeholder="status (上架/下架)" />
              <input name="shipping_location" placeholder="shipping_location" />
              <button>创建商品</button>
            </form>
            <form method="post" action="/admin/product/update">
              <h4>更新商品（按 product_id）</h4>
              <input name="product_id" placeholder="product_id" required />
              <input name="product_name" placeholder="product_name" />
              <input name="category" placeholder="category" />
              <input name="brand" placeholder="brand" />
              <input name="specification" placeholder="specification" />
              <input name="price" placeholder="price" />
              <input name="market_price" placeholder="market_price" />
              <input name="stock" placeholder="stock" />
              <input name="status" placeholder="status" />
              <input name="shipping_location" placeholder="shipping_location" />
              <button>更新商品</button>
            </form>
          </div>
          {{ product_table|safe }}
        </div>

        <div class="panel"><h3>管理员操作日志</h3>{{ audit_table|safe }}</div>
        </div></body></html>
        """,
        admin_user=session.get("admin_user"),
        s=snapshot,
        days=days,
        keyword=keyword,
        refund_table=refund_table,
        handoff_table=handoff_table,
        sla_table=sla_table,
        admin_table=admin_table,
        product_table=product_table,
        audit_table=audit_table,
    )


@app.post("/admin/refund/<request_no>")
@login_required
def admin_refund(request_no: str):
    status = (request.form.get("status") or "").strip().upper()
    if status not in {"APPROVED", "REJECTED"}:
        return "invalid status", 400
    ok = update_refund_status(request_no, status)
    if ok:
        write_admin_audit(session["admin_user"], "refund_update", "refund", request_no, f"status={status}")
    return redirect(url_for("admin_home"))


@app.post("/admin/handoff/<ticket_no>")
@login_required
def admin_handoff(ticket_no: str):
    status = (request.form.get("status") or "").strip().upper()
    if status not in {"PROCESSING", "CLOSED"}:
        return "invalid status", 400
    ok = update_handoff_status(ticket_no, status)
    if ok:
        write_admin_audit(session["admin_user"], "handoff_update", "handoff", ticket_no, f"status={status}")
    return redirect(url_for("admin_home"))


@app.post("/admin/sla/<reminder_no>")
@login_required
def admin_sla(reminder_no: str):
    ok = resolve_sla(reminder_no)
    if ok:
        write_admin_audit(session["admin_user"], "sla_resolve", "sla", reminder_no, "resolved")
    return redirect(url_for("admin_home"))


@app.post("/admin/user/create")
@login_required
def admin_user_create():
    username = (request.form.get("username") or "").strip()
    display_name = (request.form.get("display_name") or username).strip()
    password = request.form.get("password") or ""
    role = (request.form.get("role") or "admin").strip()
    ok = create_admin_user(username=username, password=password, display_name=display_name, role=role)
    if ok:
        write_admin_audit(session["admin_user"], "admin_create", "admin_user", username, f"role={role}")
    return redirect(url_for("admin_home"))


@app.post("/admin/user/password")
@login_required
def admin_user_password():
    username = (request.form.get("username") or "").strip()
    password = request.form.get("password") or ""
    ok = update_admin_password(username, password)
    if ok:
        write_admin_audit(session["admin_user"], "admin_password_update", "admin_user", username, "password changed")
    return redirect(url_for("admin_home"))


@app.post("/admin/user/<username>")
@login_required
def admin_user_ops(username: str):
    op = (request.form.get("op") or "").strip()
    if op == "delete":
        ok = delete_admin_user(username)
        if ok:
            write_admin_audit(session["admin_user"], "admin_delete", "admin_user", username, "deleted")
    elif op == "toggle_active":
        is_active = int(request.form.get("is_active") or "1")
        ok = update_admin_user(username, is_active=is_active)
        if ok:
            write_admin_audit(session["admin_user"], "admin_toggle_active", "admin_user", username, f"is_active={is_active}")
    return redirect(url_for("admin_home"))


@app.post("/admin/product/create")
@login_required
def admin_product_create():
    data = {
        "product_id": (request.form.get("product_id") or "").strip(),
        "product_name": (request.form.get("product_name") or "").strip(),
        "category": (request.form.get("category") or "").strip(),
        "brand": (request.form.get("brand") or "").strip(),
        "specification": (request.form.get("specification") or "").strip(),
        "price": float(request.form.get("price") or 0),
        "market_price": float(request.form.get("market_price") or 0),
        "stock": int(request.form.get("stock") or 0),
        "status": (request.form.get("status") or "上架").strip(),
        "shipping_location": (request.form.get("shipping_location") or "").strip(),
        "safety_stock": 0,
        "weight": 0,
        "barcode": "",
        "listing_date": None,
        "return_days": 7,
    }
    ok = create_product_for_admin(data)
    if ok:
        write_admin_audit(session["admin_user"], "product_create", "product", data["product_id"], "created")
    return redirect(url_for("admin_home"))


@app.post("/admin/product/update")
@login_required
def admin_product_update():
    product_id = (request.form.get("product_id") or "").strip()
    updates = {}
    for field in ["product_name", "category", "brand", "specification", "status", "shipping_location"]:
        value = request.form.get(field)
        if value is not None and value.strip() != "":
            updates[field] = value.strip()
    for field, cast in [("price", float), ("market_price", float), ("stock", int)]:
        value = request.form.get(field)
        if value is not None and str(value).strip() != "":
            updates[field] = cast(value)
    ok = update_product_for_admin(product_id, updates)
    if ok:
        write_admin_audit(session["admin_user"], "product_update", "product", product_id, f"fields={','.join(updates.keys())}")
    return redirect(url_for("admin_home"))


@app.post("/admin/product/<product_id>")
@login_required
def admin_product_ops(product_id: str):
    op = (request.form.get("op") or "").strip()
    if op == "delete":
        ok = delete_product_for_admin(product_id)
        if ok:
            write_admin_audit(session["admin_user"], "product_delete", "product", product_id, "deleted")
    return redirect(url_for("admin_home"))


@app.get("/api/snapshot")
@login_required
def api_snapshot():
    days = int(request.args.get("days", "7"))
    return jsonify(get_dashboard_snapshot(days=days))


@app.get("/api/health")
def api_health():
    return jsonify({"ok": True})


def main():
    parser = argparse.ArgumentParser(description="Admin web console")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5090)
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()
    ensure_default_admin()
    app.run(host=args.host, port=args.port, debug=args.debug)


if __name__ == "__main__":
    main()

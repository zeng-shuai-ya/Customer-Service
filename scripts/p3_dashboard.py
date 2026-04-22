import argparse
import json
import os
import sys
from html import escape

from flask import Flask, jsonify, request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.service_store import get_dashboard_snapshot, get_failed_cases

app = Flask(__name__)


def _table_from_rows(rows, columns):
    header = "".join(f"<th>{escape(col)}</th>" for col in columns)
    body_parts = []
    for row in rows:
        cells = []
        for col in columns:
            value = row.get(col, "")
            cells.append(f"<td>{escape(str(value))}</td>")
        body_parts.append("<tr>" + "".join(cells) + "</tr>")
    body = "".join(body_parts) if body_parts else f"<tr><td colspan='{len(columns)}'>No data</td></tr>"
    return f"<table><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table>"


@app.get("/")
def dashboard():
    days = int(request.args.get("days", "7"))
    failed_limit = int(request.args.get("failed_limit", "20"))

    snapshot = get_dashboard_snapshot(days=days)
    failed = get_failed_cases(limit=failed_limit)

    kpi_html = f"""
    <div class="kpi-grid">
      <div class="kpi"><h3>Total Turns</h3><p>{snapshot.get("total_turns", 0)}</p></div>
      <div class="kpi"><h3>Handoff Count</h3><p>{snapshot.get("handoff_count", 0)}</p></div>
      <div class="kpi"><h3>Handoff Rate</h3><p>{snapshot.get("handoff_rate", 0)}</p></div>
      <div class="kpi"><h3>Refund Count</h3><p>{snapshot.get("refund_count", 0)}</p></div>
      <div class="kpi"><h3>Retention Offers</h3><p>{snapshot.get("retention_offer_count", 0)}</p></div>
      <div class="kpi"><h3>Risk Events</h3><p>{snapshot.get("risk_event_count", 0)}</p></div>
    </div>
    """

    intent_table = _table_from_rows(snapshot.get("intent_stats", []), ["intent", "cnt"])
    action_table = _table_from_rows(snapshot.get("action_stats", []), ["action", "action_status", "cnt"])
    ab_table = _table_from_rows(snapshot.get("ab_exposure", []), ["variant", "cnt"])
    failed_table = _table_from_rows(
        failed,
        ["created_at", "thread_id", "user_id", "intent", "action", "action_status", "user_message", "assistant_message"],
    )

    html = f"""
    <!doctype html>
    <html>
    <head>
      <meta charset="utf-8" />
      <title>P3 Ops Dashboard</title>
      <style>
        body {{
          margin: 0;
          font-family: "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
          background: #f7f8fa;
          color: #222;
        }}
        .wrap {{
          max-width: 1200px;
          margin: 24px auto;
          padding: 0 16px 40px;
        }}
        h1, h2 {{
          margin: 0 0 12px;
        }}
        .toolbar {{
          display: flex;
          gap: 12px;
          align-items: center;
          margin-bottom: 16px;
          flex-wrap: wrap;
          background: #fff;
          padding: 12px;
          border-radius: 10px;
          box-shadow: 0 1px 4px rgba(0,0,0,0.08);
        }}
        .toolbar input {{
          width: 90px;
          padding: 6px 8px;
        }}
        .toolbar button {{
          background: #0f62fe;
          border: none;
          color: #fff;
          padding: 8px 12px;
          border-radius: 6px;
          cursor: pointer;
        }}
        .kpi-grid {{
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
          gap: 12px;
          margin: 16px 0 20px;
        }}
        .kpi {{
          background: #fff;
          border-radius: 10px;
          padding: 12px;
          box-shadow: 0 1px 4px rgba(0,0,0,0.08);
        }}
        .kpi h3 {{
          margin: 0;
          font-size: 14px;
          color: #666;
          font-weight: 600;
        }}
        .kpi p {{
          margin: 8px 0 0;
          font-size: 24px;
          font-weight: 700;
        }}
        .panel {{
          background: #fff;
          border-radius: 10px;
          box-shadow: 0 1px 4px rgba(0,0,0,0.08);
          padding: 12px;
          margin: 12px 0;
          overflow: auto;
        }}
        table {{
          width: 100%;
          border-collapse: collapse;
          font-size: 13px;
        }}
        th, td {{
          border-bottom: 1px solid #eceff3;
          text-align: left;
          padding: 8px;
          vertical-align: top;
        }}
        th {{
          background: #fafbfc;
          position: sticky;
          top: 0;
        }}
        .links {{
          margin-top: 8px;
          font-size: 13px;
        }}
      </style>
    </head>
    <body>
      <div class="wrap">
        <h1>P3 Ops Dashboard</h1>
        <div class="toolbar">
          <label>Days <input id="days" type="number" min="1" value="{days}" /></label>
          <label>Failed Limit <input id="failed_limit" type="number" min="1" value="{failed_limit}" /></label>
          <button onclick="reloadDashboard()">Reload</button>
          <div class="links">
            API:
            <a href="/api/snapshot?days={days}">/api/snapshot</a> |
            <a href="/api/failed?limit={failed_limit}">/api/failed</a>
          </div>
        </div>
        {kpi_html}
        <div class="panel"><h2>Intent Stats</h2>{intent_table}</div>
        <div class="panel"><h2>Action Stats</h2>{action_table}</div>
        <div class="panel"><h2>A/B Exposure</h2>{ab_table}</div>
        <div class="panel"><h2>Failed Cases</h2>{failed_table}</div>
      </div>
      <script>
        function reloadDashboard() {{
          const days = document.getElementById("days").value || "7";
          const failedLimit = document.getElementById("failed_limit").value || "20";
          window.location.href = `/?days=${{encodeURIComponent(days)}}&failed_limit=${{encodeURIComponent(failedLimit)}}`;
        }}
      </script>
    </body>
    </html>
    """
    return html


@app.get("/api/snapshot")
def api_snapshot():
    days = int(request.args.get("days", "7"))
    return jsonify(get_dashboard_snapshot(days=days))


@app.get("/api/failed")
def api_failed():
    limit = int(request.args.get("limit", "20"))
    return jsonify(get_failed_cases(limit=limit))


@app.get("/api/health")
def api_health():
    return jsonify({"ok": True})


def main():
    parser = argparse.ArgumentParser(description="Run local P3 ops dashboard")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5055)
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()
    app.run(host=args.host, port=args.port, debug=args.debug)


if __name__ == "__main__":
    main()

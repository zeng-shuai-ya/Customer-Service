import argparse
import json
import os
import sys
import threading
import uuid
from datetime import datetime
from typing import Any, Dict

from flask import Flask, Response, jsonify, request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.graph_service_agent import graph

app = Flask(__name__)

_sessions_lock = threading.Lock()
_sessions: Dict[str, Dict[str, Any]] = {}


def _new_user_id() -> str:
    return f"U{uuid.uuid4().hex[:8].upper()}"


def _now_text() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _safe_preview(text: str, limit: int = 24) -> str:
    value = (text or "").strip().replace("\n", " ")
    if len(value) <= limit:
        return value
    return value[:limit] + "..."


def _touch_session(session: Dict[str, Any], user_message: str = "") -> None:
    now = _now_text()
    session["updated_at"] = now
    if user_message and not session.get("title"):
        session["title"] = _safe_preview(user_message)
    if not session.get("title"):
        session["title"] = "新会话"


def _session_snapshot(thread_id: str, session: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "thread_id": thread_id,
        "title": session.get("title") or "新会话",
        "created_at": session.get("created_at"),
        "updated_at": session.get("updated_at"),
        "message_count": len(session.get("messages") or []),
    }


def _extract_reply_text(state: Dict[str, Any]) -> str:
    # 仅从最终 messages 中提取，避免在中间节点把“未后处理文本”提前推给前端
    messages = (state or {}).get("messages") or []
    if messages and len(messages) > 0:
        msg = messages[-1]
        role = getattr(msg, "type", None) if hasattr(msg, "type") else (msg.get("role") if isinstance(msg, dict) else None)
        if role in ("ai", "assistant"):
            return msg.content if hasattr(msg, "content") else msg.get("content", "")
    return ""


def _get_session(thread_id: str) -> Dict[str, Any]:
    with _sessions_lock:
        session = _sessions.get(thread_id)
        if not session:
            now = _now_text()
            session = {"messages": [], "last_product": None, "title": "新会话", "created_at": now, "updated_at": now}
            _sessions[thread_id] = session
        return session


def _serialize_messages(messages):
    rows = []
    for msg in messages or []:
        if hasattr(msg, "type"):
            role = "user" if msg.type == "human" else ("assistant" if msg.type == "ai" else msg.type)
            rows.append({"role": role, "content": msg.content or ""})
        elif isinstance(msg, dict):
            role = msg.get("role", "")
            if role == "ai":
                role = "assistant"
            rows.append({"role": role, "content": msg.get("content", "") or ""})
    return rows


@app.get("/")
def index():
    return """
<!doctype html>
<html>
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>电商客服</title>
  <style>
    :root {
      --bg: #f4f6fb;
      --card: #ffffff;
      --line: #e5e9f0;
      --text: #1d2633;
      --muted: #6e7a8a;
      --primary: #0f62fe;
      --primary-2: #3b82f6;
      --user: #0f62fe;
      --assistant: #eef3ff;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
      color: var(--text);
      background: radial-gradient(circle at 10% 20%, #eef3ff, var(--bg) 40%);
    }
    .wrap {
      max-width: 1200px;
      margin: 20px auto;
      padding: 0 14px 24px;
    }
    .layout {
      display: grid;
      grid-template-columns: 300px 1fr;
      gap: 12px;
    }
    .sidebar {
      background: var(--card);
      border: 1px solid var(--line);
      border-radius: 14px;
      box-shadow: 0 10px 24px rgba(15, 98, 254, 0.08);
      padding: 10px;
      height: 76vh;
      overflow: auto;
    }
    .history-title {
      font-size: 14px;
      font-weight: 700;
      margin-bottom: 10px;
    }
    .history-item {
      border: 1px solid var(--line);
      border-radius: 10px;
      padding: 8px;
      margin-bottom: 8px;
      background: #fafcff;
    }
    .history-item.active {
      border-color: #b7cdfd;
      background: #eef4ff;
    }
    .history-name {
      font-size: 13px;
      font-weight: 600;
      margin-bottom: 4px;
    }
    .history-meta {
      font-size: 11px;
      color: var(--muted);
      margin-bottom: 6px;
    }
    .history-actions {
      display: flex;
      gap: 6px;
    }
    .history-actions button {
      border: 1px solid #dbe8ff;
      background: #fff;
      color: #1e3a8a;
      border-radius: 8px;
      padding: 4px 8px;
      font-size: 12px;
      cursor: pointer;
    }
    .top {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 12px;
      gap: 12px;
    }
    .title {
      font-size: 22px;
      font-weight: 700;
    }
    .meta {
      color: var(--muted);
      font-size: 13px;
    }
    .card {
      background: var(--card);
      border: 1px solid var(--line);
      border-radius: 14px;
      box-shadow: 0 10px 24px rgba(15, 98, 254, 0.08);
    }
    .chat {
      height: 64vh;
      overflow: auto;
      padding: 14px;
    }
    .msg {
      display: flex;
      margin: 8px 0;
    }
    .msg.user { justify-content: flex-end; }
    .bubble {
      max-width: 78%;
      padding: 10px 12px;
      border-radius: 12px;
      line-height: 1.45;
      font-size: 14px;
      white-space: pre-wrap;
      word-break: break-word;
      border: 1px solid var(--line);
    }
    .msg.user .bubble {
      background: var(--user);
      color: #fff;
      border-color: transparent;
    }
    .msg.assistant .bubble {
      background: var(--assistant);
      color: var(--text);
    }
    .composer {
      border-top: 1px solid var(--line);
      padding: 10px;
      display: flex;
      gap: 8px;
    }
    .composer input {
      flex: 1;
      border: 1px solid var(--line);
      border-radius: 10px;
      padding: 10px 12px;
      font-size: 14px;
      outline: none;
    }
    .composer button {
      border: none;
      background: linear-gradient(135deg, var(--primary), var(--primary-2));
      color: white;
      border-radius: 10px;
      padding: 10px 16px;
      font-weight: 600;
      cursor: pointer;
    }
    .composer button.secondary {
      background: #eef3ff;
      color: #1e3a8a;
      border: 1px solid #dbe8ff;
    }
    .hint {
      margin-top: 10px;
      color: var(--muted);
      font-size: 12px;
    }
    @media (max-width: 860px) {
      .layout { grid-template-columns: 1fr; }
      .sidebar { height: auto; max-height: 260px; }
    }
    @media (max-width: 640px) {
      .chat { height: 58vh; }
      .bubble { max-width: 90%; }
      .top { flex-direction: column; align-items: flex-start; }
    }
  </style>
</head>
<body>
  <div class="wrap">
    <div class="top">
      <div>
        <div class="title">电商客服助手</div>
        <div class="meta" id="meta"></div>
      </div>
      <button class="secondary" onclick="newSession()">新会话</button>
    </div>
    <div class="layout">
      <div class="sidebar">
        <div class="history-title">会话历史</div>
        <div id="sessionList"></div>
      </div>
      <div class="card">
      <div style="padding:10px 10px 0;display:flex;gap:8px;align-items:center;">
        <input id="userIdInput" placeholder="可设置用户ID，例如 U10001" style="flex:1;border:1px solid #e5e9f0;border-radius:8px;padding:8px 10px;font-size:13px;" />
        <button class="secondary" onclick="saveUserId()" style="padding:8px 10px;">保存用户ID</button>
      </div>
      <div id="chat" class="chat"></div>
      <div class="composer">
        <input id="input" placeholder="请输入你的问题，例如：查询最近订单物流" />
        <button onclick="sendMessage()">发送</button>
      </div>
    </div>
    </div>
    <div class="hint">支持订单查询、物流、退款、优惠券、超时催单、转人工。默认会自动生成一个用户ID，避免误查到他人订单。</div>
  </div>

  <script>
    function genLocalId(prefix) {
      try {
        if (window.crypto && typeof window.crypto.randomUUID === "function") {
          return `${prefix}-${window.crypto.randomUUID()}`;
        }
      } catch (_) {}
      return `${prefix}-${Math.random().toString(16).slice(2, 10)}${Date.now().toString(16).slice(-4)}`;
    }

    function safeGetStorage(key, fallback) {
      try {
        return localStorage.getItem(key) || fallback;
      } catch (_) {
        return fallback;
      }
    }

    function safeSetStorage(key, value) {
      try {
        localStorage.setItem(key, value);
      } catch (_) {}
    }

    const state = {
      userId: safeGetStorage("user_id", "{{ default_user_id }}"),
      threadId: safeGetStorage("thread_id", genLocalId("web")),
      sending: false,
      sessions: []
    };
    safeSetStorage("user_id", state.userId);
    safeSetStorage("thread_id", state.threadId);

    const chatEl = document.getElementById("chat");
    const inputEl = document.getElementById("input");
    const metaEl = document.getElementById("meta");
    const userIdInputEl = document.getElementById("userIdInput");
    const sessionListEl = document.getElementById("sessionList");

    function refreshMeta() {
      metaEl.textContent = `用户: ${state.userId} ｜ 会话: ${state.threadId}`;
      userIdInputEl.value = state.userId;
    }

    function escapeHtml(text) {
      return (text || "")
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#39;");
    }

    function renderMessages(messages) {
      chatEl.innerHTML = "";
      for (const item of (messages || [])) {
        const role = item.role === "assistant" || item.role === "ai" ? "assistant" : "user";
        appendMessage(role, item.content || "");
      }
      if (!messages || messages.length === 0) {
        appendMessage("assistant", "你好，我是电商客服助手。你可以问我订单、物流、退款、优惠券等问题。");
      }
    }

    async function loadSessionList() {
      const res = await fetch("/api/sessions");
      const data = await res.json().catch(() => []);
      state.sessions = Array.isArray(data) ? data : [];
      renderSessionList();
    }

    function renderSessionList() {
      if (!state.sessions.length) {
        sessionListEl.innerHTML = "<div class='history-meta'>暂无历史会话</div>";
        return;
      }
      sessionListEl.innerHTML = state.sessions.map((row) => {
        const active = row.thread_id === state.threadId ? "active" : "";
        return `
          <div class="history-item ${active}">
            <div class="history-name">${escapeHtml(row.title || "新会话")}</div>
            <div class="history-meta">${escapeHtml(row.updated_at || "")} ｜ ${row.message_count || 0}条</div>
            <div class="history-actions">
              <button onclick="switchSession('${escapeHtml(row.thread_id)}')">切换</button>
              <button onclick="deleteSession('${escapeHtml(row.thread_id)}')">删除</button>
            </div>
          </div>
        `;
      }).join("");
    }

    async function switchSession(threadId) {
      try {
        const res = await fetch(`/api/session/${encodeURIComponent(threadId)}`);
        const data = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(data.error || "会话加载失败");
        state.threadId = data.thread_id || threadId;
        safeSetStorage("thread_id", state.threadId);
        renderMessages(data.messages || []);
        refreshMeta();
        await loadSessionList();
      } catch (err) {
        appendMessage("assistant", "切换会话失败：" + err.message);
      }
    }

    async function deleteSession(threadId) {
      if (!confirm("确认删除这个会话吗？删除后不可恢复。")) return;
      try {
        const res = await fetch(`/api/session/${encodeURIComponent(threadId)}`, { method: "DELETE" });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(data.error || "删除失败");
        if (state.threadId === threadId) {
          const createRes = await fetch("/api/new_session", { method: "POST" });
          const createData = await createRes.json();
          state.threadId = createData.thread_id;
          safeSetStorage("thread_id", state.threadId);
          renderMessages([]);
          refreshMeta();
        }
        await loadSessionList();
      } catch (err) {
        appendMessage("assistant", "删除会话失败：" + err.message);
      }
    }

    function saveUserId() {
      const nextId = (userIdInputEl.value || "").trim();
      if (!nextId) {
        appendMessage("assistant", "请输入有效的用户ID。");
        return;
      }
      state.userId = nextId;
      safeSetStorage("user_id", state.userId);
      appendMessage("assistant", `已切换用户ID为 ${state.userId}。`);
      refreshMeta();
    }

    function appendMessage(role, text) {
      const box = document.createElement("div");
      box.className = "msg " + (role === "user" ? "user" : "assistant");
      const bubble = document.createElement("div");
      bubble.className = "bubble";
      bubble.textContent = text;
      box.appendChild(bubble);
      chatEl.appendChild(box);
      chatEl.scrollTop = chatEl.scrollHeight;
    }

    function createTypewriterRenderer(bubbleEl) {
      const state = {
        queue: "",
        draining: false,
        finished: false,
        resolved: false,
        doneResolve: null
      };
      const done = new Promise((resolve) => { state.doneResolve = resolve; });

      function resolveDone() {
        if (!state.resolved) {
          state.resolved = true;
          state.doneResolve();
        }
      }

      function pickNextChunk() {
        if (!state.queue) return "";
        const sentenceMatch = state.queue.match(/^[\\s\\S]*?[。！？!?；;](?:\\s|$)/);
        if (sentenceMatch && sentenceMatch[0] && sentenceMatch[0].length <= 26) {
          return sentenceMatch[0];
        }
        return state.queue.slice(0, 1);
      }

      async function drain() {
        if (state.draining) return;
        state.draining = true;
        while (state.queue.length > 0) {
          const chunk = pickNextChunk();
          if (!chunk) break;
          bubbleEl.textContent += chunk;
          state.queue = state.queue.slice(chunk.length);
          chatEl.scrollTop = chatEl.scrollHeight;
          const delay = chunk.length > 1 ? 90 : 18;
          await new Promise((r) => setTimeout(r, delay));
        }
        state.draining = false;
        if (state.finished && state.queue.length === 0) {
          resolveDone();
        }
      }

      return {
        enqueue(text) {
          if (!text) return;
          state.queue += text;
          drain();
        },
        async finish() {
          state.finished = true;
          if (!state.draining && state.queue.length === 0) {
            resolveDone();
          }
          await done;
        }
      };
    }

    async function fallbackToNonStream(message, assistantBubble, renderer, reason) {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message,
          user_id: state.userId,
          thread_id: state.threadId,
          skip_user_append: true
        })
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.error || "降级请求失败");
      const note = reason ? `（流式超时，已自动降级）\\n` : "";
      assistantBubble.textContent = "";
      renderer.enqueue(note + (data.reply || "抱歉，暂无回复。"));
      await renderer.finish();
    }

    async function fetchWithTimeout(url, options, timeoutMs) {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort("STREAM_CONNECT_TIMEOUT"), timeoutMs);
      try {
        return await fetch(url, { ...options, signal: controller.signal });
      } finally {
        clearTimeout(timer);
      }
    }

    async function sendMessage() {
      const message = inputEl.value.trim();
      if (!message || state.sending) return;
      state.sending = true;
      inputEl.value = "";
      appendMessage("user", message);

      const assistantBox = document.createElement("div");
      assistantBox.className = "msg assistant";
      const assistantBubble = document.createElement("div");
      assistantBubble.className = "bubble";
      assistantBubble.textContent = "";
      assistantBox.appendChild(assistantBubble);
      chatEl.appendChild(assistantBox);
      chatEl.scrollTop = chatEl.scrollHeight;
      const renderer = createTypewriterRenderer(assistantBubble);
      const STREAM_CONNECT_TIMEOUT_MS = 7000;
      let firstDeltaReceived = false;
      let streamDone = false;

      try {
        const res = await fetchWithTimeout("/api/chat_stream", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            message,
            user_id: state.userId,
            thread_id: state.threadId
          })
        }, STREAM_CONNECT_TIMEOUT_MS);
        if (!res.ok || !res.body) {
          const data = await res.json().catch(() => ({}));
          throw new Error(data.error || "请求失败");
        }

        const reader = res.body.getReader();
        const decoder = new TextDecoder("utf-8");
        let buffer = "";
        let done = false;
        while (!done) {
          const result = await reader.read();
          done = result.done;
          if (done) break;
          buffer += decoder.decode(result.value, { stream: true });
          let idx = buffer.indexOf("\\n\\n");
          while (idx !== -1) {
            const block = buffer.slice(0, idx);
            buffer = buffer.slice(idx + 2);
            idx = buffer.indexOf("\\n\\n");
            const lines = block.split("\\n");
            for (const line of lines) {
              if (!line.startsWith("data:")) continue;
              const payload = line.slice(5).trim();
              if (!payload) continue;
              const data = JSON.parse(payload);
              if (data.type === "delta" && data.content) {
                firstDeltaReceived = true;
                renderer.enqueue(data.content);
              } else if (data.type === "done") {
                streamDone = true;
              } else if (data.type === "error") {
                throw new Error(data.message || "流式响应失败");
              }
            }
          }
        }

        if (streamDone) {
          await renderer.finish();
        } else if (!firstDeltaReceived) {
          await fallbackToNonStream(message, assistantBubble, renderer, false);
        } else {
          renderer.enqueue("\\n（流式连接中断，已展示已接收内容）");
          await renderer.finish();
        }
      } catch (err) {
        const errText = (err && err.message) ? String(err.message) : "";
        const isTimeout = errText.includes("TIMEOUT") || errText.includes("timeout") || (err && err.name === "AbortError");
        if (!firstDeltaReceived) {
          try {
            await fallbackToNonStream(message, assistantBubble, renderer, isTimeout);
          } catch (fallbackErr) {
            assistantBubble.textContent = "系统异常：" + (fallbackErr.message || err.message);
          }
        } else {
          renderer.enqueue("\\n（网络波动，已展示已接收内容）");
          await renderer.finish();
        }
      } finally {
        state.sending = false;
        inputEl.focus();
        await loadSessionList();
      }
    }

    async function newSession() {
      try {
        const res = await fetch("/api/new_session", { method: "POST" });
        const data = await res.json();
        state.threadId = data.thread_id;
        safeSetStorage("thread_id", state.threadId);
        renderMessages([]);
        appendMessage("assistant", "已创建新会话，请继续提问。");
        refreshMeta();
        await loadSessionList();
      } catch (err) {
        appendMessage("assistant", "新建会话失败：" + err.message);
      }
    }

    inputEl.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !e.isComposing) sendMessage();
    });

    window.switchSession = switchSession;
    window.deleteSession = deleteSession;

    refreshMeta();
    (async function boot() {
      try {
        const res = await fetch(`/api/session/${encodeURIComponent(state.threadId)}`);
        if (res.ok) {
          const data = await res.json();
          renderMessages(data.messages || []);
        } else {
          renderMessages([]);
        }
      } catch (_) {
        renderMessages([]);
      }
      await loadSessionList();
    })();
  </script>
</body>
</html>
""".replace("{{ default_user_id }}", _new_user_id())


@app.post("/api/new_session")
def new_session():
    thread_id = f"web-{uuid.uuid4()}"
    with _sessions_lock:
        now = _now_text()
        _sessions[thread_id] = {"messages": [], "last_product": None, "title": "新会话", "created_at": now, "updated_at": now}
    return jsonify({"thread_id": thread_id})


@app.post("/api/chat")
def api_chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    user_id = (data.get("user_id") or _new_user_id()).strip()
    thread_id = (data.get("thread_id") or f"web-{uuid.uuid4()}").strip()
    skip_user_append = bool(data.get("skip_user_append"))

    if not message:
        return jsonify({"error": "message is required"}), 400

    session = _get_session(thread_id)
    if not skip_user_append:
        session["messages"].append({"role": "user", "content": message})
        _touch_session(session, message)

    try:
        out = graph.invoke(
            {
                "messages": session["messages"],
                "last_product": session.get("last_product"),
                "user_id": user_id,
                "thread_id": thread_id,
            },
            config={"configurable": {"thread_id": thread_id}},
        )
        session["messages"] = out.get("messages", session["messages"])
        session["last_product"] = out.get("last_product")
        _touch_session(session)

        msg = session["messages"][-1]
        reply = msg.content if hasattr(msg, "content") else msg.get("content", "")
        return jsonify({"reply": reply, "thread_id": thread_id, "user_id": user_id})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.post("/api/chat_stream")
def api_chat_stream():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    user_id = (data.get("user_id") or _new_user_id()).strip()
    thread_id = (data.get("thread_id") or f"web-{uuid.uuid4()}").strip()

    if not message:
        return jsonify({"error": "message is required"}), 400

    session = _get_session(thread_id)
    session["messages"].append({"role": "user", "content": message})
    _touch_session(session, message)

    def _event(payload: Dict[str, Any]) -> str:
        return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"

    def generate():
        last_state: Dict[str, Any] = {}
        emitted_len = 0
        try:
            for state in graph.stream(
                {
                    "messages": session["messages"],
                    "last_product": session.get("last_product"),
                    "user_id": user_id,
                    "thread_id": thread_id,
                },
                config={"configurable": {"thread_id": thread_id}},
                stream_mode="values",
            ):
                if not isinstance(state, dict):
                    continue
                last_state = state
                text = _extract_reply_text(state)
                if text and len(text) > emitted_len:
                    delta = text[emitted_len:]
                    emitted_len = len(text)
                    yield _event({"type": "delta", "content": delta})

            if last_state:
                session["messages"] = last_state.get("messages", session["messages"])
                session["last_product"] = last_state.get("last_product")
                _touch_session(session)
            yield _event({"type": "done", "thread_id": thread_id, "user_id": user_id})
        except Exception as e:
            yield _event({"type": "error", "message": str(e)})

    return Response(generate(), mimetype="text/event-stream")


@app.get("/api/sessions")
def list_sessions():
    with _sessions_lock:
        rows = [_session_snapshot(thread_id, session) for thread_id, session in _sessions.items()]
    rows.sort(key=lambda x: x.get("updated_at") or "", reverse=True)
    return jsonify(rows)


@app.get("/api/session/<thread_id>")
def get_session_detail(thread_id: str):
    with _sessions_lock:
        session = _sessions.get(thread_id)
        if not session:
            return jsonify({"error": "session not found"}), 404
        data = _session_snapshot(thread_id, session)
        data["messages"] = _serialize_messages(session.get("messages") or [])
    return jsonify(data)


@app.delete("/api/session/<thread_id>")
def delete_session(thread_id: str):
    with _sessions_lock:
        exists = thread_id in _sessions
        if exists:
            del _sessions[thread_id]
    if not exists:
        return jsonify({"error": "session not found"}), 404
    return jsonify({"ok": True, "thread_id": thread_id})


@app.get("/api/health")
def health():
    return jsonify({"ok": True})


def main():
    parser = argparse.ArgumentParser(description="Simple user web chat UI")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5080)
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()
    app.run(host=args.host, port=args.port, debug=args.debug)


if __name__ == "__main__":
    main()

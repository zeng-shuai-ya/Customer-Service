# main.py
import uuid

from src.graph_service_agent import graph

thread_id = "demo-thread-1"
user_id = f"U{uuid.uuid4().hex[:8].upper()}"
messages = []  # 维护会话历史
last_product = None  # 记住上次查到的商品
print(f"[INFO] 当前用户ID: {user_id}")


def _extract_reply_text(state):
    # 仅从最终 AI message 读取，避免中间节点文本提前输出
    msgs = (state or {}).get("messages") or []
    if not msgs:
        return ""
    msg = msgs[-1]
    role = getattr(msg, "type", None) if hasattr(msg, "type") else (msg.get("role") if isinstance(msg, dict) else None)
    if role in ("ai", "assistant"):
        return msg.content if hasattr(msg, "content") else msg.get("content", "")
    return ""


while True:
    q = input("\n用户：").strip()
    if not q:
        continue
    if q.lower() in ["exit", "quit"]:
        break

    messages.append({"role": "user", "content": q})
    input_state = {"messages": messages, "last_product": last_product, "user_id": user_id, "thread_id": thread_id}
    final_state = None
    emitted = False
    print("\n客服：", end="", flush=True)
    for state in graph.stream(
        input_state,
        config={"configurable": {"thread_id": thread_id}},
        stream_mode="values",
    ):
        if not isinstance(state, dict):
            continue
        final_state = state
        text = _extract_reply_text(state)
        if text and not emitted:
            print(text, end="", flush=True)
            emitted = True
    print("")

    if final_state:
        messages = final_state.get("messages", messages)
        last_product = final_state.get("last_product")

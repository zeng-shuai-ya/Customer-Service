from typing import Annotated, Any, Dict, List

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict

from src.graph_rag_sql import graph as product_policy_graph
from src.service_store import (
    create_handoff_ticket,
    create_refund_request,
    create_sla_reminders_for_pending_refunds,
    evaluate_refund_risk,
    extract_order_id,
    get_latest_order_by_user,
    get_logistics_info,
    get_open_sla_reminders,
    get_order_by_id,
    get_retention_variant,
    grant_coupon,
    has_recent_coupon,
    log_conversation,
    upsert_user_memory,
)


class State(TypedDict):
    messages: Annotated[list, add_messages]
    user_id: str
    thread_id: str
    last_product: Dict[str, Any]
    intent: str
    order_info: Dict[str, Any]
    logistics_result: Dict[str, Any]
    refund_result: Dict[str, Any]
    coupon_result: Dict[str, Any]
    sla_result: Dict[str, Any]
    risk_result: Dict[str, Any]
    handoff_result: Dict[str, Any]
    assistant_text: str
    action: str
    action_status: str


def _last_user_text(state: State) -> str:
    messages = state.get("messages", [])
    for msg in reversed(messages):
        if hasattr(msg, "type") and msg.type == "human":
            return msg.content or ""
        if isinstance(msg, HumanMessage):
            return msg.content or ""
        if isinstance(msg, dict) and msg.get("role") == "user":
            return msg.get("content", "") or ""
    return ""


def _all_user_texts(state: State) -> List[str]:
    texts: List[str] = []
    for msg in state.get("messages", []):
        if hasattr(msg, "type") and msg.type == "human":
            texts.append((msg.content or "").strip())
        elif isinstance(msg, HumanMessage):
            texts.append((msg.content or "").strip())
        elif isinstance(msg, dict) and msg.get("role") == "user":
            texts.append((msg.get("content", "") or "").strip())
    return texts


def _consecutive_count(texts: List[str], checker) -> int:
    count = 0
    for text in reversed(texts):
        if checker(text):
            count += 1
        else:
            break
    return count


def _contains_any(text: str, keywords: List[str]) -> bool:
    return any(k in (text or "") for k in keywords)


def _is_negative_emotion(text: str) -> bool:
    return _contains_any(
        (text or "").lower(),
        ["投诉", "差评", "生气", "愤怒", "气死", "垃圾", "骗人", "欺骗", "废物", "傻", "滚", "妈的", "他妈", "cnm", "fuck", "sb"],
    )


def _is_manual_handoff_request(text: str) -> bool:
    return _contains_any(text, ["人工", "转人工", "人工客服", "我要人工", "给我人工", "接人工", "真人客服"])


def _is_unresolved_signal(text: str) -> bool:
    return _contains_any(text, ["没解决", "未解决", "还是不行", "不行", "没用", "无效", "没有回答", "答非所问", "听不懂", "看不懂", "解决不了"])


def _is_coupon_request(text: str) -> bool:
    return _contains_any(text, ["优惠券", "领券", "发券", "给券", "补偿券", "优惠码"])


def _is_sla_query(text: str) -> bool:
    return _contains_any(text, ["超时", "催一下", "催单", "进度", "还没处理", "多久", "什么时候处理"])


def _is_refund_request(text: str) -> bool:
    return _contains_any(
        text,
        [
            "申请退款",
            "我要退款",
            "我要退货",
            "我要退货退款",
            "发起退款",
            "退款申请",
            "仅退款",
            "退钱",
            "帮我退款",
            "帮我退货",
            "帮我退货退款",
            "给我退款",
            "还是退款",
            "直接退款",
            "只退款",
        ],
    )


def _is_latest_order_refund_request(text: str) -> bool:
    return _contains_any(
        text,
        [
            "最近订单退款",
            "最新订单退款",
            "最近一单退款",
            "最新一单退款",
            "对最近订单退款",
            "对最新订单退款",
            "给我退最近一单",
            "最近订单退货",
            "最新订单退货",
            "最近一单退货",
            "最新一单退货",
            "对最近订单退货",
            "对最新订单退货",
        ],
    )


def _is_logistics_query(text: str) -> bool:
    return _contains_any(text, ["物流", "快递", "运单", "配送", "运输", "在路上", "物流信息", "物流进度", "快递进度"])


def _is_latest_order_logistics_query(text: str) -> bool:
    return _contains_any(text, ["最近订单物流", "最近一单物流", "最新订单物流", "最新一单物流", "查最近订单物流"])


def _is_order_query(text: str) -> bool:
    return _contains_any(text, ["订单", "订单号", "订单状态", "我的订单", "查订单", "运单号", "物流单号", "快递单号", "签收"])


def _is_latest_order_query(text: str) -> bool:
    return _contains_any(text, ["最近订单", "最新订单", "最后一单", "最近一单", "我最近的订单", "最新一单"])


def _is_shipping_policy_query(text: str) -> bool:
    return _contains_any(text, ["发货地", "从哪里发货", "哪里发货", "发货规则", "多久发货", "发货时效"])


def _is_refund_policy_query(text: str) -> bool:
    return _contains_any(text, ["怎么退货", "如何退货", "退款流程", "退货规则", "退款规则", "退款政策", "售后规则"])


def _has_order_context(text: str) -> bool:
    if not text:
        return False
    return bool(extract_order_id(text) or _is_latest_order_query(text) or _contains_any(text, ["订单号", "订单", "这单", "那单"]))


def _is_reject_retention(text: str) -> bool:
    return _contains_any(text, ["不要优惠券", "不接受优惠券", "还是退款", "只退款", "直接退款", "不要挽留", "不要补偿"])


def _format_order_status(status: str) -> str:
    mapping = {
        "CREATED": "已创建",
        "PAID": "已支付",
        "SHIPPED": "已发货",
        "DELIVERED": "已签收",
        "CANCELLED": "已取消",
        "REFUNDED": "已退款",
    }
    return mapping.get(status, status or "未知")


def _normalize_text(text: str) -> str:
    if not text:
        return ""
    return "".join(str(text).strip().split()).lower()


def _strip_user_echo_prefix(answer: str, user_query: str) -> str:
    """去掉回答开头对用户问题的重复复述。"""
    if not answer or not user_query:
        return answer or ""

    cleaned = (answer or "").lstrip()
    q_norm = _normalize_text(user_query)
    if not q_norm:
        return cleaned

    for _ in range(2):
        if not cleaned:
            break
        prefix_end = -1
        candidate_norm = ""
        for idx, ch in enumerate(cleaned):
            if not ch.isspace():
                candidate_norm += ch.lower()
            if len(candidate_norm) > len(q_norm):
                break
            if candidate_norm == q_norm:
                prefix_end = idx
                break
        if prefix_end == -1:
            break
        cleaned = cleaned[prefix_end + 1 :].lstrip(" \t\r\n，。,:：；;!?！？")
    return cleaned or answer


def intent_node(state: State) -> Dict[str, Any]:
    q = _last_user_text(state).strip()
    user_texts = _all_user_texts(state)
    consecutive_unresolved = _consecutive_count(user_texts, _is_unresolved_signal)
    consecutive_handoff = _consecutive_count(user_texts, _is_manual_handoff_request)

    if _is_negative_emotion(q) or consecutive_unresolved >= 3 or consecutive_handoff >= 3:
        return {"intent": "handoff"}
    if _is_sla_query(q):
        return {"intent": "sla"}
    if _is_coupon_request(q):
        return {"intent": "coupon"}
    if _is_refund_request(q) or _is_latest_order_refund_request(q):
        return {"intent": "refund"}
    if _is_refund_policy_query(q):
        return {"intent": "refund_policy"}
    if _is_shipping_policy_query(q):
        return {"intent": "product_policy"}
    if _is_logistics_query(q) and (_has_order_context(q) or _is_latest_order_logistics_query(q)):
        return {"intent": "logistics"}
    if _is_order_query(q) or extract_order_id(q):
        return {"intent": "order_query"}
    return {"intent": "product_policy"}


def order_query_node(state: State) -> Dict[str, Any]:
    q = _last_user_text(state)
    user_id = state.get("user_id", "U10001")
    order_id = extract_order_id(q)

    order = None
    if order_id:
        order = get_order_by_id(order_id, user_id=user_id)
    elif _is_latest_order_query(q):
        order = get_latest_order_by_user(user_id)

    if not order and not order_id and not _is_latest_order_query(q):
        return {"order_info": {}, "action": "order_query", "action_status": "ORDER_ID_REQUIRED"}
    if not order:
        return {"order_info": {}, "action": "order_query", "action_status": "NOT_FOUND"}
    return {"order_info": order, "action": "order_query", "action_status": "OK"}


def logistics_node(state: State) -> Dict[str, Any]:
    q = _last_user_text(state)
    user_id = state.get("user_id", "U10001")
    order_id = extract_order_id(q)
    if not order_id and _is_latest_order_logistics_query(q):
        latest = get_latest_order_by_user(user_id)
        order_id = latest["order_id"] if latest else None
    if not order_id:
        return {
            "logistics_result": {
                "ok": False,
                "code": "ORDER_ID_REQUIRED",
                "message": "请提供订单号（如 ORD202604220001）后查询物流；若要查最近一单物流，请说“查询最近订单物流”。",
            },
            "action": "logistics_query",
            "action_status": "FAILED",
        }
    result = get_logistics_info(order_id=order_id, user_id=user_id)
    return {"logistics_result": result, "action": "logistics_query", "action_status": "OK" if result.get("ok") else "FAILED"}


def refund_node(state: State) -> Dict[str, Any]:
    q = _last_user_text(state)
    user_id = state.get("user_id", "U10001")
    order_id = extract_order_id(q)
    if not order_id and _is_latest_order_refund_request(q):
        latest = get_latest_order_by_user(user_id)
        order_id = latest["order_id"] if latest else None
    if not order_id:
        return {
            "refund_result": {
                "ok": False,
                "code": "ORDER_ID_REQUIRED",
                "message": "请提供订单号（如 ORD202604220001）后再申请退款；如果要退最近一单，请直接说“对最近订单退款”。",
            },
            "action": "refund_apply",
            "action_status": "FAILED",
        }

    risk = evaluate_refund_risk(user_id=user_id, order_id=order_id)
    if risk.get("blocked"):
        ticket = create_handoff_ticket(
            user_id=user_id,
            thread_id=state.get("thread_id", "demo-thread-1"),
            reason="退款风险规则触发",
            summary=f"order_id={order_id}; score={risk.get('risk_score')}; reasons={','.join(risk.get('reasons', []))}",
        )
        return {
            "risk_result": risk,
            "refund_result": {
                "ok": False,
                "code": "RISK_BLOCKED",
                "message": f"该退款申请需人工审核，已为您创建工单 {ticket.get('ticket_no')}。",
            },
            "action": "refund_risk_blocked",
            "action_status": "BLOCKED",
        }

    order = get_order_by_id(order_id, user_id=user_id)
    if not order:
        return {
            "risk_result": risk,
            "refund_result": {"ok": False, "code": "ORDER_NOT_FOUND", "message": "未找到该订单，或订单不属于当前用户。"},
            "action": "refund_apply",
            "action_status": "FAILED",
        }

    retention_eligible = order.get("order_status") in ("SHIPPED", "DELIVERED")
    reject_retention = _is_reject_retention(q)
    already_compensated = has_recent_coupon(user_id=user_id, order_id=order_id, scene="refund_retention", days=7)

    if retention_eligible and (not reject_retention) and (not already_compensated):
        variant = get_retention_variant(user_id=user_id, exp_name="refund_retention_ab")
        coupon_amount = 8
        threshold_amount = 59
        if variant == "B":
            coupon_amount = 10
            threshold_amount = 79

        coupon = grant_coupon(
            user_id=user_id,
            order_id=order_id,
            scene="refund_retention",
            amount=coupon_amount,
            threshold_amount=threshold_amount,
            valid_days=3,
            note=f"retention_ab={variant}",
        )
        return {
            "risk_result": risk,
            "refund_result": {
                "ok": False,
                "code": "RETENTION_OFFERED",
                "message": "我先为您申请了补偿优惠券，若您仍要退款请回复“还是退款+订单号”。",
                "order_id": order_id,
                "coupon": coupon,
                "variant": variant,
            },
            "action": "refund_retention",
            "action_status": "OFFERED",
        }

    result = create_refund_request(order_id=order_id, user_id=user_id, reason=q)
    return {
        "risk_result": risk,
        "refund_result": result,
        "action": "refund_apply",
        "action_status": "OK" if result.get("ok") else "FAILED",
    }


def refund_policy_node(state: State) -> Dict[str, Any]:
    text = (
        "退货可在订单页发起“退货退款”：\n"
        "1) 选择要退货的订单并提交原因；\n"
        "2) 按页面给出的退货地址/上门取件寄回商品；\n"
        "3) 仓库验收通过后原路退款。\n"
        "如需我直接帮你处理，请提供订单号，或说“最新订单退货”。"
    )
    return {"assistant_text": text, "action": "refund_policy", "action_status": "OK"}


def coupon_node(state: State) -> Dict[str, Any]:
    user_id = state.get("user_id", "U10001")
    if has_recent_coupon(user_id=user_id, scene="manual_coupon", days=7):
        return {
            "coupon_result": {"ok": False, "code": "COUPON_COOLDOWN", "message": "您近7天已领取过优惠券，暂不可重复领取。"},
            "action": "coupon_grant",
            "action_status": "FAILED",
        }

    coupon = grant_coupon(
        user_id=user_id,
        order_id=None,
        scene="manual_coupon",
        amount=5,
        threshold_amount=39,
        valid_days=3,
        note="manual_coupon",
    )
    return {"coupon_result": {"ok": True, "code": "COUPON_GRANTED", "coupon": coupon}, "action": "coupon_grant", "action_status": "OK"}


def sla_node(state: State) -> Dict[str, Any]:
    user_id = state.get("user_id", "U10001")
    created = create_sla_reminders_for_pending_refunds(timeout_hours=24)
    reminders = get_open_sla_reminders(user_id=user_id, limit=5)
    return {"sla_result": {"ok": True, "created_count": created.get("created", 0), "reminders": reminders}, "action": "sla_check", "action_status": "OK"}


def handoff_node(state: State) -> Dict[str, Any]:
    user_id = state.get("user_id", "U10001")
    thread_id = state.get("thread_id", "demo-thread-1")
    user_texts = _all_user_texts(state)[-6:]
    summary = " | ".join(t for t in user_texts if t)[:500]
    result = create_handoff_ticket(user_id=user_id, thread_id=thread_id, reason="用户请求转人工或对话未解决", summary=summary)
    return {"handoff_result": result, "action": "handoff", "action_status": "OK" if result.get("ok") else "FAILED"}


def product_policy_node(state: State) -> Dict[str, Any]:
    out = product_policy_graph.invoke(
        {"messages": state.get("messages", []), "last_product": state.get("last_product")},
        config={"configurable": {"thread_id": state.get("thread_id", "demo-thread-1")}},
    )
    messages = out.get("messages", [])
    text = ""
    if messages:
        msg = messages[-1]
        text = msg.content if hasattr(msg, "content") else msg.get("content", "")
    return {"assistant_text": text, "last_product": out.get("last_product"), "action": "product_policy", "action_status": "OK"}


def respond_node(state: State) -> Dict[str, Any]:
    intent = state.get("intent", "")
    text = state.get("assistant_text", "")
    user_q = _last_user_text(state)

    if intent == "order_query":
        order = state.get("order_info") or {}
        if not order:
            if state.get("action_status") == "ORDER_ID_REQUIRED":
                text = "请提供订单号（如 ORD202604220001）后再查询；如果要查最近一单，请直接说“查询最近订单状态”。"
            else:
                text = "未查到您的订单信息，请确认订单号是否正确。"
        else:
            text = (
                f"已为您查询到订单 {order.get('order_id')}：状态为{_format_order_status(order.get('order_status'))}，"
                f"物流公司 {order.get('shipping_company') or '暂无'}，运单号 {order.get('shipping_no') or '暂无'}，"
                f"发货地 {order.get('shipping_location') or '暂无'}。"
            )
    elif intent == "logistics":
        logistics = state.get("logistics_result") or {}
        if logistics.get("ok"):
            events = logistics.get("events", [])
            latest_event = events[-1]["desc"] if events else "暂无轨迹更新"
            text = (
                f"订单 {logistics.get('order_id')} 当前状态：{_format_order_status(logistics.get('order_status'))}。"
                f"物流公司 {logistics.get('shipping_company')}，运单号 {logistics.get('shipping_no')}，最新轨迹：{latest_event}。"
            )
        else:
            text = logistics.get("message") or "物流查询失败，请稍后重试。"
    elif intent == "refund":
        refund = state.get("refund_result") or {}
        if refund.get("code") == "RETENTION_OFFERED":
            coupon = refund.get("coupon") or {}
            variant = refund.get("variant", "A")
            text = (
                f"我先为您申请了挽留优惠券（策略{variant}）：满{coupon.get('threshold_amount', 0):.0f}减{coupon.get('amount', 0):.0f}，"
                f"券号 {coupon.get('coupon_no')}，{coupon.get('valid_days', 3)}天内有效。"
                "如果您仍要退款，请回复“还是退款+订单号”。"
            )
        elif refund.get("ok"):
            text = f"已为您提交退款申请，申请单号 {refund.get('request_no')}。客服会尽快审核处理。"
        else:
            text = refund.get("message") or "退款申请失败，请稍后重试。"
    elif intent == "coupon":
        coupon_result = state.get("coupon_result") or {}
        if coupon_result.get("ok"):
            coupon = coupon_result.get("coupon") or {}
            text = (
                f"已为您发放优惠券：满{coupon.get('threshold_amount', 0):.0f}减{coupon.get('amount', 0):.0f}，"
                f"券号 {coupon.get('coupon_no')}，{coupon.get('valid_days', 3)}天内有效。"
            )
        else:
            text = coupon_result.get("message") or "优惠券领取失败，请稍后重试。"
    elif intent == "sla":
        sla = state.get("sla_result") or {}
        reminders = sla.get("reminders", [])
        if reminders:
            top = reminders[0]
            text = f"已为您检查进度，当前有{len(reminders)}条超时提醒。最新：{top.get('message')}（编号 {top.get('reminder_no')}）。"
        else:
            text = "已为您检查，暂无超时待处理任务。"
    elif intent == "handoff":
        handoff = state.get("handoff_result") or {}
        if handoff.get("ok"):
            text = f"我已为您转接人工客服，工单号 {handoff.get('ticket_no')}。请稍候。"
        else:
            text = "当前转人工失败，请稍后重试。"
    elif not text:
        text = "抱歉，我暂时无法处理该请求，请稍后再试。"

    # 兜底：移除“先重复一遍用户原话”问题
    text = _strip_user_echo_prefix(text, user_q).strip() or text

    return {"assistant_text": text, "messages": [AIMessage(content=text)]}


def log_node(state: State) -> Dict[str, Any]:
    user_texts = _all_user_texts(state)
    user_message = user_texts[-1] if user_texts else ""
    assistant_message = state.get("assistant_text", "")
    user_id = state.get("user_id", "U10001")
    intent = state.get("intent", "unknown")
    action = state.get("action", "unknown")
    action_status = state.get("action_status", "UNKNOWN")

    try:
        log_conversation(
            thread_id=state.get("thread_id", "demo-thread-1"),
            user_id=user_id,
            turn_no=len(user_texts),
            user_message=user_message,
            assistant_message=assistant_message,
            intent=intent,
            action=action,
            action_status=action_status,
        )
        risk_result = state.get("risk_result") or {}
        upsert_user_memory(
            user_id=user_id,
            intent=intent,
            action=action,
            action_status=action_status,
            refund_delta=1 if action in ("refund_apply", "refund_retention", "refund_risk_blocked") else 0,
            handoff_delta=1 if action == "handoff" else 0,
            coupon_delta=1 if action in ("coupon_grant", "refund_retention") else 0,
            risk_level=risk_result.get("risk_level"),
        )
    except Exception as e:
        print(f"[WARN] 写入会话日志失败: {e}")
    return {}


def route_by_intent(state: State) -> str:
    intent = state.get("intent", "")
    if intent in ("order_query", "logistics", "refund", "refund_policy", "coupon", "sla", "handoff", "product_policy"):
        return intent
    return "product_policy"


builder = StateGraph(State)
builder.add_node("intent", intent_node)
builder.add_node("order_query", order_query_node)
builder.add_node("logistics", logistics_node)
builder.add_node("refund", refund_node)
builder.add_node("refund_policy", refund_policy_node)
builder.add_node("coupon", coupon_node)
builder.add_node("sla", sla_node)
builder.add_node("handoff", handoff_node)
builder.add_node("product_policy", product_policy_node)
builder.add_node("respond", respond_node)
builder.add_node("log", log_node)

builder.add_edge(START, "intent")
builder.add_conditional_edges("intent", route_by_intent)
builder.add_edge("order_query", "respond")
builder.add_edge("logistics", "respond")
builder.add_edge("refund", "respond")
builder.add_edge("refund_policy", "respond")
builder.add_edge("coupon", "respond")
builder.add_edge("sla", "respond")
builder.add_edge("handoff", "respond")
builder.add_edge("product_policy", "respond")
builder.add_edge("respond", "log")
builder.add_edge("log", END)

graph = builder.compile()

# src/graph_rag_sql.py
import os

from typing_extensions import TypedDict
from typing import Annotated, Any, Dict, List

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import HumanMessage, AIMessage

from src.rag_store import retrieve_policy
from src.product_store import extract_product_id, search_products, get_product_by_id
from src.config import DEEPSEEK_API_BASE

from langchain_openai import ChatOpenAI


class State(TypedDict):
    messages: Annotated[list, add_messages]
    need_rag: bool
    need_sql: bool
    rag_hits: List[Dict[str, Any]]
    products: List[Dict[str, Any]]
    last_product: Dict[str, Any]  # 记住最近一次查询到的商品，用于上下文补全


llm = ChatOpenAI(
    model="deepseek-chat",
    temperature=0,
    openai_api_key=os.getenv("DEEPSEEK_API_KEY"),
    openai_api_base=DEEPSEEK_API_BASE,
)


# ========== 辅助函数 ==========
def get_history_messages(state: State) -> str:
    """获取当前会话的历史消息（拼接格式），用于提供上下文"""
    messages = state.get("messages", [])
    if not messages:
        return ""

    lines = []
    for msg in messages:
        if hasattr(msg, 'type') and msg.type == 'human':
            lines.append(f"用户：{msg.content}")
        elif hasattr(msg, 'type') and msg.type == 'ai':
            lines.append(f"客服：{msg.content}")
        elif isinstance(msg, HumanMessage):
            lines.append(f"用户：{msg.content}")
        elif isinstance(msg, AIMessage):
            lines.append(f"客服：{msg.content}")
        elif isinstance(msg, dict):
            role = msg.get("role", "")
            content = msg.get("content", "")
            if role == "user":
                lines.append(f"用户：{content}")
            elif role == "ai" or role == "assistant":
                lines.append(f"客服：{content}")
    return "\n".join(lines)

def get_last_user_message(state: State) -> str:
    """获取最后一条用户消息的内容"""
    messages = state.get("messages", [])
    if not messages:
        return ""

    # 从后往前找最后一条用户消息
    for msg in reversed(messages):
        if hasattr(msg, 'type') and msg.type == 'human':
            return msg.content
        if isinstance(msg, HumanMessage):
            return msg.content
        if isinstance(msg, dict):
            if msg.get("role") == "user":
                return msg.get("content", "")

    return ""

def get_user_messages(state: State) -> List[str]:
    """按时间顺序提取用户消息文本。"""
    messages = state.get("messages", [])
    items: List[str] = []
    for msg in messages:
        if hasattr(msg, "type") and msg.type == "human":
            items.append((msg.content or "").strip())
        elif isinstance(msg, HumanMessage):
            items.append((msg.content or "").strip())
        elif isinstance(msg, dict) and msg.get("role") == "user":
            items.append((msg.get("content", "") or "").strip())
    return items

def is_negative_emotion(text: str) -> bool:
    """简单情绪检测：命中强负向词时视为情绪恶劣。"""
    if not text:
        return False
    bad_keywords = [
        "投诉", "差评", "生气", "愤怒", "气死", "垃圾", "骗人", "欺骗",
        "废物", "傻", "滚", "妈的", "他妈", "cnm", "fuck", "sb"
    ]
    lowered = text.lower()
    return any(k in lowered for k in bad_keywords)

def is_manual_handoff_request(text: str) -> bool:
    """识别用户是否明确要求人工客服。"""
    if not text:
        return False
    keywords = ["人工", "转人工", "人工客服", "我要人工", "给我人工", "接人工", "真人客服"]
    lowered = text.lower()
    return any(k in lowered for k in keywords)

def is_unresolved_signal(text: str) -> bool:
    """识别问题未解决的表达。"""
    if not text:
        return False
    keywords = [
        "没解决", "未解决", "还是不行", "不行", "没用", "无效",
        "没有回答", "答非所问", "听不懂", "看不懂", "解决不了"
    ]
    lowered = text.lower()
    return any(k in lowered for k in keywords)

def count_recent_consecutive(user_messages: List[str], checker) -> int:
    """从最新消息向前统计连续命中的用户消息数。"""
    count = 0
    for text in reversed(user_messages):
        if checker(text):
            count += 1
        else:
            break
    return count


def _normalize_text(text: str) -> str:
    if not text:
        return ""
    return "".join(str(text).strip().split()).lower()


def _strip_user_echo_prefix(answer: str, user_query: str) -> str:
    """去掉回答开头重复复述用户问题的内容。"""
    if not answer or not user_query:
        return answer or ""

    cleaned = (answer or "").lstrip()
    q_norm = _normalize_text(user_query)
    if not q_norm:
        return cleaned

    # 最多剥离两次，处理“问句被重复两遍”的情况
    for _ in range(2):
        if not cleaned:
            break
        # 按字符遍历，找到与 user_query 归一化完全匹配的最短前缀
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


# ========== 节点函数 ==========
def route_node(state: State) -> Dict[str, Any]:
    """路由节点：判断需要 RAG 还是 SQL"""
    q = get_last_user_message(state)

    if not q:
        return {"need_rag": False, "need_sql": False, "rag_hits": [], "products": [], "last_product": state.get("last_product")}

    rag_keywords = ["退货", "退款", "发票", "价保", "保修", "物流", "时效",
                    "发货地", "从哪里发货", "哪里发货", "改地址", "取消订单", "优惠券", "规则", "政策", "售后"]
    sql_keywords = ["库存", "有货", "还有吗", "多少钱", "价格", "规格",
                    "品牌", "商品", "推荐", "对比", "哪个好"]

    need_rag = any(k in q for k in rag_keywords)
    need_sql = any(k in q for k in sql_keywords) or (extract_product_id(q) is not None)

    # 如果都不命中，默认走 SQL（查商品）
    if not need_rag and not need_sql:
        need_sql = True

    print(f"[DEBUG] need_rag={need_rag}, need_sql={need_sql}")  # 调试用
    return {"need_rag": need_rag, "need_sql": need_sql, "rag_hits": [], "products": [], "last_product": state.get("last_product")}


def rag_node(state: State) -> Dict[str, Any]:
    """RAG 节点：检索政策文档"""
    q = get_last_user_message(state)
    if not q:
        return {"rag_hits": [], "last_product": state.get("last_product")}

    print(f"[DEBUG] RAG检索: {q}")
    hits = retrieve_policy(q, k=4)
    for h in hits:
        if "text" in h:
            h["text"] = h["text"][:900]
    return {"rag_hits": hits, "last_product": state.get("last_product")}


def sql_node(state: State) -> Dict[str, Any]:
    """SQL 节点：查询商品数据"""
    q = get_last_user_message(state)
    if not q:
        return {"products": [], "last_product": state.get("last_product")}

    print(f"[DEBUG] SQL查询: {q}")
    pid = extract_product_id(q)
    if pid:
        p = get_product_by_id(pid)
        return {"products": [p] if p else [], "last_product": p if p else state.get("last_product")}

    # 清洗查询词：去除"多少钱/库存/有货"等辅助词，保留核心商品关键词
    import re
    cleaned = re.sub(r"(多少钱|价格|库存|有货|还有吗|能买|推荐|我要|怎么|是否|发货地|在哪里)", " ", q)
    cleaned = " ".join(cleaned.split()).strip()
    if not cleaned:
        last = state.get("last_product")
        if last and last.get("product_id"):
            enriched = get_product_by_id(last["product_id"])
            if enriched:
                return {"products": [], "last_product": enriched}
        return {"products": [], "last_product": last}

    items = search_products(cleaned, limit=5)
    print(f"[DEBUG] 找到 {len(items)} 个商品")
    # 记住查到的第一个商品作为上下文
    last = items[0] if items else state.get("last_product")
    return {"products": items, "last_product": last}


def generate_node(state: State) -> Dict[str, Any]:
    """生成节点：基于检索结果生成回答"""
    q = get_last_user_message(state)
    hits = state.get("rag_hits", [])
    products = state.get("products", [])
    last_product = state.get("last_product")
    history = get_history_messages(state)
    user_messages = get_user_messages(state)
    consecutive_unresolved = count_recent_consecutive(user_messages, is_unresolved_signal)
    consecutive_manual_handoff = count_recent_consecutive(user_messages, is_manual_handoff_request)

    # 转人工规则：
    # 1) 用户情绪恶劣
    # 2) 连续 3 次明确表示未解决
    # 3) 连续 3 次要求人工
    if (
        is_negative_emotion(q)
        or consecutive_unresolved >= 3
        or consecutive_manual_handoff >= 3
    ):
        if is_negative_emotion(q):
            reason = "检测到您当前情绪较激动"
        elif consecutive_unresolved >= 3:
            reason = "您已连续反馈问题未解决"
        else:
            reason = "您已连续要求人工客服"
        handoff_msg = (
            f"{reason}，我已为您转接人工客服，请稍候。"
            "为加快处理，您可以补充订单号和问题截图。"
        )
        return {"messages": [AIMessage(content=handoff_msg)], "last_product": last_product}

    print(f"[DEBUG] 生成回答, RAG命中={len(hits)}, 商品命中={len(products)}, 上次商品={last_product.get('product_name') if last_product else None}")

    # 构建政策上下文
    policy_ctx = []
    for i, h in enumerate(hits, 1):
        meta = h.get("meta", {})
        policy_ctx.append(
            f"[政策证据{i}] {meta.get('title', '')}\n{h.get('text', '')[:500]}"
        )

    # 库存状态映射
    def get_stock_status(stock):
        try:
            s = int(stock)
        except:
            return "未知"
        if s > 100:
            return "库存充足，如需要购买，请返回上一级下单"
        elif s >= 50:
            return "库存正常，如需要购买，请返回上一级下单"
        elif s >= 20:
            return "库存偏少，如需要购买，请返回上一级下单"
        elif s >= 10:
            return "库存紧张，如需要购买，请返回上一级下单"
        elif s >= 5:
            return "库存告急，如需要购买，请返回上一级下单"
        elif s >= 1:
            return "即将售罄，如需要购买，请返回上一级下单"
        else:
            return "缺货"

    # 构建商品上下文（当前查询结果 + 上次商品作为上下文兜底）
    product_ctx = []
    for i, p in enumerate(products, 1):
        if not p:
            continue
        stock_val = p.get('stock', 0)
        stock_status = get_stock_status(stock_val)
        shipping_location = p.get('shipping_location') or "未提供"
        product_ctx.append(
            f"[商品{i}] {p.get('product_id')} | {p.get('product_name')} | "
            f"售价:¥{p.get('price')} | 市场价:¥{p.get('market_price')} | "
            f"{stock_status} | 发货地:{shipping_location} | 规格:{p.get('specification', '')}"
        )

    # 如果当前没查到商品但有上次商品，加到上下文让 LLM 参考
    if not product_ctx and last_product:
        stock_val = last_product.get('stock', 0)
        stock_status = get_stock_status(stock_val)
        shipping_location = last_product.get('shipping_location') or "未提供"
        product_ctx.append(
            f"[参考商品] {last_product.get('product_id')} | {last_product.get('product_name')} | "
            f"售价:¥{last_product.get('price')} | 市场价:¥{last_product.get('market_price')} | "
            f"{stock_status} | 发货地:{shipping_location} | 规格:{last_product.get('specification', '')}"
        )

    prompt = (
            "你是专业的电商客服助手。请严格根据【商品数据】和【政策证据】回答用户问题。\n\n"
            "规则：\n"
            "1. 必须基于提供的数据回答，不要编造信息\n"
            "2. 只回答用户询问的内容，不要主动提及库存、规格等其他未询问的信息\n"
            "2.1 不要复述用户原话，不要把“用户问题”再重复输出\n"
            "3. 如果问到退换货/售后/政策，必须引用【政策证据】\n"
            "4. 如果没有相关数据，友好告知用户并建议联系人工客服\n"
            "5. 回答要简洁、专业、有礼貌\n"
            "6. 结合【历史对话】理解用户意图，如果当前问题省略了商品名称，要联系上下文推断\n"
            "7. 如果商品有市场价且售价低于市场价，回答时要突出显示优惠金额和折扣力度\n\n"
            + ("【历史对话】\n" + history + "\n\n" if history else "")
            + f"用户问题：{q}\n\n"
            "【商品数据】\n" + ("\n".join(product_ctx) if product_ctx else "（未找到相关商品）") + "\n\n"
            "【政策证据】\n" + ("\n\n".join(policy_ctx) if policy_ctx else "（未找到相关政策）")
    )

    try:
        resp = llm.invoke(prompt)
        final_text = _strip_user_echo_prefix(resp.content, q).strip()
        return {"messages": [AIMessage(content=final_text or resp.content)], "last_product": last_product}
    except Exception as e:
        print(f"[ERROR] LLM调用失败: {e}")
        return {"messages": [AIMessage(content="抱歉，我现在无法回答这个问题，请稍后再试或联系人工客服。")], "last_product": last_product}

# ========== 构建图 ==========
def route_after_route(state: State) -> List[str]:
    """路由决策：决定下一步去哪些节点"""
    nodes = []
    if state.get("need_sql"):
        nodes.append("sql")
    if state.get("need_rag"):
        nodes.append("rag")
    if not nodes:
        nodes.append("generate")
    print(f"[DEBUG] 路由到: {nodes}")
    return nodes


# 创建图
builder = StateGraph(State)

# 添加节点
builder.add_node("route", route_node)
builder.add_node("rag", rag_node)
builder.add_node("sql", sql_node)
builder.add_node("generate", generate_node)

# 添加边
builder.add_edge(START, "route")
builder.add_conditional_edges("route", route_after_route)
builder.add_edge("sql", "generate")
builder.add_edge("rag", "generate")
builder.add_edge("generate", END)

# 编译图
graph = builder.compile()
if os.getenv("PRINT_GRAPH_MERMAID", "0") == "1":
    print(graph.get_graph().draw_mermaid())

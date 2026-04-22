import random
import re
import json
import hashlib
from datetime import datetime, timedelta
from typing import Any, Dict, Optional, List

import pymysql

from src.config import MYSQL_CONFIG

MYSQL = dict(
    **MYSQL_CONFIG,
    cursorclass=pymysql.cursors.DictCursor,
)


def _conn():
    return pymysql.connect(**MYSQL)


_service_schema_ready = False


def ensure_service_schema() -> None:
    """Ensure P0 service tables exist before any query/write."""
    global _service_schema_ready
    if _service_schema_ready:
        return

    statements = [
        """
        CREATE TABLE IF NOT EXISTS orders (
            id INT AUTO_INCREMENT PRIMARY KEY,
            order_id VARCHAR(32) NOT NULL UNIQUE,
            user_id VARCHAR(32) NOT NULL,
            order_status VARCHAR(20) NOT NULL DEFAULT 'CREATED',
            payment_amount DECIMAL(10,2) NOT NULL DEFAULT 0,
            shipping_company VARCHAR(64),
            shipping_no VARCHAR(64),
            shipping_location VARCHAR(100),
            shipping_address VARCHAR(255),
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            paid_at DATETIME NULL,
            delivered_at DATETIME NULL,
            updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_user_id (user_id),
            INDEX idx_order_status (order_status),
            INDEX idx_updated_at (updated_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """,
        """
        CREATE TABLE IF NOT EXISTS refund_requests (
            id INT AUTO_INCREMENT PRIMARY KEY,
            request_no VARCHAR(32) NOT NULL UNIQUE,
            order_id VARCHAR(32) NOT NULL,
            user_id VARCHAR(32) NOT NULL,
            refund_reason VARCHAR(500),
            refund_status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_refund_order_id (order_id),
            INDEX idx_refund_user_id (user_id),
            INDEX idx_refund_status (refund_status)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """,
        """
        CREATE TABLE IF NOT EXISTS handoff_tickets (
            id INT AUTO_INCREMENT PRIMARY KEY,
            ticket_no VARCHAR(32) NOT NULL UNIQUE,
            user_id VARCHAR(32) NOT NULL,
            thread_id VARCHAR(64) NOT NULL,
            handoff_reason VARCHAR(255),
            conversation_summary TEXT,
            ticket_status VARCHAR(20) NOT NULL DEFAULT 'OPEN',
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_handoff_user_id (user_id),
            INDEX idx_handoff_thread_id (thread_id),
            INDEX idx_handoff_status (ticket_status)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """,
        """
        CREATE TABLE IF NOT EXISTS conversation_logs (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            thread_id VARCHAR(64) NOT NULL,
            user_id VARCHAR(32) NOT NULL,
            turn_no INT NOT NULL,
            user_message TEXT NOT NULL,
            assistant_message TEXT NOT NULL,
            intent VARCHAR(32) NOT NULL,
            action VARCHAR(32) NOT NULL,
            action_status VARCHAR(32) NOT NULL,
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_conv_thread_turn (thread_id, turn_no),
            INDEX idx_conv_user_time (user_id, created_at),
            INDEX idx_conv_intent (intent)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """,
        """
        CREATE TABLE IF NOT EXISTS coupon_grants (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            coupon_no VARCHAR(32) NOT NULL UNIQUE,
            user_id VARCHAR(32) NOT NULL,
            order_id VARCHAR(32) NULL,
            scene VARCHAR(32) NOT NULL,
            amount DECIMAL(10,2) NOT NULL,
            threshold_amount DECIMAL(10,2) NOT NULL,
            valid_days INT NOT NULL DEFAULT 7,
            coupon_status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
            note VARCHAR(255),
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            expires_at DATETIME NOT NULL,
            INDEX idx_coupon_user_scene (user_id, scene),
            INDEX idx_coupon_order (order_id),
            INDEX idx_coupon_status_expire (coupon_status, expires_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """,
        """
        CREATE TABLE IF NOT EXISTS user_memory (
            user_id VARCHAR(32) PRIMARY KEY,
            preference_json TEXT,
            risk_level VARCHAR(20) NOT NULL DEFAULT 'LOW',
            total_refund_requests INT NOT NULL DEFAULT 0,
            total_handoffs INT NOT NULL DEFAULT 0,
            total_coupon_grants INT NOT NULL DEFAULT 0,
            last_intent VARCHAR(32),
            last_action VARCHAR(32),
            last_action_status VARCHAR(32),
            last_seen_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """,
        """
        CREATE TABLE IF NOT EXISTS risk_events (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            user_id VARCHAR(32) NOT NULL,
            event_type VARCHAR(32) NOT NULL,
            severity VARCHAR(20) NOT NULL,
            risk_score INT NOT NULL DEFAULT 0,
            details VARCHAR(500),
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_risk_user_time (user_id, created_at),
            INDEX idx_risk_severity_time (severity, created_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """,
        """
        CREATE TABLE IF NOT EXISTS sla_reminders (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            reminder_no VARCHAR(32) NOT NULL UNIQUE,
            object_type VARCHAR(32) NOT NULL,
            object_id VARCHAR(32) NOT NULL,
            user_id VARCHAR(32) NOT NULL,
            reminder_level VARCHAR(20) NOT NULL DEFAULT 'NORMAL',
            reminder_status VARCHAR(20) NOT NULL DEFAULT 'OPEN',
            message VARCHAR(500) NOT NULL,
            remind_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            resolved_at DATETIME NULL,
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_sla_user_status (user_id, reminder_status),
            INDEX idx_sla_object_status (object_type, object_id, reminder_status),
            INDEX idx_sla_remind_at (remind_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """,
        """
        CREATE TABLE IF NOT EXISTS retention_experiments (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            exp_name VARCHAR(64) NOT NULL,
            user_id VARCHAR(32) NOT NULL,
            variant VARCHAR(8) NOT NULL,
            exposed_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE KEY uk_exp_user (exp_name, user_id),
            INDEX idx_exp_variant_time (exp_name, variant, exposed_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """,
    ]

    with _conn() as conn:
        with conn.cursor() as cur:
            for sql in statements:
                cur.execute(sql)
        conn.commit()
    _service_schema_ready = True


def extract_order_id(text: str) -> Optional[str]:
    if not text:
        return None
    upper_text = text.upper()
    patterns = [
        r"(?<![A-Z0-9])ORD\d{6,}(?![A-Z0-9])",
        r"(?<![A-Z0-9])OD\d{6,}(?![A-Z0-9])",
        r"(?<![A-Z0-9])ORDER\d{6,}(?![A-Z0-9])",
    ]
    for pattern in patterns:
        match = re.search(pattern, upper_text)
        if match:
            return match.group(0)
    return None


def get_order_by_id(order_id: str, user_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
    ensure_service_schema()
    if not order_id:
        return None
    sql = """
    SELECT order_id, user_id, order_status, payment_amount, shipping_company, shipping_no,
           shipping_location, shipping_address, created_at, paid_at, delivered_at, updated_at
    FROM orders
    WHERE order_id=%s
    """
    params = [order_id]
    if user_id:
        sql += " AND user_id=%s"
        params.append(user_id)
    sql += " LIMIT 1"
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchone()


def get_latest_order_by_user(user_id: str) -> Optional[Dict[str, Any]]:
    ensure_service_schema()
    sql = """
    SELECT order_id, user_id, order_status, payment_amount, shipping_company, shipping_no,
           shipping_location, shipping_address, created_at, paid_at, delivered_at, updated_at
    FROM orders
    WHERE user_id=%s
    ORDER BY updated_at DESC, created_at DESC
    LIMIT 1
    """
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (user_id,))
            return cur.fetchone()


def _make_no(prefix: str) -> str:
    now = datetime.now().strftime("%Y%m%d%H%M%S")
    tail = random.randint(1000, 9999)
    return f"{prefix}{now}{tail}"


def get_user_memory(user_id: str) -> Dict[str, Any]:
    ensure_service_schema()
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT user_id, preference_json, risk_level, total_refund_requests,
                       total_handoffs, total_coupon_grants, last_intent, last_action,
                       last_action_status, last_seen_at, updated_at
                FROM user_memory
                WHERE user_id=%s
                LIMIT 1
                """,
                (user_id,),
            )
            row = cur.fetchone()
            if not row:
                return {
                    "user_id": user_id,
                    "preferences": {},
                    "risk_level": "LOW",
                    "total_refund_requests": 0,
                    "total_handoffs": 0,
                    "total_coupon_grants": 0,
                }
            prefs = {}
            pref_text = row.get("preference_json")
            if pref_text:
                try:
                    prefs = json.loads(pref_text)
                except Exception:
                    prefs = {}
            row["preferences"] = prefs
            return row


def upsert_user_memory(
    user_id: str,
    intent: str,
    action: str,
    action_status: str,
    refund_delta: int = 0,
    handoff_delta: int = 0,
    coupon_delta: int = 0,
    risk_level: Optional[str] = None,
) -> None:
    ensure_service_schema()
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO user_memory
                (user_id, preference_json, risk_level, total_refund_requests, total_handoffs, total_coupon_grants,
                 last_intent, last_action, last_action_status, last_seen_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
                ON DUPLICATE KEY UPDATE
                    risk_level = %s,
                    total_refund_requests = total_refund_requests + %s,
                    total_handoffs = total_handoffs + %s,
                    total_coupon_grants = total_coupon_grants + %s,
                    last_intent = VALUES(last_intent),
                    last_action = VALUES(last_action),
                    last_action_status = VALUES(last_action_status),
                    last_seen_at = NOW()
                """,
                (
                    user_id,
                    "{}",
                    risk_level or "LOW",
                    max(0, refund_delta),
                    max(0, handoff_delta),
                    max(0, coupon_delta),
                    intent,
                    action,
                    action_status,
                    risk_level or "LOW",
                    refund_delta,
                    handoff_delta,
                    coupon_delta,
                ),
            )
            conn.commit()


def record_risk_event(user_id: str, event_type: str, severity: str, risk_score: int, details: str) -> None:
    ensure_service_schema()
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO risk_events (user_id, event_type, severity, risk_score, details)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (user_id, event_type, severity, risk_score, details[:500]),
            )
            conn.commit()


def evaluate_refund_risk(user_id: str, order_id: str) -> Dict[str, Any]:
    ensure_service_schema()
    risk_score = 0
    reasons = []

    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT COUNT(*) AS cnt
                FROM refund_requests
                WHERE user_id=%s AND created_at >= %s
                """,
                (user_id, datetime.now() - timedelta(days=7)),
            )
            refund_7d = int((cur.fetchone() or {}).get("cnt", 0))
            if refund_7d >= 3:
                risk_score += 70
                reasons.append("近7天退款申请次数过高")
            elif refund_7d == 2:
                risk_score += 35
                reasons.append("近7天退款申请偏多")

            cur.execute(
                """
                SELECT COUNT(*) AS cnt
                FROM coupon_grants
                WHERE user_id=%s AND scene='refund_retention' AND created_at >= %s
                """,
                (user_id, datetime.now() - timedelta(days=7)),
            )
            coupons_7d = int((cur.fetchone() or {}).get("cnt", 0))
            if coupons_7d >= 2:
                risk_score += 30
                reasons.append("近7天已领取多张挽留券")

    blocked = risk_score >= 80
    level = "HIGH" if risk_score >= 80 else ("MEDIUM" if risk_score >= 40 else "LOW")
    if risk_score > 0:
        record_risk_event(
            user_id=user_id,
            event_type="refund_risk_check",
            severity=level,
            risk_score=risk_score,
            details=f"order_id={order_id}; reasons={'/'.join(reasons)}",
        )
    return {"blocked": blocked, "risk_score": risk_score, "risk_level": level, "reasons": reasons}


def create_sla_reminders_for_pending_refunds(timeout_hours: int = 24) -> Dict[str, Any]:
    ensure_service_schema()
    cutoff = datetime.now() - timedelta(hours=timeout_hours)
    created = 0
    reminder_nos = []

    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT request_no, order_id, user_id, created_at
                FROM refund_requests
                WHERE refund_status='PENDING' AND created_at <= %s
                """,
                (cutoff,),
            )
            rows = cur.fetchall() or []
            for row in rows:
                cur.execute(
                    """
                    SELECT id
                    FROM sla_reminders
                    WHERE object_type='refund' AND object_id=%s AND reminder_status='OPEN'
                    LIMIT 1
                    """,
                    (row["request_no"],),
                )
                exists = cur.fetchone()
                if exists:
                    continue
                reminder_no = _make_no("SLA")
                message = f"退款单{row['request_no']}已超时待处理，请人工跟进。"
                cur.execute(
                    """
                    INSERT INTO sla_reminders
                    (reminder_no, object_type, object_id, user_id, reminder_level, reminder_status, message, remind_at)
                    VALUES (%s, 'refund', %s, %s, 'HIGH', 'OPEN', %s, NOW())
                    """,
                    (reminder_no, row["request_no"], row["user_id"], message),
                )
                created += 1
                reminder_nos.append(reminder_no)
            conn.commit()

    return {"created": created, "reminder_nos": reminder_nos, "timeout_hours": timeout_hours}


def get_open_sla_reminders(user_id: str, limit: int = 5) -> List[Dict[str, Any]]:
    ensure_service_schema()
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT reminder_no, object_type, object_id, reminder_level, message, remind_at
                FROM sla_reminders
                WHERE user_id=%s AND reminder_status='OPEN'
                ORDER BY remind_at DESC
                LIMIT %s
                """,
                (user_id, limit),
            )
            return cur.fetchall() or []


def get_retention_variant(user_id: str, exp_name: str = "refund_retention_ab") -> str:
    ensure_service_schema()
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT variant
                FROM retention_experiments
                WHERE exp_name=%s AND user_id=%s
                LIMIT 1
                """,
                (exp_name, user_id),
            )
            row = cur.fetchone()
            if row and row.get("variant"):
                return row["variant"]

            digest = hashlib.md5(f"{exp_name}:{user_id}".encode("utf-8")).hexdigest()
            bucket = int(digest[:8], 16) % 100
            variant = "A" if bucket < 50 else "B"
            cur.execute(
                """
                INSERT INTO retention_experiments (exp_name, user_id, variant)
                VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE variant=VALUES(variant)
                """,
                (exp_name, user_id, variant),
            )
            conn.commit()
            return variant


def get_dashboard_snapshot(days: int = 7) -> Dict[str, Any]:
    ensure_service_schema()
    since = datetime.now() - timedelta(days=days)
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT COUNT(*) AS cnt FROM conversation_logs WHERE created_at >= %s",
                (since,),
            )
            total_turns = int((cur.fetchone() or {}).get("cnt", 0))

            cur.execute(
                "SELECT COUNT(*) AS cnt FROM handoff_tickets WHERE created_at >= %s",
                (since,),
            )
            handoff_cnt = int((cur.fetchone() or {}).get("cnt", 0))

            cur.execute(
                "SELECT COUNT(*) AS cnt FROM refund_requests WHERE created_at >= %s",
                (since,),
            )
            refund_cnt = int((cur.fetchone() or {}).get("cnt", 0))

            cur.execute(
                """
                SELECT intent, COUNT(*) AS cnt
                FROM conversation_logs
                WHERE created_at >= %s
                GROUP BY intent
                ORDER BY cnt DESC
                """,
                (since,),
            )
            intents = cur.fetchall() or []

            cur.execute(
                """
                SELECT action, action_status, COUNT(*) AS cnt
                FROM conversation_logs
                WHERE created_at >= %s
                GROUP BY action, action_status
                ORDER BY cnt DESC
                """,
                (since,),
            )
            actions = cur.fetchall() or []

            cur.execute(
                """
                SELECT variant, COUNT(*) AS cnt
                FROM retention_experiments
                WHERE exp_name='refund_retention_ab' AND exposed_at >= %s
                GROUP BY variant
                """,
                (since,),
            )
            ab_exposure = cur.fetchall() or []

            cur.execute(
                """
                SELECT COUNT(*) AS cnt
                FROM coupon_grants
                WHERE scene='refund_retention' AND created_at >= %s
                """,
                (since,),
            )
            retention_offer_cnt = int((cur.fetchone() or {}).get("cnt", 0))

            cur.execute(
                """
                SELECT COUNT(*) AS cnt
                FROM risk_events
                WHERE created_at >= %s
                """,
                (since,),
            )
            risk_cnt = int((cur.fetchone() or {}).get("cnt", 0))

    handoff_rate = (handoff_cnt / total_turns) if total_turns else 0
    return {
        "window_days": days,
        "total_turns": total_turns,
        "handoff_count": handoff_cnt,
        "handoff_rate": round(handoff_rate, 4),
        "refund_count": refund_cnt,
        "retention_offer_count": retention_offer_cnt,
        "risk_event_count": risk_cnt,
        "intent_stats": intents,
        "action_stats": actions,
        "ab_exposure": ab_exposure,
    }


def get_failed_cases(limit: int = 20) -> List[Dict[str, Any]]:
    ensure_service_schema()
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT thread_id, user_id, turn_no, user_message, assistant_message, intent, action, action_status, created_at
                FROM conversation_logs
                WHERE action_status IN ('FAILED', 'BLOCKED')
                ORDER BY created_at DESC
                LIMIT %s
                """,
                (limit,),
            )
            return cur.fetchall() or []


def _hash_password(raw_password: str) -> str:
    return hashlib.sha256((raw_password or "").encode("utf-8")).hexdigest()


def ensure_default_admin(username: str = "admin", password: str = "admin123") -> None:
    ensure_service_schema()
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS admin_users (
                    id BIGINT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(64) NOT NULL UNIQUE,
                    password_hash VARCHAR(128) NOT NULL,
                    display_name VARCHAR(64) NOT NULL,
                    role VARCHAR(32) NOT NULL DEFAULT 'admin',
                    is_active TINYINT NOT NULL DEFAULT 1,
                    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS admin_audit_logs (
                    id BIGINT AUTO_INCREMENT PRIMARY KEY,
                    admin_username VARCHAR(64) NOT NULL,
                    action_type VARCHAR(64) NOT NULL,
                    target_type VARCHAR(32) NOT NULL,
                    target_id VARCHAR(64) NOT NULL,
                    detail VARCHAR(500),
                    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_admin_audit_time (admin_username, created_at),
                    INDEX idx_admin_target (target_type, target_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
            )
            cur.execute(
                """
                INSERT INTO admin_users (username, password_hash, display_name, role, is_active)
                VALUES (%s, %s, %s, 'admin', 1)
                ON DUPLICATE KEY UPDATE username=VALUES(username)
                """,
                (username, _hash_password(password), "系统管理员"),
            )
        conn.commit()


def verify_admin_login(username: str, password: str) -> bool:
    ensure_default_admin()
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT password_hash, is_active
                FROM admin_users
                WHERE username=%s
                LIMIT 1
                """,
                (username,),
            )
            row = cur.fetchone()
            if not row or int(row.get("is_active", 0)) != 1:
                return False
            return row.get("password_hash") == _hash_password(password)


def list_pending_refunds(limit: int = 100) -> List[Dict[str, Any]]:
    ensure_service_schema()
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT request_no, order_id, user_id, refund_reason, refund_status, created_at, updated_at
                FROM refund_requests
                WHERE refund_status='PENDING'
                ORDER BY created_at ASC
                LIMIT %s
                """,
                (limit,),
            )
            return cur.fetchall() or []


def list_open_handoffs(limit: int = 100) -> List[Dict[str, Any]]:
    ensure_service_schema()
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT ticket_no, user_id, thread_id, handoff_reason, conversation_summary, ticket_status, created_at, updated_at
                FROM handoff_tickets
                WHERE ticket_status='OPEN'
                ORDER BY created_at ASC
                LIMIT %s
                """,
                (limit,),
            )
            return cur.fetchall() or []


def list_open_sla(limit: int = 100) -> List[Dict[str, Any]]:
    ensure_service_schema()
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT reminder_no, object_type, object_id, user_id, reminder_level, message, remind_at, reminder_status
                FROM sla_reminders
                WHERE reminder_status='OPEN'
                ORDER BY remind_at ASC
                LIMIT %s
                """,
                (limit,),
            )
            return cur.fetchall() or []


def update_refund_status(request_no: str, new_status: str) -> bool:
    ensure_service_schema()
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE refund_requests
                SET refund_status=%s, updated_at=NOW()
                WHERE request_no=%s
                """,
                (new_status, request_no),
            )
            ok = cur.rowcount > 0
        conn.commit()
    return ok


def update_handoff_status(ticket_no: str, new_status: str) -> bool:
    ensure_service_schema()
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE handoff_tickets
                SET ticket_status=%s, updated_at=NOW()
                WHERE ticket_no=%s
                """,
                (new_status, ticket_no),
            )
            ok = cur.rowcount > 0
        conn.commit()
    return ok


def resolve_sla(reminder_no: str) -> bool:
    ensure_service_schema()
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE sla_reminders
                SET reminder_status='RESOLVED', resolved_at=NOW()
                WHERE reminder_no=%s
                """,
                (reminder_no,),
            )
            ok = cur.rowcount > 0
        conn.commit()
    return ok


def write_admin_audit(admin_username: str, action_type: str, target_type: str, target_id: str, detail: str = "") -> None:
    ensure_default_admin()
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO admin_audit_logs (admin_username, action_type, target_type, target_id, detail)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (admin_username, action_type, target_type, target_id, (detail or "")[:500]),
            )
        conn.commit()


def list_admin_audits(limit: int = 100) -> List[Dict[str, Any]]:
    ensure_default_admin()
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT admin_username, action_type, target_type, target_id, detail, created_at
                FROM admin_audit_logs
                ORDER BY created_at DESC
                LIMIT %s
                """,
                (limit,),
            )
            return cur.fetchall() or []


def list_admin_users(limit: int = 100) -> List[Dict[str, Any]]:
    ensure_default_admin()
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT username, display_name, role, is_active, created_at, updated_at
                FROM admin_users
                ORDER BY created_at DESC
                LIMIT %s
                """,
                (limit,),
            )
            return cur.fetchall() or []


def create_admin_user(username: str, password: str, display_name: str, role: str = "admin") -> bool:
    ensure_default_admin()
    if not username or not password:
        return False
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO admin_users (username, password_hash, display_name, role, is_active)
                VALUES (%s, %s, %s, %s, 1)
                """,
                (username.strip(), _hash_password(password), (display_name or username).strip(), (role or "admin").strip()),
            )
        conn.commit()
    return True


def update_admin_user(username: str, display_name: Optional[str] = None, role: Optional[str] = None, is_active: Optional[int] = None) -> bool:
    ensure_default_admin()
    sets = []
    params: List[Any] = []
    if display_name is not None:
        sets.append("display_name=%s")
        params.append(display_name.strip())
    if role is not None:
        sets.append("role=%s")
        params.append(role.strip())
    if is_active is not None:
        sets.append("is_active=%s")
        params.append(int(is_active))
    if not sets:
        return False
    params.append(username)
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(f"UPDATE admin_users SET {', '.join(sets)}, updated_at=NOW() WHERE username=%s", params)
            ok = cur.rowcount > 0
        conn.commit()
    return ok


def update_admin_password(username: str, new_password: str) -> bool:
    ensure_default_admin()
    if not new_password:
        return False
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE admin_users SET password_hash=%s, updated_at=NOW() WHERE username=%s",
                (_hash_password(new_password), username),
            )
            ok = cur.rowcount > 0
        conn.commit()
    return ok


def delete_admin_user(username: str) -> bool:
    ensure_default_admin()
    if username == "admin":
        return False
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM admin_users WHERE username=%s", (username,))
            ok = cur.rowcount > 0
        conn.commit()
    return ok


def list_products_for_admin(keyword: str = "", limit: int = 200) -> List[Dict[str, Any]]:
    ensure_service_schema()
    sql = """
    SELECT product_id, product_name, category, brand, specification, price, market_price,
           stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
    FROM products
    """
    params: List[Any] = []
    keyword = (keyword or "").strip()
    if keyword:
        sql += """
        WHERE product_id LIKE %s OR product_name LIKE %s OR category LIKE %s OR brand LIKE %s
        """
        like = f"%{keyword}%"
        params.extend([like, like, like, like])
    sql += " ORDER BY listing_date DESC, product_id ASC LIMIT %s"
    params.append(limit)
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() or []


def create_product_for_admin(data: Dict[str, Any]) -> bool:
    ensure_service_schema()
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO products (
                    product_id, product_name, category, brand, specification, price, market_price,
                    stock, safety_stock, status, shipping_location, weight, barcode, listing_date, return_days
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    data.get("product_id"),
                    data.get("product_name"),
                    data.get("category"),
                    data.get("brand"),
                    data.get("specification"),
                    data.get("price", 0),
                    data.get("market_price", 0),
                    data.get("stock", 0),
                    data.get("safety_stock", 0),
                    data.get("status", "上架"),
                    data.get("shipping_location"),
                    data.get("weight", 0),
                    data.get("barcode"),
                    data.get("listing_date"),
                    data.get("return_days", 7),
                ),
            )
        conn.commit()
    return True


def update_product_for_admin(product_id: str, updates: Dict[str, Any]) -> bool:
    ensure_service_schema()
    allow_fields = [
        "product_name",
        "category",
        "brand",
        "specification",
        "price",
        "market_price",
        "stock",
        "safety_stock",
        "status",
        "shipping_location",
        "weight",
        "barcode",
        "listing_date",
        "return_days",
    ]
    sets = []
    params: List[Any] = []
    for field in allow_fields:
        if field in updates:
            sets.append(f"{field}=%s")
            params.append(updates[field])
    if not sets:
        return False
    params.append(product_id)
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(f"UPDATE products SET {', '.join(sets)} WHERE product_id=%s", params)
            ok = cur.rowcount > 0
        conn.commit()
    return ok


def delete_product_for_admin(product_id: str) -> bool:
    ensure_service_schema()
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM products WHERE product_id=%s", (product_id,))
            ok = cur.rowcount > 0
        conn.commit()
    return ok


def has_recent_coupon(
    user_id: str,
    order_id: Optional[str] = None,
    scene: str = "refund_retention",
    days: int = 7,
) -> bool:
    ensure_service_schema()
    sql = """
    SELECT coupon_no
    FROM coupon_grants
    WHERE user_id=%s
      AND scene=%s
      AND created_at >= %s
    """
    params = [user_id, scene, datetime.now() - timedelta(days=days)]
    if order_id:
        sql += " AND (order_id=%s OR order_id IS NULL)"
        params.append(order_id)
    sql += " LIMIT 1"
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            row = cur.fetchone()
            return bool(row)


def grant_coupon(
    user_id: str,
    scene: str,
    amount: float,
    threshold_amount: float,
    valid_days: int = 7,
    order_id: Optional[str] = None,
    note: str = "",
) -> Dict[str, Any]:
    ensure_service_schema()
    coupon_no = _make_no("CP")
    expires_at = datetime.now() + timedelta(days=valid_days)
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO coupon_grants
                (coupon_no, user_id, order_id, scene, amount, threshold_amount, valid_days, coupon_status, note, expires_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, 'ACTIVE', %s, %s)
                """,
                (
                    coupon_no,
                    user_id,
                    order_id,
                    scene,
                    amount,
                    threshold_amount,
                    valid_days,
                    note,
                    expires_at,
                ),
            )
            conn.commit()
    return {
        "ok": True,
        "coupon_no": coupon_no,
        "amount": float(amount),
        "threshold_amount": float(threshold_amount),
        "valid_days": int(valid_days),
        "expires_at": expires_at.strftime("%Y-%m-%d %H:%M:%S"),
    }


def get_logistics_info(order_id: str, user_id: Optional[str] = None) -> Dict[str, Any]:
    ensure_service_schema()
    order = get_order_by_id(order_id, user_id=user_id) if order_id else None
    if not order:
        return {"ok": False, "code": "ORDER_NOT_FOUND", "message": "未找到对应订单，无法查询物流。"}

    status = order.get("order_status")
    events = []
    created_at = order.get("created_at")
    paid_at = order.get("paid_at")
    delivered_at = order.get("delivered_at")
    shipping_location = order.get("shipping_location") or "仓库"
    shipping_address = order.get("shipping_address") or "收货地址"
    shipping_company = order.get("shipping_company") or "待分配"
    shipping_no = order.get("shipping_no") or "待分配"

    if created_at:
        events.append({"time": str(created_at), "desc": "订单已创建"})
    if paid_at:
        events.append({"time": str(paid_at), "desc": "订单已支付"})

    if status in ("SHIPPED", "DELIVERED", "REFUNDED", "CANCELLED"):
        ship_time = paid_at or created_at or datetime.now()
        events.append({"time": str(ship_time), "desc": f"包裹已从{shipping_location}发出"})
        events.append({"time": str(ship_time), "desc": f"{shipping_company}已揽件，运单号{shipping_no}"})

    if status == "DELIVERED":
        events.append({"time": str(delivered_at or datetime.now()), "desc": f"包裹已签收，签收地：{shipping_address}"})
    elif status == "SHIPPED":
        eta = datetime.now() + timedelta(days=1)
        events.append({"time": eta.strftime("%Y-%m-%d %H:%M:%S"), "desc": "预计1天内送达"})

    return {
        "ok": True,
        "order_id": order.get("order_id"),
        "order_status": status,
        "shipping_company": shipping_company,
        "shipping_no": shipping_no,
        "shipping_location": shipping_location,
        "events": events,
    }


def create_refund_request(order_id: str, user_id: str, reason: str) -> Dict[str, Any]:
    ensure_service_schema()
    order = get_order_by_id(order_id, user_id=user_id)
    if not order:
        return {"ok": False, "code": "ORDER_NOT_FOUND", "message": "未找到该订单，或订单不属于当前用户。"}

    if order["order_status"] in ("REFUNDED", "CANCELLED"):
        return {"ok": False, "code": "ORDER_CLOSED", "message": "该订单状态不支持再次发起退款。"}

    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT request_no, refund_status
                FROM refund_requests
                WHERE order_id=%s AND user_id=%s
                ORDER BY created_at DESC
                LIMIT 1
                """,
                (order_id, user_id),
            )
            latest = cur.fetchone()
            if latest and latest["refund_status"] in ("PENDING", "APPROVED"):
                return {
                    "ok": False,
                    "code": "DUPLICATE_REFUND",
                    "message": f"该订单已有退款申请（{latest['request_no']}），请耐心等待处理。",
                }

            request_no = _make_no("RF")
            cur.execute(
                """
                INSERT INTO refund_requests (request_no, order_id, user_id, refund_reason, refund_status)
                VALUES (%s, %s, %s, %s, 'PENDING')
                """,
                (request_no, order_id, user_id, reason or "用户发起退款申请"),
            )
            conn.commit()
            return {
                "ok": True,
                "code": "CREATED",
                "request_no": request_no,
                "order_id": order_id,
                "message": "退款申请已创建，客服会尽快处理。",
            }


def create_handoff_ticket(user_id: str, thread_id: str, reason: str, summary: str) -> Dict[str, Any]:
    ensure_service_schema()
    ticket_no = _make_no("TK")
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO handoff_tickets (ticket_no, user_id, thread_id, handoff_reason, conversation_summary, ticket_status)
                VALUES (%s, %s, %s, %s, %s, 'OPEN')
                """,
                (ticket_no, user_id, thread_id, reason, summary),
            )
            conn.commit()
    return {"ok": True, "ticket_no": ticket_no}


def log_conversation(
    thread_id: str,
    user_id: str,
    turn_no: int,
    user_message: str,
    assistant_message: str,
    intent: str,
    action: str,
    action_status: str,
) -> None:
    ensure_service_schema()
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO conversation_logs
                (thread_id, user_id, turn_no, user_message, assistant_message, intent, action, action_status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    thread_id,
                    user_id,
                    turn_no,
                    user_message,
                    assistant_message,
                    intent,
                    action,
                    action_status,
                ),
            )
            conn.commit()

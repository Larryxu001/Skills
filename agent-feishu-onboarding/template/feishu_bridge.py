#!/usr/bin/env python3
"""Feishu (Lark) long-connection bridge for an AI agent employee.
Receives im.message.receive_v1 via WebSocket (no inbound port needed),
appends the owner's messages to inbox.jsonl (pending) and acks in-chat.
Config: $FEISHU_DIR/config.json (see config.example.json)
Inbox:  $FEISHU_DIR/inbox.jsonl
"""
import json, os, threading, time, urllib.request

DIR = os.environ.get("FEISHU_DIR", "/bridge")
CFG_PATH = os.path.join(DIR, "config.json")
INBOX = os.path.join(DIR, "inbox.jsonl")
API = "https://open.feishu.cn/open-apis"
_token = {"v": "", "exp": 0}

def cfg():
    try:
        return json.load(open(CFG_PATH))
    except Exception:
        return {}

def tenant_token():
    if _token["v"] and time.time() < _token["exp"] - 60:
        return _token["v"]
    c = cfg()
    body = json.dumps({"app_id": c.get("app_id", ""), "app_secret": c.get("app_secret", "")}).encode()
    req = urllib.request.Request(API + "/auth/v3/tenant_access_token/internal", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        d = json.loads(r.read().decode())
    _token["v"] = d["tenant_access_token"]
    _token["exp"] = time.time() + d.get("expire", 7200)
    return _token["v"]

def send_text(chat_id, text):
    body = json.dumps({"receive_id": chat_id, "msg_type": "text",
                       "content": json.dumps({"text": text}, ensure_ascii=False)}).encode()
    req = urllib.request.Request(API + "/im/v1/messages?receive_id_type=chat_id", data=body,
                                 headers={"Content-Type": "application/json",
                                          "Authorization": "Bearer " + tenant_token()})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())

# --- persistent message dedup ---
# Seen ids survive inbox truncation/rotation: message-seen.json (last 5000),
# merged at startup with ids still present in inbox.jsonl.
SEEN_PATH = os.path.join(DIR, "message-seen.json")
_lock = threading.Lock()

def _seen_order_load():
    order = []
    try:
        if os.path.exists(SEEN_PATH):
            d = json.load(open(SEEN_PATH))
            if isinstance(d, list):
                order = [str(x) for x in d]
    except Exception:
        pass
    if os.path.exists(INBOX):
        for line in open(INBOX):
            try:
                mid = json.loads(line)["feishu_id"]
            except Exception:
                continue
            if mid not in order:
                order.append(mid)
    return order[-5000:]

_SEEN_ORDER = _seen_order_load()
SEEN = set(_SEEN_ORDER)

def _seen_mark(mid):
    if not mid:
        return
    with _lock:
        if mid in SEEN:
            return
        SEEN.add(mid)
        _SEEN_ORDER.append(mid)
        del _SEEN_ORDER[:-5000]
        try:
            tmp = SEEN_PATH + ".tmp"
            with open(tmp, "w") as f:
                json.dump(_SEEN_ORDER, f)
            os.replace(tmp, SEEN_PATH)
        except Exception as e:
            print("seen persist failed", e, flush=True)

def append(rec):
    with _lock:
        with open(INBOX, "a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

def classify(sender_id, sender_type, chat_id, mentions, chat_type="group"):
    """Return message/mention/None per all-hands @ wake rules."""
    c = cfg()
    if sender_id and sender_id == c.get("bot_open_id"):
        return None  # own bot, anti-loop
    if sender_type == "app":
        pass
    # In groups, only respond when @me or @all
    if chat_type == "group":
        hit = False
        for m in mentions or []:
            key = m.get("key") if isinstance(m, dict) else getattr(m, "key", "")
            mid = ""
            if isinstance(m, dict):
                mid = (m.get("id") or {}).get("open_id", "") if isinstance(m.get("id"), dict) else ""
            else:
                mid = m.id.open_id if getattr(m, "id", None) else ""
            if key == "@_all" or (mid and mid == c.get("bot_open_id")):
                hit = True
        if not hit:
            return None
    owner = c.get("owner_open_id", "")
    if owner and sender_id == owner:
        # In all-hands, if owner @s specific people (not me, not @all), stay silent
        if chat_id == c.get("all_hands_chat_id") and mentions:
            hit = False
            for m in mentions:
                key = m.get("key") if isinstance(m, dict) else getattr(m, "key", "")
                mid = ""
                if isinstance(m, dict):
                    mid = (m.get("id") or {}).get("open_id", "") if isinstance(m.get("id"), dict) else ""
                else:
                    mid = m.id.open_id if getattr(m, "id", None) else ""
                if key == "@_all" or (mid and mid == c.get("bot_open_id")):
                    hit = True
            if not hit:
                return None
        return "message"
    if chat_id == c.get("all_hands_chat_id"):
        for m in mentions or []:
            key = m.get("key") if isinstance(m, dict) else getattr(m, "key", "")
            mid = ""
            if isinstance(m, dict):
                mid = (m.get("id") or {}).get("open_id", "") if isinstance(m.get("id"), dict) else ""
            else:
                mid = m.id.open_id if getattr(m, "id", None) else ""
            if key == "@_all" or (mid and mid == c.get("bot_open_id")):
                return "mention"
    return None

def on_message(data):
    try:
        ev = data.event
        msg = ev.message
        sender = ev.sender
        sender_id = sender.sender_id.open_id if sender and sender.sender_id else ""
        sender_type = sender.sender_type if sender else ""
        if msg.message_id in SEEN:
            return
        mentions = getattr(msg, "mentions", None) or []
        # Feishu @_all may arrive with empty mentions; placeholder is in text.
        _raw = ""
        if msg.message_type == "text":
            try:
                _raw = json.loads(msg.content).get("text", "")
            except Exception:
                _raw = msg.content or ""
        if "@_all" in _raw.split():
            mentions = list(mentions) + [{"key": "@_all", "id": {"open_id": ""}}]
        kind = classify(sender_id, sender_type, msg.chat_id, mentions, msg.chat_type)
        if kind is None:
            _seen_mark(msg.message_id)
            return
        text = ""
        if msg.message_type == "text":
            try:
                text = json.loads(msg.content).get("text", "")
            except Exception:
                text = msg.content or ""
        rec = {
            "feishu_id": msg.message_id,
            "status": "pending",
            "type": kind,
            "sender_open_id": sender_id,
            "chat_id": msg.chat_id,
            "chat_type": msg.chat_type,
            "message_type": msg.message_type,
            "text": text.strip(),
            "ts": int(time.time()),
        }
        append(rec)
        _seen_mark(msg.message_id)
        print("inbox+", kind, rec["chat_type"], sender_id, text[:60], flush=True)
        if kind == "message":
            try:
                send_text(msg.chat_id, "收到，%s 处理中…" % (cfg().get("employee_name") or "员工"))
            except Exception as e:
                print("ack failed", e, flush=True)
    except Exception as e:
        print("on_message error", e, flush=True)

def _on_card_action_orig(data):
    try:
        ev = data.event
        action = ev.action
        value = action.value if action else {}
        operator = ev.operator.open_id if ev.operator else ""
        rec = {
            "feishu_id": "card_" + str(int(time.time() * 1000)),
            "status": "pending",
            "type": "card_action",
            "sender_open_id": operator,
            "chat_id": ev.context.open_chat_id if ev.context else "",
            "chat_type": "group",
            "message_type": "card_action",
            "text": json.dumps(value, ensure_ascii=False),
            "ts": int(time.time()),
        }
        append(rec)
        print("inbox+ card_action", operator, rec["text"][:80], flush=True)
        from lark_oapi.event.callback.model.p2_card_action_trigger import (
            P2CardActionTriggerResponse, CallBackToast, CallBackCard)
        resp = P2CardActionTriggerResponse()
        resp.toast = CallBackToast()
        resp.toast.type = "success"
        resp.toast.content = "已记录，%s 处理中" % (cfg().get("employee_name") or "员工")
        resp.card = CallBackCard()
        resp.card.type = "raw"
        label = value.get("action", "") if isinstance(value, dict) else ""
        shown = "批准" if label == "approve" else "驳回" if label == "reject" else "处理"
        resp.card.data = {
            "schema": "2.0", "config": {"width_mode": "fill"},
            "body": {"elements": [{"tag": "markdown",
                     "content": "**已" + shown + "**（%s 已记录）" % (cfg().get("employee_name") or "员工")}]}}
        return resp
    except Exception as e:
        print("on_card_action error", e, flush=True)
        return None



# --- card guard: owner-only + persistent dedup ---
def _card_processed_path():
    import os
    base = globals().get("DIR") or os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, "card-processed.json")


def _card_key(operator, chat_id, message_id, value):
    import hashlib, json
    raw = json.dumps([message_id or "", chat_id or "", value, operator],
                     ensure_ascii=False, sort_keys=True, default=str)
    return hashlib.sha256(raw.encode()).hexdigest()


def _card_processed_load():
    import json, os
    p = _card_processed_path()
    try:
        if os.path.exists(p):
            d = json.load(open(p))
            if isinstance(d, list):
                return d
    except Exception:
        pass
    return []


def _card_processed_mark(key):
    import json
    keys = _card_processed_load()
    if key in keys:
        return
    keys.append(key)
    keys = keys[-5000:]
    with open(_card_processed_path(), "w") as f:
        json.dump(keys, f)


def on_card_action(data):
    """Wrapper: only owner's clicks reach _on_card_action_orig, once each."""
    try:
        ev = data.event
        operator = ""
        if getattr(ev, "operator", None) is not None:
            operator = getattr(ev.operator, "open_id", "") or ""
        c = cfg()
        if not c.get("owner_open_id") or operator != c["owner_open_id"]:
            print("card_action ignored (non-owner)", operator, flush=True)
            return None
        action = getattr(ev, "action", None)
        value = getattr(action, "value", {}) if action else {}
        if not isinstance(value, dict):
            value = {"value": value}
        ctx = getattr(ev, "context", None)
        chat_id = getattr(ctx, "open_chat_id", "") or "" if ctx else ""
        message_id = getattr(ctx, "open_message_id", "") or "" if ctx else ""
        key = _card_key(operator, chat_id, message_id, value)
        if key in _card_processed_load():
            print("card_action deduped (already processed)", message_id,
                  value.get("action", ""), flush=True)
            try:
                from lark_oapi.event.callback.model.p2_card_action_trigger import (
                    P2CardActionTriggerResponse, CallBackToast, CallBackCard)
                resp = P2CardActionTriggerResponse()
                resp.toast = CallBackToast()
                resp.toast.type = "success"
                resp.toast.content = "已记录，%s 处理中" % (cfg().get("employee_name") or "员工")
                resp.card = CallBackCard()
                resp.card.type = "raw"
                label = value.get("action", "")
                shown = "批准" if label == "approve" else "驳回" if label == "reject" else "处理"
                resp.card.data = {
                    "schema": "2.0", "config": {"width_mode": "fill"},
                    "body": {"elements": [{"tag": "markdown",
                             "content": "**已" + shown + "**（%s 已记录）" % (cfg().get("employee_name") or "员工")}]}}
                return resp
            except Exception:
                return None
        resp = _on_card_action_orig(data)
        if resp is not None:
            _card_processed_mark(key)
        return resp
    except Exception as e:
        print("on_card_action guard error", e, flush=True)
        return None



# --- pending watchdog ---
# The agent runtime normally polls inbox every few seconds; a pending row older than 3 minutes
# means wake-up is stuck. Alert once per row to the work group, persisted
# in pending-alerted.json (last 5000) so restarts never re-alert.
PENDING_ALERT_AFTER_S = 180
PENDING_CHECK_INTERVAL_S = 60
ALERTED_PATH = os.path.join(DIR, "pending-alerted.json")

def _alerted_load():
    try:
        if os.path.exists(ALERTED_PATH):
            d = json.load(open(ALERTED_PATH))
            if isinstance(d, list):
                return [str(x) for x in d]
    except Exception:
        pass
    return []

def _alerted_mark(ids):
    keys = _alerted_load()
    for i in ids:
        if i not in keys:
            keys.append(i)
    keys = keys[-5000:]
    tmp = ALERTED_PATH + ".tmp"
    with open(tmp, "w") as f:
        json.dump(keys, f)
    os.replace(tmp, ALERTED_PATH)

def _work_chat_id():
    c = cfg()
    if c.get("work_chat_id"):
        return c["work_chat_id"]
    try:
        chats = json.load(open(os.path.join(DIR, "chats.json")))
        if chats.get("work_chat_id"):
            return chats["work_chat_id"]
    except Exception:
        pass
    return c.get("all_hands_chat_id", "")

def _source_label(rec):
    c = cfg()
    if rec.get("chat_type") == "p2p":
        return "私聊"
    if rec.get("chat_id") and rec.get("chat_id") == c.get("all_hands_chat_id"):
        return "全员群"
    if rec.get("chat_id") and rec.get("chat_id") == _work_chat_id():
        return "工作群"
    return "群聊"

def check_pending_once(now=None, sender=None):
    """Alert once for each pending row older than the threshold.

    Returns number of rows alerted. Marks rows only after a successful
    send, so a failed send retries on the next check. sender defaults to
    send_text (resolved at call time for testability).
    """
    now = int(time.time()) if now is None else now
    alerted = set(_alerted_load())
    stale = []
    if os.path.exists(INBOX):
        for line in open(INBOX):
            try:
                rec = json.loads(line)
            except Exception:
                continue
            if rec.get("status") != "pending":
                continue
            mid = rec.get("feishu_id", "")
            ts = rec.get("ts")
            if not mid or mid in alerted or not isinstance(ts, (int, float)):
                continue
            if now - ts > PENDING_ALERT_AFTER_S:
                stale.append(rec)
    if not stale:
        return 0
    chat_id = _work_chat_id()
    if not chat_id:
        print("pending watchdog: no work_chat_id configured, skip", flush=True)
        return 0
    name = cfg().get("employee_name") or "员工"
    lines = ["⚠️ %s 待处理消息提醒" % name,
             "有 %d 条消息已等待超过 3 分钟未处理，唤醒轮询可能异常，请检查。" % len(stale)]
    for rec in stale:
        wait_min = max(1, int((now - rec["ts"]) // 60))
        preview = " ".join(str(rec.get("text", "")).split())[:40]
        lines.append("- 来源：%s｜类型：%s｜已等待约 %d 分钟%s" % (
            _source_label(rec), rec.get("type") or "message", wait_min,
            ("｜内容：" + preview) if preview else ""))
    send = sender if sender is not None else send_text
    result = send(chat_id, "\n".join(lines))
    if isinstance(result, dict) and result.get("code") not in (None, 0):
        raise RuntimeError("feishu send failed code=%s" % result.get("code"))
    _alerted_mark([r["feishu_id"] for r in stale])
    print("pending watchdog alerted", len(stale), flush=True)
    return len(stale)

def _watchdog_loop():
    while True:
        time.sleep(PENDING_CHECK_INTERVAL_S)
        try:
            check_pending_once()
        except Exception as e:
            print("pending watchdog error", e, flush=True)

def start_watchdog():
    t = threading.Thread(target=_watchdog_loop, daemon=True,
                         name="pending-watchdog")
    t.start()
    return t


def main():
    import lark_oapi as lark
    c = cfg()
    handler = (lark.EventDispatcherHandler.builder("", "")
               .register_p2_im_message_receive_v1(on_message)
               .register_p2_card_action_trigger(on_card_action)
               .build())
    cli = lark.ws.Client(c["app_id"], c["app_secret"],
                         event_handler=handler, log_level=lark.LogLevel.INFO)
    start_watchdog()
    print("feishu bridge starting (long connection, pending watchdog on)",
          flush=True)
    cli.start()

if __name__ == "__main__":
    main()

import json
import logging
from urllib import error, parse, request

from config import get_settings

logger = logging.getLogger(__name__)


def _post_json(url: str, payload: dict, timeout: float) -> tuple[int, str]:
    body = json.dumps(payload).encode("utf-8")
    req = request.Request(
        url,
        data=body,
        method="POST",
        headers={"Content-Type": "application/json", "Accept": "application/json"},
    )
    with request.urlopen(req, timeout=timeout) as res:  # nosec B310 - trusted configured URL
        return res.status, res.read().decode("utf-8", errors="replace")


def _post_form(url: str, payload: dict, timeout: float) -> tuple[int, str]:
    form_payload = {k: "" if v is None else str(v) for k, v in payload.items()}
    body = parse.urlencode(form_payload).encode("utf-8")
    req = request.Request(
        url,
        data=body,
        method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded", "Accept": "application/json"},
    )
    with request.urlopen(req, timeout=timeout) as res:  # nosec B310 - trusted configured URL
        return res.status, res.read().decode("utf-8", errors="replace")


def _send_to_wotnot(payload: dict) -> None:
    settings = get_settings()
    url = settings.wotnot_lead_api_url.strip()
    if not url:
        logger.info("Wotnot lead sync skipped: wotnot_lead_api_url is empty")
        return

    timeout = float(settings.wotnot_lead_api_timeout_seconds)

    try:
        status, body = _post_json(url, payload, timeout)
        logger.info("Wotnot lead sync succeeded (json), status=%s, body=%s", status, body[:400])
        return
    except error.HTTPError as exc:
        # Some lead APIs only accept form-encoded payloads.
        logger.warning("Wotnot json sync failed, retrying form payload. status=%s", exc.code)
    except Exception as exc:
        logger.warning("Wotnot json sync failed, retrying form payload. error=%s", exc)

    try:
        status, body = _post_form(url, payload, timeout)
        logger.info("Wotnot lead sync succeeded (form), status=%s, body=%s", status, body[:400])
    except Exception as exc:
        logger.exception("Wotnot lead sync failed permanently: %s", exc)


def sync_user_capture(user, *, program: str | None = None, university: str | None = None) -> None:
    payload = {
        "name": user.name,
        "email": user.email,
        "mobile": user.phone,
        "phone": user.phone,
        "city": user.city,
        "state": user.state,
        "program": program,
        "interest_topic": program,
        "university": university or "IFHE",
        "source": "ifhe_ai_chatbot_user_form",
        "user_id": user.id,
        # Duplicate common key variants used by some external CRMs.
        "Name": user.name,
        "Email": user.email,
        "Mobile": user.phone,
        "Program": program,
        "University": university or "IFHE",
    }
    _send_to_wotnot(payload)


def sync_lead_capture(lead, *, user=None) -> None:
    payload = {
        "name": getattr(user, "name", None),
        "email": getattr(user, "email", None),
        "mobile": getattr(user, "phone", None),
        "phone": getattr(user, "phone", None),
        "city": getattr(user, "city", None),
        "state": getattr(user, "state", None),
        "program": lead.interest_topic,
        "interest_topic": lead.interest_topic,
        "contact_method": lead.contact_method,
        "status": lead.status,
        "university": "IFHE",
        "source": "ifhe_ai_chatbot_lead",
        "lead_id": lead.id,
        "user_id": lead.user_id,
        "session_id": lead.session_id,
        # Duplicate common key variants used by some external CRMs.
        "Name": getattr(user, "name", None),
        "Email": getattr(user, "email", None),
        "Mobile": getattr(user, "phone", None),
        "Program": lead.interest_topic,
        "University": "IFHE",
    }
    _send_to_wotnot(payload)

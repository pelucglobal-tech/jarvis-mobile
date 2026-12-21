"""Deterministic multi-area REGI agent primitives; offline fixtures only."""
from __future__ import annotations

ALLOWED_SUPPORT_CATEGORIES = {"account_access", "content_question", "technical_issue", "billing"}
SENSITIVE_MARKERS = (
    "password", "contraseña", "contrasena", "clave", "token", "api_key", "api key",
    "bearer ", "dni", "pasaporte", "passport", "bank_account", "cuenta bancaria",
    "número de cuenta", "numero de cuenta", "iban", "card_number", "número de tarjeta",
    "numero de tarjeta", "card number",
)


def support_triage(ticket: dict) -> dict:
    """Prepare a Spanish support draft; never send it or process credentials."""
    if not isinstance(ticket, dict) or set(ticket) - {"category", "message", "language"}:
        raise ValueError("support_ticket_schema_invalid")
    category = ticket.get("category")
    message = ticket.get("message")
    language = ticket.get("language", "es")
    if category not in ALLOWED_SUPPORT_CATEGORIES or not isinstance(message, str) or not message.strip():
        raise ValueError("support_ticket_invalid")
    if language != "es":
        raise ValueError("support_language_not_enabled")
    folded = message.casefold()
    sensitive = any(marker in folded for marker in SENSITIVE_MARKERS)
    return {
        "agent": "A079_spanish_support_triage",
        "category": category,
        "priority": "high" if category in {"account_access", "billing"} else "normal",
        "status": "blocked_sensitive_data" if sensitive else "draft_ready_owner_review",
        "draft_es": "Gracias por contactar con PELUC GLOBAL GROUP. Hemos recibido tu consulta y la revisaremos.",
        "sensitive_data_detected": sensitive,
        "message_sent": False,
        "external_actions": 0,
        "owner_review_required": True,
    }


def privacy_preflight(record: dict) -> dict:
    """Check a synthetic workflow description without reading actual user data."""
    if not isinstance(record, dict) or set(record) != {"purpose", "data_minimized", "consent_required", "retention_defined"}:
        raise ValueError("privacy_record_schema_invalid")
    if not isinstance(record["purpose"], str) or not record["purpose"].strip():
        raise ValueError("privacy_purpose_required")
    controls = {
        "data_minimized": record["data_minimized"] is True,
        "consent_required": record["consent_required"] is True,
        "retention_defined": record["retention_defined"] is True,
    }
    missing = [key for key, passed in controls.items() if not passed]
    return {
        "agent": "A080_privacy_preflight",
        "status": "owner_review_required" if not missing else "blocked_missing_privacy_controls",
        "controls": controls,
        "missing_controls": missing,
        "personal_data_read": False,
        "external_actions": 0,
        "owner_review_required": True,
    }


def localization_quality_review(item: dict) -> dict:
    """Validate Spanish-first content readiness; does not machine-translate or publish."""
    if not isinstance(item, dict) or set(item) != {"source_language", "title", "script", "has_source_citations"}:
        raise ValueError("localization_item_schema_invalid")
    if item["source_language"] != "es" or not isinstance(item["title"], str) or not item["title"].strip():
        raise ValueError("spanish_source_required")
    script = item["script"]
    if not isinstance(script, str) or len(script.strip()) < 40:
        raise ValueError("script_too_short")
    citations = item["has_source_citations"] is True
    return {
        "agent": "A081_spanish_localization_quality",
        "language": "es",
        "status": "ready_for_editorial_review" if citations else "blocked_missing_sources",
        "title_length": len(item["title"]),
        "script_length": len(script),
        "source_citations_present": citations,
        "translation_performed": False,
        "publication_authorized": False,
        "owner_review_required": True,
    }


def channel_metrics_readiness(metrics: dict) -> dict:
    """Assess whether channel metrics are supplied; never fabricate performance."""
    required = {"views", "watch_time_minutes", "subscribers_gained", "source"}
    if not isinstance(metrics, dict) or set(metrics) != required:
        raise ValueError("channel_metrics_schema_invalid")
    for key in ("views", "watch_time_minutes", "subscribers_gained"):
        value = metrics[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
            raise ValueError("channel_metric_invalid")
    has_source = isinstance(metrics["source"], str) and metrics["source"].startswith("owner_supplied:")
    return {
        "agent": "A082_channel_metrics_readiness",
        "status": "ready_for_analysis" if has_source else "blocked_missing_owner_data",
        "metrics_received": True,
        "source_verified": False,
        "revenue_forecast": None,
        "external_actions": 0,
        "owner_review_required": True,
    }

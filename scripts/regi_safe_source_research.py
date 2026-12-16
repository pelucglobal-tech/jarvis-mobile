#!/usr/bin/env python3
"""Collect short public excerpts from a fixed allowlist; no AI, login, or secrets."""
from __future__ import annotations

import json
import re
import sys
import time
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from urllib.parse import urlparse
from pathlib import Path

MAX_BYTES = 700_000
TIMEOUT = 15
OUT = Path("output")

SOURCES = [
    ("TELUS Digital AI Community — Spain", "https://jobs.telusdigital.com/search/cfm5/ai-community-artificial-intelligence/jobs/in/country/spain?ns_category=artificial-intelligence"),
    ("Prolific — participant eligibility", "https://participant-help.prolific.com/en/articles/445007-who-can-participate-in-studies-on-prolific"),
    ("OneForma — projects", "https://www.oneforma.com/projects/"),
    ("OneForma — Spanish projects", "https://www.oneforma.com/projects/language/spanish/?category=ai-training"),
    ("Clickworker — worker information", "https://www.clickworker.com/clickworker/"),
    ("Outlier — flexible working guidelines", "https://outlier.ai/legal/flexible-working-guidelines"),
    ("CrowdGen — project allocation criteria", "https://help.crowdgen.com/s/topic/0TOTR0000005UAL4A2/general-project-faq"),
    ("CrowdGen — contributor information", "https://help.crowdgen.com/s/article/What-you-can-expect-from-CrowdGen"),
    ("RWS TrainAI — remote roles", "https://jobs.lever.co/rws/?workplaceType=remote"),
]

# These are review prompts, not claims that a platform currently has open work.
SOURCE_REVIEW = {
    "TELUS Digital AI Community — Spain": {
        "market_scope": "Spain-focused",
        "opportunity_type": "AI data and language tasks",
        "review_fields": ["Spain residency", "Spanish language level", "task availability", "rate and payment threshold", "equipment and tax requirements", "fees or required costs"],
    },
    "Prolific — participant eligibility": {
        "market_scope": "Country eligibility varies",
        "opportunity_type": "Research studies",
        "review_fields": ["supported country", "identity and age rules", "study availability", "hourly reward", "payment method", "cash-out threshold and fees"],
    },
    "OneForma — projects": {
        "market_scope": "International; project-specific",
        "opportunity_type": "AI data, language and evaluation projects",
        "review_fields": ["country restrictions", "language and skill tests", "project duration", "payment method and schedule", "equipment or onboarding costs"],
    },
    "OneForma — Spanish projects": {
        "market_scope": "Spanish-language; country varies",
        "opportunity_type": "Spanish AI training projects",
        "review_fields": ["eligible residence", "dialect requirement", "assessment", "task volume", "payment terms and fees"],
    },
    "Clickworker — worker information": {
        "market_scope": "International; registration availability varies",
        "opportunity_type": "Microtasks and UHRS-related work",
        "review_fields": ["country registration", "available task types", "qualification tests", "payment method and minimum", "fees and tax obligations"],
    },
    "Outlier — flexible working guidelines": {
        "market_scope": "Country and project dependent",
        "opportunity_type": "AI evaluation and specialist tasks",
        "review_fields": ["country eligibility", "language and expertise", "screening", "rate and paid-time rules", "payment schedule and tax status", "fees or required costs"],
    },
    "CrowdGen — project allocation criteria": {
        "market_scope": "Country and project dependent",
        "opportunity_type": "Crowdsourced AI projects",
        "review_fields": ["residence", "language", "qualification", "project capacity", "compensation and payment method", "fees or required costs"],
    },
    "CrowdGen — contributor information": {
        "market_scope": "International; project dependent",
        "opportunity_type": "AI data contribution",
        "review_fields": ["country availability", "identity checks", "task supply", "payment schedule", "fees and support rules"],
    },
    "RWS TrainAI — remote roles": {
        "market_scope": "Remote; role-specific geography",
        "opportunity_type": "Language and AI data roles",
        "review_fields": ["country or residency restrictions", "contract type", "language level", "rate or salary", "hours and payment terms", "fees or required costs"],
    },
}

TERMS = re.compile(
    r"Spain|Spanish|country|countries|location|eligible|eligibility|remote|"
    r"project|payment|payout|fee|cost|age|residency|language|assessment",
    re.I,
)


class SameHostHTTPSRedirectHandler(HTTPRedirectHandler):
    """Allow redirects only to HTTPS on the same host as the current request."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        previous = urlparse(req.full_url)
        target = urlparse(newurl)
        try:
            target_port = target.port
        except ValueError:
            return None
        if (
            target.scheme != "https"
            or target.hostname != previous.hostname
            or target.username is not None
            or target.password is not None
            or target_port not in (None, 443)
        ):
            return None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class VisibleText(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.hidden = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style", "noscript", "svg", "nav", "footer"}:
            self.hidden += 1

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "noscript", "svg", "nav", "footer"} and self.hidden:
            self.hidden -= 1

    def handle_data(self, data: str) -> None:
        if not self.hidden:
            value = " ".join(data.split())
            if value:
                self.parts.append(value)


def extract_excerpt(raw: bytes) -> str:
    parser = VisibleText()
    parser.feed(raw.decode("utf-8", "replace"))
    text = re.sub(r"\s+", " ", " ".join(parser.parts))
    hits: list[tuple[int, str]] = []
    for match in TERMS.finditer(text):
        start = max(0, match.start() - 100)
        end = min(len(text), match.end() + 140)
        snippet = text[start:end].strip()
        if snippet and all(abs(start - old_start) > 160 for old_start, _ in hits):
            priority = 0 if re.search(r"Spain|Spanish", snippet, re.I) else 1
            hits.append((start, f"{priority}|{snippet}"))
    hits.sort(key=lambda item: (int(item[1].split("|", 1)[0]), item[0]))
    selected = [value.split("|", 1)[1] for _, value in hits[:3]]
    return " … ".join(selected)[:650] if selected else text[:450]


def fetch(title: str, url: str) -> dict[str, object]:
    record: dict[str, object] = {
        "title": title,
        "url": url,
        "checked_at_utc": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()),
        **SOURCE_REVIEW.get(title, {
            "market_scope": "Not classified",
            "opportunity_type": "Not classified",
            "review_fields": ["country eligibility", "requirements", "compensation", "payment terms", "fees"],
        }),
    }
    try:
        request = Request(url, headers={"User-Agent": "REGI-PublicSourceMonitor/1.0"})
        opener = build_opener(SameHostHTTPSRedirectHandler())
        with opener.open(request, timeout=TIMEOUT) as response:
            if response.status != 200:
                raise RuntimeError(f"HTTP {response.status}")
            content_type = response.headers.get("Content-Type", "")
            if "text/html" not in content_type and "application/xhtml" not in content_type:
                raise RuntimeError(f"Unexpected content type: {content_type[:80]}")
            raw = response.read(MAX_BYTES + 1)
            record["truncated"] = len(raw) > MAX_BYTES
            if record["truncated"]:
                raw = raw[:MAX_BYTES]
            record["http_status"] = response.status
            record["excerpt"] = extract_excerpt(raw)
            record["fetch_ok"] = True
    except (HTTPError, URLError, TimeoutError, OSError, RuntimeError) as exc:
        record["fetch_ok"] = False
        record["error"] = str(exc)[:180]
        record["excerpt"] = ""
    return record


def main() -> int:
    OUT.mkdir(exist_ok=True)
    records = [fetch(title, url) for title, url in SOURCES]
    with (OUT / "safe-source-research.json").open("w", encoding="utf-8") as handle:
        json.dump(records, handle, ensure_ascii=False, indent=2)
    lines = [
        "# REGI — Recopilación de fuentes públicas",
        "",
        f"- Fecha UTC: {time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())}",
        "- Método: lectura pública de lista permitida; sin IA, credenciales ni inicio de sesión.",
        "- Alcance: extractos orientativos; no equivalen a confirmar vacantes, elegibilidad ni pagos.",
        "",
    ]
    for item in records:
        status = "OK" if item["fetch_ok"] else "NO DISPONIBLE"
        lines += [
            f"## {item['title']} — {status}",
            f"- Fuente: {item['url']}",
            f"- Consultado: {item['checked_at_utc']}",
            f"- Alcance geográfico declarado para revisión: {item['market_scope']}",
            f"- Tipo de oportunidad: {item['opportunity_type']}",
            f"- Comprobar antes de considerar: {', '.join(item['review_fields'])}",
            f"- Extracto: {item['excerpt'] or item.get('error', 'Sin contenido')}",
            "",
        ]
    lines += [
        "## Límites",
        "- No se ha aplicado IA ni se ha inferido que una oportunidad esté abierta.",
        "- Confirmar idioma, residencia, requisitos, remuneración y comisiones en la página original.",
        "- No se han creado cuentas, enviado solicitudes ni contactado con empresas.",
        "- Si una fuente falla, se registra el error y no se sustituye por una fuente no autorizada.",
        "",
    ]
    (OUT / "safe-source-research.md").write_text("\n".join(lines), encoding="utf-8")
    ok = sum(bool(item["fetch_ok"]) for item in records)
    print(f"Sources fetched: {ok}/{len(records)}")
    print("Reports: output/safe-source-research.md and output/safe-source-research.json")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

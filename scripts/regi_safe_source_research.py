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
    ("YouTube — Partner Program eligibility", "https://support.google.com/youtubecreatorstudio/answer/72851?hl=en"),
    ("YouTube — Channel monetization policies", "https://support.google.com/youtubecreatorstudio/answer/1311392?hl=en"),
    ("YouTube — Monetization features and Shorts Feed Ads", "https://support.google.com/youtubecreatorstudio/answer/94522?hl=en"),
    ("Google Search — Helpful, reliable, people-first content", "https://developers.google.com/search/docs/fundamentals/creating-helpful-content"),
    ("Instagram Creators — Official creator resources", "https://creators.instagram.com/"),
    ("European Commission — AI safety and responsible everyday use", "https://commission.europa.eu/digital-life/making-artificial-intelligence-work-people_es"),
    ("AEPD — Principles for processing personal data", "https://www.aepd.es/preguntas-frecuentes/2-tus-obligaciones-como-responsable-del-tratamiento/4-los-principios-del-tratamiento/FAQ-0207-que-principios-debo-cumplir"),
    ("NIST — Generative AI risk management profile", "https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence"),
    ("Gumroad — Official pricing and fees", "https://gumroad.com/pricing"),
    ("Payhip — Official pricing and transaction fees", "https://payhip.com/pricing"),
    ("Payhip — Official FAQ, payment methods and EU digital VAT", "https://payhip.com/faq"),
    ("Ko-fi — Official shop and digital product fees", "https://ko-fi.com/shop"),
    ("Ko-fi — Official fee breakdown", "https://help.ko-fi.com/hc/en-us/articles/360002506494-Does-Ko-fi-take-a-fee"),
]

TERMS = re.compile(
    r"creator|channel|monetization|eligibility|shorts|educational|education|"
    r"content|original|reused|repetitive|audience|retention|policy|fee|"
    r"pricing|digital product|helpful|quality|Spain|Spanish|VAT|tax|PayPal|Stripe|transaction fee",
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
        "- Alcance: educación digital, canales automatizados, monetización y requisitos de contenido; los extractos no garantizan alcance ni ingresos.",
        "",
    ]
    for item in records:
        status = "OK" if item["fetch_ok"] else "NO DISPONIBLE"
        lines += [
            f"## {item['title']} — {status}",
            f"- Fuente: {item['url']}",
            f"- Consultado: {item['checked_at_utc']}",
            f"- Extracto: {item['excerpt'] or item.get('error', 'Sin contenido')}",
            "",
        ]
    lines += [
        "## Límites",
        "- No se ha aplicado IA ni se ha inferido que exista elegibilidad, monetización o ingresos.",
        "- Confirmar requisitos, políticas, derechos de uso y comisiones en la página original.",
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

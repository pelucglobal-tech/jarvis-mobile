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

TERMS = re.compile(
    r"\\b(?:Spain|Spanish|country|countries|location|eligible|eligibility|remote|"
    r"project|payment|payout|fee|cost|age|residency|language|assessment)\\b",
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


def classify_evidence(fetch_ok: bool, excerpt: str) -> str:
    """Distinguish a successful page load from text relevant to opportunity review."""
    if not fetch_ok:
        return "fetch_failed"
    return "relevant_public_text_found" if TERMS.search(excerpt) else "page_loaded_no_matching_terms"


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
            record["evidence_status"] = classify_evidence(True, record["excerpt"])
    except (HTTPError, URLError, TimeoutError, OSError, RuntimeError) as exc:
        record["fetch_ok"] = False
        record["error"] = str(exc)[:180]
        record["excerpt"] = ""
        record["evidence_status"] = classify_evidence(False, "")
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
        status = {
            "relevant_public_text_found": "PÁGINA DISPONIBLE · TEXTO PERTINENTE",
            "page_loaded_no_matching_terms": "PÁGINA DISPONIBLE · SIN TÉRMINOS PERTINENTES",
            "fetch_failed": "NO DISPONIBLE",
        }.get(str(item.get("evidence_status", "fetch_failed")), "ESTADO DESCONOCIDO")
        lines += [
            f"## {item['title']} — {status}",
            f"- Fuente: {item['url']}",
            f"- Consultado: {item['checked_at_utc']}",
            f"- Extracto: {item['excerpt'] or item.get('error', 'Sin contenido')}",
            "",
        ]
    lines += [
        "## Límites",
        "- Una página HTTP 200 no equivale a evidencia pertinente: se informa por separado si el extracto contiene términos de revisión.",
        "- No se ha aplicado IA ni se ha inferido que una oportunidad esté abierta.",
        "- Confirmar idioma, residencia, requisitos, remuneración y comisiones en la página original.",
        "- No se han creado cuentas, enviado solicitudes ni contactado con empresas.",
        "- Si una fuente falla, se registra el error y no se sustituye por una fuente no autorizada.",
        "",
    ]
    (OUT / "safe-source-research.md").write_text("\n".join(lines), encoding="utf-8")
    ok = sum(bool(item["fetch_ok"]) for item in records)
    relevant = sum(item.get("evidence_status") == "relevant_public_text_found" for item in records)
    no_match = sum(item.get("evidence_status") == "page_loaded_no_matching_terms" for item in records)
    print(f"Pages loaded: {ok}/{len(records)}")
    print(f"Relevant public text found: {relevant}/{len(records)}")
    print(f"Pages loaded without matching terms: {no_match}/{len(records)}")
    print("Reports: output/safe-source-research.md and output/safe-source-research.json")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

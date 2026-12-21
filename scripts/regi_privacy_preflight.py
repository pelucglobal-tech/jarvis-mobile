"""Offline privacy and credential exposure preflight; never echoes matched data."""
import re
EMAIL=re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",re.I)
PHONE=re.compile(r"(?<!\w)(?:\+?\d[\d .()/-]{7,}\d)(?!\w)")
CREDENTIALS=[
 ("github_token",re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
 ("google_api_key",re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b")),
 ("private_key",re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
 ("cloudflare_token",re.compile(r"\b[A-Za-z0-9_-]{35,}\b"))
]
def inspect_text(text):
 if not isinstance(text,str) or len(text)>200000: raise ValueError("text_invalid_or_too_large")
 findings=[]
 if EMAIL.search(text): findings.append("possible_email")
 if PHONE.search(text): findings.append("possible_phone")
 for name,pattern in CREDENTIALS[:3]:
  if pattern.search(text): findings.append("possible_"+name)
 return {"status":"blocked_sensitive_data_possible" if findings else "no_pattern_detected",
         "finding_types":findings,"matched_values_disclosed":False,
         "note":"Heuristic only; absence of matches is not proof that data is safe."}

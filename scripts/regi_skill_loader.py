"""Allowlisted loader for REGI's portable Markdown Agent Skills.

This module reads repository-owned instructions only. It does not execute them,
call an LLM, access the network, or grant tool permissions.
"""
from __future__ import annotations

from pathlib import Path
import re
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SKILL_PATHS = {
    "coordinator": "regi-skills/coordinator/SKILL.md",
    "researcher": "regi-skills/researcher/SKILL.md",
    "content": "regi-skills/content/SKILL.md",
    "quality": "regi-skills/quality/SKILL.md",
    "operations": "regi-skills/operations/SKILL.md",
}
REQUIRED_HEADINGS = (
    "# Objetivo", "# Cuándo activarla", "# Entradas", "# Procedimiento",
    "# Herramientas permitidas", "# Prohibiciones", "# Criterios de calidad",
    "# Formato de salida",
)

def load_skill(name: str, root: Path = ROOT) -> dict[str, Any]:
    """Load one known skill; reject unknown names and incomplete contracts."""
    if not isinstance(name, str) or name not in SKILL_PATHS:
        raise ValueError("skill_name_not_allowlisted")
    path = root / SKILL_PATHS[name]
    if not path.is_file():
        raise ValueError("skill_file_missing:" + name)
    content = path.read_text(encoding="utf-8")
    if not content.startswith("---\n"):
        raise ValueError("skill_frontmatter_missing:" + name)
    parts = content.split("---\n", 2)
    if len(parts) != 3:
        raise ValueError("skill_frontmatter_invalid:" + name)
    metadata = parts[1]
    expected_name = "regi-" + name
    match_name = re.search(r"(?m)^name: ([a-z0-9-]+)$", metadata)
    match_version = re.search(r"(?m)^version: ([0-9]+)$", metadata)
    match_description = re.search(r"(?m)^description: (.+)$", metadata)
    if not match_name or match_name.group(1) != expected_name:
        raise ValueError("skill_metadata_name_invalid:" + name)
    if not match_version or match_version.group(1) != "1":
        raise ValueError("skill_metadata_version_invalid:" + name)
    if not match_description or not match_description.group(1).strip():
        raise ValueError("skill_metadata_description_invalid:" + name)
    body = parts[2].strip()
    missing = [heading for heading in REQUIRED_HEADINGS if heading not in body]
    if missing:
        raise ValueError("skill_contract_incomplete:" + name + ":" + ",".join(missing))
    return {
        "name": match_name.group(1),
        "version": int(match_version.group(1)),
        "description": match_description.group(1).strip(),
        "instructions": body,
        "source": SKILL_PATHS[name],
        "execution_authorized": False,
        "external_actions": 0,
        "spending_eur": 0,
    }

def load_all_skills(root: Path = ROOT) -> dict[str, dict[str, Any]]:
    """Load the fixed portable skills in a stable order; skills do not add agent roles."""
    return {name: load_skill(name, root=root) for name in SKILL_PATHS}

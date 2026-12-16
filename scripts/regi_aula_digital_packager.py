#!/usr/bin/env python3
"""Build a reproducible ZIP draft of an Aula Digital product; never publish it."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path


REQUIRED_FILES = (
    "GUIA_25_PLANTILLAS.md",
    "MUESTRA_GRATUITA_5_PLANTILLAS.md",
    "FICHA_PRODUCTO_Y_VALIDACION.md",
    "README.md",
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_slug(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    if not slug:
        raise ValueError("product_slug_invalid")
    return slug[:64]


def build_package(source_dir: Path, output_zip: Path, product_name: str, owner_approved: bool = False) -> dict:
    if not source_dir.is_dir():
        raise ValueError("product_source_directory_missing")
    files = []
    for relative in REQUIRED_FILES:
        candidate = source_dir / relative
        if not candidate.is_file():
            raise ValueError(f"required_product_file_missing:{relative}")
        if candidate.is_symlink() or source_dir.resolve() not in candidate.resolve().parents:
            raise ValueError(f"unsafe_product_file:{relative}")
        files.append(candidate)

    if output_zip.resolve() in [path.resolve() for path in files]:
        raise ValueError("output_must_not_overwrite_source")

    output_zip.parent.mkdir(parents=True, exist_ok=True)
    manifest = {
        "schema_version": 1,
        "product_name": product_name.strip(),
        "package_status": "owner_approved_for_distribution" if owner_approved else "draft_for_owner_review",
        "owner_approved": owner_approved,
        "publication_authorized": False,
        "payment_collection_enabled": False,
        "external_actions": 0,
        "spending_eur": 0,
        "files": [
            {"path": path.name, "size_bytes": path.stat().st_size, "sha256": sha256(path)}
            for path in files
        ],
        "limitations": [
            "Packaging does not publish, sell, upload, or distribute the product.",
            "Owner approval flag is metadata only and never grants platform permissions.",
            "Review platform terms, fees, tax, consumer obligations, privacy, accessibility, and rights before launch.",
        ],
    }
    manifest_path = source_dir / "PACKAGE_MANIFEST.json"
    manifest_bytes = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    with zipfile.ZipFile(output_zip, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, arcname=path.name)
        archive.writestr("PACKAGE_MANIFEST.json", manifest_bytes)
    manifest["archive"] = output_zip.name
    manifest["archive_sha256"] = sha256(output_zip)
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--owner-approved", action="store_true", help="Record a human review status; does not authorize publication.")
    args = parser.parse_args()
    try:
        report = build_package(args.source, args.output, args.name, args.owner_approved)
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        print(f"REGI_PRODUCT_PACKAGE_ERROR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

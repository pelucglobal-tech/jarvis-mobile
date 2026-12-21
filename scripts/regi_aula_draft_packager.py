#!/usr/bin/env python3
"""Build deterministic, owner-review-only ZIP drafts for Aula Digital products."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
PRODUCTS = (
    "kit-practico-ia-v1",
    "kit-calendario-editorial-30-dias",
    "kit-procesos-pequenos-negocios",
)

def build_packages(root: Path = ROOT, output_dir: Path | None = None) -> dict:
    source_root = root / "products/aula-digital"
    destination = output_dir or root / "dist/aula-digital"
    destination.mkdir(parents=True, exist_ok=True)
    results = []
    for product in PRODUCTS:
        folder = source_root / product
        if not folder.is_dir():
            raise ValueError("product_folder_missing")
        files = sorted(path for path in folder.rglob("*") if path.is_file())
        if not files:
            raise ValueError("product_folder_empty")
        entries = []
        for path in files:
            if path.is_symlink() or any(parent.is_symlink() for parent in path.parents if parent != root.parent):
                raise ValueError("symlink_not_allowed")
            relative = path.relative_to(folder).as_posix()
            data = path.read_bytes()
            entries.append((relative, data))
        archive_path = destination / (product + "-BORRADOR.zip")
        if archive_path.exists():
            raise FileExistsError("output_already_exists")
        with ZipFile(archive_path, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
            for relative, data in entries:
                info = ZipInfo(relative, date_time=(2020, 1, 1, 0, 0, 0))
                info.compress_type = ZIP_DEFLATED
                info.external_attr = 0o100644 << 16
                archive.writestr(info, data)
        digest = hashlib.sha256(archive_path.read_bytes()).hexdigest()
        results.append({"product": product, "archive": archive_path.name,
                        "files": len(entries), "size_bytes": archive_path.stat().st_size,
                        "sha256": digest})
    summary = {
        "status": "draft_packages_ready_for_owner_review",
        "products": results,
        "publishing_authorized": False,
        "sales_enabled": False,
        "spending_authorized": False,
        "external_actions_performed": False,
        "owner_review_required": True,
    }
    (destination / "RESUMEN_PAQUETES.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (destination / "SHA256SUMS.txt").write_text(
        "".join(f"{row['sha256']}  {row['archive']}\n" for row in results), encoding="utf-8")
    return summary

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=ROOT / "dist/aula-digital")
    args = parser.parse_args()
    report = build_packages(output_dir=args.output_dir)
    print(f"REGI draft packager: {len(report['products'])} packages; publication disabled; owner review required")

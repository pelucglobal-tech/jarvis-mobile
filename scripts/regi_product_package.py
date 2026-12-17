#!/usr/bin/env python3
"""Create and verify a deterministic ZIP package for one REGI digital product."""
import argparse
import hashlib
import json
import os
import stat
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

EXCLUDED_DIRS = {".git", "__pycache__", ".pytest_cache"}
EXCLUDED_SUFFIXES = {".pyc", ".tmp", ".zip"}
FIXED_ZIP_TIME = (1980, 1, 1, 0, 0, 0)


def collect_files(source_dir):
    root = Path(source_dir).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("La ruta del producto no es una carpeta")
    files = []
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if any(part in EXCLUDED_DIRS for part in relative.parts):
            continue
        if path.is_symlink():
            raise ValueError("No se permiten enlaces simbólicos en el paquete")
        if path.is_dir():
            continue
        if not path.is_file():
            raise ValueError("El producto contiene una entrada que no es un archivo normal")
        if path.suffix.lower() in EXCLUDED_SUFFIXES:
            continue
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("Ruta insegura dentro del producto")
        files.append((path, relative.as_posix()))
    if not files:
        raise ValueError("La carpeta del producto no contiene archivos empaquetables")
    return root, files


def package_product(source_dir, output_zip):
    root, files = collect_files(source_dir)
    destination = Path(output_zip).absolute()
    if root == destination.parent or root in destination.parents:
        raise ValueError("El ZIP debe guardarse fuera de la carpeta del producto")
    if destination.exists():
        raise ValueError("El ZIP de salida ya existe; no se sobrescribirá")
    destination.parent.mkdir(parents=True, exist_ok=True)

    fd, temporary_name = tempfile.mkstemp(prefix=".regi-package-", suffix=".zip.tmp",
                                          dir=destination.parent)
    os.close(fd)
    temporary = Path(temporary_name)
    expected = {}
    try:
        with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED,
                             compresslevel=9) as archive:
            for path, relative in files:
                data = path.read_bytes()
                expected[relative] = hashlib.sha256(data).hexdigest()
                info = zipfile.ZipInfo(relative, date_time=FIXED_ZIP_TIME)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = (stat.S_IFREG | 0o644) << 16
                archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED,
                                 compresslevel=9)

        with zipfile.ZipFile(temporary, "r") as archive:
            bad_member = archive.testzip()
            if bad_member is not None:
                raise ValueError("La verificación CRC del ZIP ha fallado")
            actual_names = archive.namelist()
            if len(actual_names) != len(set(actual_names)) or set(actual_names) != set(expected):
                raise ValueError("El contenido del ZIP no coincide con el inventario")
            for name, digest in expected.items():
                if hashlib.sha256(archive.read(name)).hexdigest() != digest:
                    raise ValueError("La verificación SHA-256 ha fallado para " + name)

        package_hash = hashlib.sha256(temporary.read_bytes()).hexdigest()
        # Hard-link publication is atomic and refuses to replace an existing destination.
        os.link(temporary, destination)
        return {
            "package": destination.name,
            "file_count": len(expected),
            "total_source_bytes": sum(path.stat().st_size for path, _ in files),
            "zip_bytes": destination.stat().st_size,
            "sha256": package_hash,
            "verified": True,
            "publication_authorized": False,
            "external_actions_performed": False,
            "spending_authorized": False,
        }
    finally:
        temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("producto", help="Carpeta del producto")
    parser.add_argument("salida", help="Ruta nueva del ZIP, fuera de la carpeta del producto")
    args = parser.parse_args()
    result = package_product(args.producto, args.salida)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

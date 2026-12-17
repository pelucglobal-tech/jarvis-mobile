#!/usr/bin/env python3
"""Find potentially repetitive long Markdown paragraphs across product folders.

This is a review aid, not a plagiarism detector or an automatic content blocker.
"""
import argparse
import re
from itertools import combinations
from pathlib import Path

WORD_RE = re.compile(r"[a-z0-9áéíóúüñ]+", re.IGNORECASE)
MIN_WORDS = 30
MIN_JACCARD = 0.82


def normalize_paragraph(text):
    text = re.sub(r"^\s{0,3}#{1,6}\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"\[[^]]+\]\([^)]*\)", " ", text)
    words = [word.lower() for word in WORD_RE.findall(text)]
    return words


def shingles(words, size=3):
    return {tuple(words[i:i + size]) for i in range(len(words) - size + 1)}


def collect_paragraphs(product_roots):
    paragraphs = []
    for root_value in product_roots:
        root = Path(root_value).resolve(strict=True)
        if not root.is_dir():
            raise ValueError("Cada producto debe ser una carpeta")
        for path in sorted(root.rglob("*.md")):
            if path.is_symlink() or any(part in {".git", "__pycache__"} for part in path.parts):
                continue
            try:
                content = path.read_text(encoding="utf-8")
            except UnicodeDecodeError as exc:
                raise ValueError("Markdown no UTF-8: " + str(path)) from exc
            for index, paragraph in enumerate(re.split(r"\n\s*\n", content)):
                words = normalize_paragraph(paragraph)
                if len(words) >= MIN_WORDS:
                    paragraphs.append({
                        "product": root.name,
                        "file": path.relative_to(root).as_posix(),
                        "paragraph": index + 1,
                        "words": words,
                        "shingles": shingles(words),
                    })
    return paragraphs


def find_repetitions(product_roots):
    paragraphs = collect_paragraphs(product_roots)
    matches = []
    for left, right in combinations(paragraphs, 2):
        if left["product"] == right["product"]:
            continue
        union = left["shingles"] | right["shingles"]
        if not union:
            continue
        similarity = len(left["shingles"] & right["shingles"]) / len(union)
        if similarity >= MIN_JACCARD:
            matches.append({
                "left": {key: left[key] for key in ("product", "file", "paragraph")},
                "right": {key: right[key] for key in ("product", "file", "paragraph")},
                "similarity": round(similarity, 4),
                "review_required": True,
            })
    matches.sort(key=lambda item: (-item["similarity"], item["left"]["product"],
                                   item["right"]["product"], item["left"]["file"]))
    return matches


def render_report(matches, product_count):
    lines = [
        "# Informe de posible repetición de contenido", "",
        "Estado: REVISIÓN EDITORIAL HUMANA · NO ES UN DETECTOR DE PLAGIO.", "",
        f"- Productos analizados: {product_count}",
        f"- Coincidencias candidatas: {len(matches)}",
        "- Umbral técnico: Jaccard de trigramas >= 0.82; párrafos de al menos 30 palabras.",
        "- No se ha eliminado ni modificado ningún contenido.",
        "- Las coincidencias pueden ser plantillas, frases comunes o contenido legítimamente reutilizado; deben revisarse en contexto.",
        "", "## Coincidencias candidatas", ""
    ]
    if not matches:
        lines.append("No se han encontrado coincidencias que superen el umbral. Esto no demuestra originalidad ni ausencia de infracciones.")
    for item in matches:
        left, right = item["left"], item["right"]
        lines.extend([
            f"- **{left['product']}/{left['file']}** (párrafo {left['paragraph']}) ↔ "
            f"**{right['product']}/{right['file']}** (párrafo {right['paragraph']}): "
            f"{item['similarity']:.1%} de similitud. Revisión humana pendiente."
        ])
    lines.extend(["", "No se autoriza publicación, gasto, distribución ni contacto externo.", ""])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("productos", nargs="+", help="Carpetas de productos a comparar")
    parser.add_argument("--salida", required=True, help="Informe Markdown nuevo")
    args = parser.parse_args()
    output = Path(args.salida)
    if output.exists():
        raise ValueError("El informe ya existe; no se sobrescribirá")
    matches = find_repetitions(args.productos)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_report(matches, len(args.productos)), encoding="utf-8")
    print(f"Productos: {len(args.productos)}; coincidencias candidatas: {len(matches)}")


if __name__ == "__main__":
    main()

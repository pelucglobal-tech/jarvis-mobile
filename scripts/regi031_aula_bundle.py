#!/usr/bin/env python3
"""Produce reproducible, offline editorial draft bundles from public REGI assets.

This is an allowlisted internal artifact producer, not a content generator with
arbitrary input. It never publishes, renders speech, spends, or clears rights.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import os

from regi022_lesson_review import (
    DIRECTORY, LESSONS, Cue, _read_allowed, format_srt, match_narration,
    normalize, parse_lesson, parse_srt, readability, reflow_cue,
)

ROOT = Path(__file__).resolve().parents[1]
# Target exactly two observed editorial issues. Preserve original sources.
CORRECTIONS = {
    "AULA-026": (
        280000,
        "Los proveedores también deben ofrecer permisos claros, historial de actividad, confirmaciones para acciones importantes y una forma inmediata de detener el agente.",
        "Antes de delegar, comprueba los permisos, el historial, las confirmaciones y cómo detener el agente. Si no existen, limita la tarea.",
    ),
    "AULA-027": (
        10000,
        "Un nombre, un teléfono, una dirección o un documento identificable pueden revelar quién es una persona. No hace falta publicar esos datos para pedir ayuda.",
        "Un nombre, teléfono o documento identificable revela información personal. No lo compartas con una IA si no es necesario ni está autorizado.",
    ),
}
INPUTS = {
    "AULA-025": (Path("governance/REGI_022_AULA025_PROPUESTA.md"), Path("governance/REGI_022_AULA025_PROPUESTA.srt")),
    "AULA-026": (DIRECTORY / (LESSONS["AULA-026"] + ".md"), Path("governance/REGI_022_AULA026_PROPUESTA.srt")),
    "AULA-027": (DIRECTORY / (LESSONS["AULA-027"] + ".md"), DIRECTORY / (LESSONS["AULA-027"] + ".srt")),
}
REVIEWED_INPUT_SHA256 = {
    "AULA-025": ("1dfb2287c622bd476bbf9dd5cfdf41f487ffbc22e10cdcd06cb572d3853552fa","3110f954a2d4bd22199877333a231f2092e59138fa0c167c527f87481f937300"),
    "AULA-026": ("10455db16e45efedb3497e04ef3f5fe9a2f684bd3c046332f034de3fc31c063b","91fa0bec8b449c06093fe9c91239fba496bd258fd80a5a59a869ff354d192ba2"),
    "AULA-027": ("f3078be109f307278f8700f8ca1f5f12e2c8f7efa2db125336c425cf8596907e","a5d43db06275fbab794f6117b4f238ff6c655575641da6b26c7df8a4fb570a17"),
}
def sha(data):
    return hashlib.sha256(data).hexdigest()


def validate(lesson, md, srt):
    meta, blocks, refs, rights_pending = parse_lesson(md)
    captions = parse_srt(srt)
    if (meta["id"] != lesson or meta["language"] != "es-ES"
            or int(meta["narration_word_count"]) != sum(len(b.text.split()) for b in blocks)
            or not match_narration(blocks, captions) or any(readability(c) for c in captions)
            or not rights_pending or refs < 1):
        raise ValueError("draft_not_valid")
    return blocks, captions, refs


def revise(lesson, md, srt):
    blocks, captions, _ = validate(lesson, md, srt)
    if lesson not in CORRECTIONS:
        return md, srt
    start, old, new = CORRECTIONS[lesson]
    target = [b for b in blocks if b.start == start and b.text == old]
    if len(target) != 1 or md.count(old) != 1:
        raise ValueError("source_changed_review_before_revising")
    block = target[0]
    replacement = reflow_cue(Cue(block.start, block.end, (new,)))
    if not replacement:
        raise ValueError("revised_caption_not_readable")
    new_md = md.replace(old,new,1)
    words = sum(len(b.text.split()) for b in blocks)-len(old.split())+len(new.split())
    new_md = re.sub(r"(?m)^narration_word_count: \d+$",f"narration_word_count: {words}",new_md,count=1)
    new_md = re.sub(r"(?m)^narration_target_words_per_minute: \d+$",f"narration_target_words_per_minute: {round(words*60/310)}",new_md,count=1)
    new_md = re.sub(r"(?m)^status: BORRADOR[^\n]*$","status: BORRADOR_REVISION_EDITORIAL",new_md,count=1)
    new_captions = [c for c in captions if c.end <= block.start]+replacement+[c for c in captions if c.start >= block.end]
    new_srt = format_srt(new_captions)
    revised_blocks, _, _ = validate(lesson,new_md,new_srt)
    if [b.text for b in revised_blocks if b.start!=start] != [b.text for b in blocks if b.start!=start]:
        raise ValueError("unapproved_narration_change")
    return new_md,new_srt


def build_bundle(root=ROOT):
    entries = {}
    manifest = {"schema":1,"kind":"internal_review_draft_bundle","lessons":[],
                "publishing_authorized":False,"sales_enabled":False,"rights_verified":False,
                "human_editorial_approved":False,"human_audio_sync_verified":False,
                "rendered_media":False,"owner_review_required":True,
                "external_actions":0,"ai_calls":0,"spending_eur":0}
    for lesson,(mp,sp) in INPUTS.items():
        md,md_hash=_read_allowed(root,mp)
        srt,srt_hash=_read_allowed(root,sp)
        if (md_hash,srt_hash)!=REVIEWED_INPUT_SHA256[lesson]:
            raise ValueError("input_hash_changed_review_required")
        # 026 proposal has original narration and improved readability;
        # 027 was already structurally readable; 025 is previous draft.
        revised_md,revised_srt=revise(lesson,md,srt)
        blocks,captions,refs=validate(lesson,revised_md,revised_srt)
        prefix=lesson+"/"
        entries[prefix+"guion_BORRADOR.md"]=revised_md.encode("utf-8")
        entries[prefix+"subtitulos_PROVISIONALES.srt"]=revised_srt.encode("utf-8")
        manifest["lessons"].append({"id":lesson,"input_script_sha256":md_hash,
          "input_captions_sha256":srt_hash,"output_script_sha256":sha(entries[prefix+"guion_BORRADOR.md"]),
          "output_captions_sha256":sha(entries[prefix+"subtitulos_PROVISIONALES.srt"]),
          "corrected_editorial_observation":lesson in CORRECTIONS,
          "blocks":len(blocks),"cues":len(captions),"declared_references":refs,
          "readability_issue_cues":0,"human_review_required":True})
    entries["MANIFEST.json"]=(json.dumps(manifest,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode()
    entries["LEEME.txt"]=("BORRADOR interno, no publicar ni vender.\n"
      "Guiones y subtítulos de tres lecciones. Dos observaciones de redacción corregidas.\n"
      "Tiempos de subtítulos provisionales, no medidos contra audio.\n"
      "Revisión humana editorial, comprobación de fuentes, derechos y locución pendientes.\n"
      "No contiene vídeo ni audio; no es el producto comercial de 9,90 EUR.\n").encode()
    out=io.BytesIO()
    with ZipFile(out,"w",compression=ZIP_DEFLATED,compresslevel=9) as z:
        for path,data in sorted(entries.items()):
            info=ZipInfo(path,date_time=(2020,1,1,0,0,0))
            info.compress_type=ZIP_DEFLATED
            info.external_attr=0o100644<<16
            z.writestr(info,data)
    return out.getvalue(),manifest


def write_bundle(destination, root=ROOT):
    # Content-addressed output: reruns don't create another deliverable.
    destination=Path(destination)
    if destination.is_symlink() or not destination.is_dir() or destination.resolve()!=destination.absolute():
        raise ValueError("destination_must_be_existing_real_directory")
    data,manifest=build_bundle(root)
    fingerprint=sha(data)
    filename="Aula_Digital_BORRADOR_"+fingerprint+".zip"
    target=destination/filename
    if target.is_symlink():
        raise ValueError("unsafe_existing_bundle")
    created=False
    if not target.exists():
        # Write separately, then link exclusively; an interrupted run cannot
        # leave a partially-written file under the final content hash name.
        with tempfile.NamedTemporaryFile(dir=destination,delete=False) as handle:
            temp=Path(handle.name)
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        try:
            try:
                os.link(temp,target)
                created=True
            except FileExistsError:
                pass
        finally:
            temp.unlink(missing_ok=True)
    if target.is_symlink() or not target.is_file() or target.stat().st_size!=len(data) or target.read_bytes()!=data:
        raise ValueError("existing_bundle_integrity_mismatch")
    return {"created":created,"name":filename,"sha256":fingerprint,"bytes":len(data),
            "lessons":len(manifest["lessons"]),"cues":sum(r["cues"] for r in manifest["lessons"]),
            "corrections":sum(r["corrected_editorial_observation"] for r in manifest["lessons"]),
            "publishing_authorized":False}


def main(argv=None):
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output-dir",required=True,type=Path)
    args=cli.parse_args(argv)
    try:
        if Path.cwd().resolve()!=ROOT:
            raise ValueError("wrong_checkout")
        print(json.dumps(write_bundle(args.output_dir),ensure_ascii=False))
        return 0
    except (OSError,ValueError,TypeError,KeyError,AttributeError,RuntimeError):
        print("REGI-031: entrega bloqueada; material o destino no válido.",file=sys.stderr)
        return 1


if __name__=="__main__":
    sys.exit(main())

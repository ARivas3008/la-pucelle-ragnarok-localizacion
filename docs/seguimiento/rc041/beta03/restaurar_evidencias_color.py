#!/usr/bin/env python3
"""Restore the full original color screenshots from the QA ZIP; never colorize."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

from PIL import Image

SOURCES = {
    "B03-001-002.png": "qa_beta03_menus/03_objetos.png",
    "B03-003.png": "qa_beta03_menus/10_estado_prier.png",
    "B03-004.png": "qa_beta03_continuacion/11_dialogo_centro_completo.png",
    "B03-005.png": "qa_beta03_menus/10_estado_prier.png",
    "B03-006-007-008.png": "qa_beta03_menus/42_lista_carga.png",
    "B03-009.png": "qa_beta03_menus/27_fin.png",
    "B03-011.png": "qa_beta03_combate/38_compra_texto.png",
    "B03-012.png": "qa_beta03_combate/44_venta_confirmacion.png",
    "B03-013.png": "qa_beta03_combate/35_tienda_menu.png",
    "B03-014.png": "qa_beta03_continuacion/17_respuesta_completa.png",
}
def sha(data):
    return hashlib.sha256(data).hexdigest()

def read_original(z, source):
    names = [n for n in z.namelist() if not n.endswith("/")]
    matching = [n for n in names if n.replace("\\", "/").endswith(source)]
    if not matching:
        # Allow a flat ZIP, but only if the basename identifies identical bytes.
        matching = [n for n in names if PurePosixPath(n.replace("\\", "/")).name == PurePosixPath(source).name]
    if not matching:
        raise ValueError(f"Original not found: {source}")
    variants = {sha(z.read(n)): n for n in matching}
    if len(variants) != 1:
        raise ValueError(f"Ambiguous original: {source}: {matching}")
    member = next(iter(variants.values()))
    raw = z.read(member)
    with Image.open(io.BytesIO(raw)) as im:
        if im.format != "PNG":
            raise ValueError(f"Not a PNG: {member}")
        im.verify()
    with Image.open(io.BytesIO(raw)) as im:
        if im.width < 480 or im.height < 272 or not 1.70 <= im.width / im.height <= 1.80:
            raise ValueError(f"Not a complete PSP screenshot: {member}, {im.size}")
        rgb = im.convert("RGB")
        if not any(r != g or g != b for r,g,b in rgb.getdata()):
            raise ValueError(f"Grayscale image rejected: {member}")
        width, height = im.size
    return raw, {"source": member, "sha256": sha(raw), "width": width, "height": height, "bytes": len(raw)}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("--apply", action="store_true", help="Replace the evidence PNGs after validating all originals")
    args = p.parse_args()
    destination = Path(__file__).resolve().parent / "evidencias"
    prepared = {}
    with ZipFile(args.archive) as z:
        for target, source in SOURCES.items():
            prepared[target] = read_original(z, source)
    report = {target: meta for target, (_, meta) in prepared.items()}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.apply:
        destination.mkdir(exist_ok=True)
        for target, (raw, meta) in prepared.items():
            out = destination / target
            tmp = out.with_suffix(".png.tmp")
            tmp.write_bytes(raw)
            if sha(tmp.read_bytes()) != meta["sha256"]:
                raise IOError(f"Integrity check failed: {tmp}")
            tmp.replace(out)
        (destination / "SHA256_ORIGINALES_COLOR.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("Full-color evidence restored byte-for-byte. Review and commit the changes.")
    else:
        print("Dry run: no files changed. Use --apply after reviewing.")
if __name__ == "__main__":
    main()

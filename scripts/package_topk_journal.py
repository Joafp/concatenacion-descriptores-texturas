"""Empaqueta el artículo vigente y sus fuentes de compilación."""
import re
from argparse import ArgumentParser
from hashlib import sha256
from json import dumps
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

CARLOS = Path(__file__).resolve().parents[1] / "carlos"
README = """# Artículo de clasificación de texturas e imágenes de fondo de ojo

El PDF main_topk_margen.pdf corresponde a main.tex en este paquete.
Compilar con pdfLaTeX y BibTeX desde el directorio descomprimido.

    pdflatex -halt-on-error main.tex
    bibtex main
    pdflatex -halt-on-error main.tex
    pdflatex -halt-on-error main.tex
"""


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Path to a new ZIP archive")
    parser.add_argument("--breve", action="store_true", help="Empaquetar la edición breve")
    args = parser.parse_args()
    stem = "articulo_breve" if args.breve else "main"
    source = stem + ".tex"
    pdf = "articulo_breve.pdf" if args.breve else "main_topk_margen.pdf"
    figures = sorted(set(re.findall(
        r"figures/[\w./-]+\.(?:pdf|jpg|png|jpeg)",
        (CARLOS / source).read_text(encoding="utf-8"),
    )))
    assets = [
        source, pdf, "references.bib", "cas-sc.cls", "cas-common.sty", *figures,
        *(p.relative_to(CARLOS).as_posix() for p in sorted((CARLOS / "thumbnails").glob("*.jpeg"))),
    ]
    files = {name: (CARLOS / name).read_bytes() for name in assets}
    header = README.replace(" e imágenes de fondo de ojo", "") if args.breve else README
    files["README.md"] = header.replace("main_topk_margen.pdf", pdf).replace("main.tex", source).replace("bibtex main", "bibtex " + stem).encode("utf-8")
    hashes = {name: sha256(content).hexdigest() for name, content in sorted(files.items())}
    files["SHA256SUMS.json"] = (dumps(hashes, indent=2) + "\n").encode("utf-8")
    with ZipFile(args.output, "x", compression=ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    print(args.output.resolve())


if __name__ == "__main__":
    main()

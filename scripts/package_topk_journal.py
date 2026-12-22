"""Empaqueta el artículo vigente y sus fuentes de compilación."""
import re
from argparse import ArgumentParser
from hashlib import sha256
from json import dumps
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

CARLOS = Path(__file__).resolve().parents[1] / "carlos"
FIGURES = sorted(set(re.findall(r"figures/[\w./-]+\.(?:pdf|jpg|png|jpeg)", (CARLOS / "main.tex").read_text(encoding="utf-8"))))
FILES = (
    "main.tex", "main_topk_margen.pdf", "references.bib", "cas-sc.cls", "cas-common.sty",
    *FIGURES,
    *(p.relative_to(CARLOS).as_posix() for p in sorted((CARLOS / "thumbnails").glob("*.jpeg"))),
)
README = """# Artículo de clasificación de texturas e imágenes de fondo de ojo

El PDF main_topk_margen.pdf corresponde a main.tex, la única fuente del artículo.
Compilar con pdfLaTeX y BibTeX desde el directorio descomprimido.

    pdflatex -halt-on-error main.tex
    bibtex main
    pdflatex -halt-on-error main.tex
    pdflatex -halt-on-error main.tex
"""


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Path to a new ZIP archive")
    args = parser.parse_args()
    files = {name: (CARLOS / name).read_bytes() for name in FILES}
    files["README.md"] = README.encode("utf-8")
    hashes = {name: sha256(content).hexdigest() for name, content in sorted(files.items())}
    files["SHA256SUMS.json"] = (dumps(hashes, indent=2) + "\n").encode("utf-8")
    with ZipFile(args.output, "x", compression=ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    print(args.output.resolve())


if __name__ == "__main__":
    main()

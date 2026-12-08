"""Export the reviewed PR's exact manuscript and templates for isolated TeX probes."""
import importlib.util
import subprocess
import sys
from pathlib import Path

root, output = map(lambda value: Path(value).resolve(), sys.argv[1:])
output.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(root))
sys.path.insert(0, str(root / "scripts"))
spec = importlib.util.spec_from_file_location("build_pdf", root / "scripts/build-pdf.py")
builder_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder_module)
from paper import academic

def academic_tex(markdown, variables, target):
    args = ["pandoc", "-f", "markdown", "-t", "latex", "--number-sections",
            "--template", root / "scripts/paper/academic.tex", "-o", output / "academic.tex"]
    for name, value in variables.items():
        args.extend(("-V", f"{name}={value}"))
    (output / "academic.md").write_text(markdown)
    subprocess.run(args, cwd=root, input=markdown, text=True, check=True)
    target.touch()

academic.build = academic_tex
for edition in ("academic", "author"):
    builder = builder_module.CirclePDFBuilder(
        str(root / "scripts/plop.paper.config.yaml"), str(root), edition=edition
    )
    builder.config["output"]["directory"] = str(output)
    if edition == "author":
        builder.config["pdf_engine"] = "lualatex"
        def author_tex(markdown, target, *, short_toc=""):
            args, *_ = builder._build_pandoc_arguments(
                root / "scripts/template.tex", output / "author.tex", short_toc
            )
            args[args.index("--to") + 1] = "latex"
            args = [arg for arg in args if not arg.startswith("--pdf-engine")]
            (output / "author.md").write_text(markdown)
            subprocess.run(args, cwd=root, input=builder_module.latex_citations(markdown),
                           text=True, check=True)
            target.touch()
            return True
        builder._call_pandoc = author_tex
    if not builder.build():
        raise SystemExit(f"Could not export {edition}")

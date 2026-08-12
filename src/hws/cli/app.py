from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from hws.document.protection import segment_document
from hws.document.roundtrip import reconstruct
from hws.patterns.catalog import load_catalog
from hws.patterns.scanner import scan_text

app = typer.Typer(no_args_is_help=True, help="Human Writing Supersystem CLI")
console = Console()

def default_catalog() -> Path:
    return Path.cwd() / "catalog" / "patterns.yaml"

@app.command("catalog-check")
def catalog_check(catalog: Path | None = None) -> None:
    patterns = load_catalog(catalog or default_catalog())
    console.print(f"[green]Catalog valid:[/green] {len(patterns)} patterns")

@app.command("scan")
def scan(file: Path, catalog: Path | None = None, json_output: bool = typer.Option(False, "--json")) -> None:
    text = file.read_text(encoding="utf-8")
    doc = segment_document(text)
    patterns = load_catalog(catalog or default_catalog())
    findings = []
    for region in doc.regions:
        if region.protected:
            continue
        for finding in scan_text(region.text, patterns):
            finding.span.start += region.start
            finding.span.end += region.start
            findings.append(finding)
    if json_output:
        console.print_json(data=[f.model_dump() for f in findings])
        return
    table = Table(title=f"HWS scan — {file.name}")
    for col in ("Severity","Pattern","Evidence","Span"):
        table.add_column(col)
    for f in findings:
        table.add_row(f.severity, f.pattern_id, f.evidence, f"{f.span.start}:{f.span.end}")
    console.print(table)
    console.print(f"{len(findings)} finding(s)")

@app.command("roundtrip-check")
def roundtrip_check(file: Path) -> None:
    text = file.read_text(encoding="utf-8")
    if reconstruct(segment_document(text)) != text:
        raise typer.Exit(code=1)
    console.print("[green]Exact round-trip passed[/green]")

if __name__ == "__main__":
    app()

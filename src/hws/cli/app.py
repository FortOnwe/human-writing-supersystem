from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from hws.analyzer.report import analyze_text
from hws.document.protection import segment_document
from hws.document.roundtrip import reconstruct
from hws.patterns.catalog import load_catalog
from hws.reporting.json_report import report_json
from hws.rewrite.engine import rewrite_safely
from hws.semantic.extractor import build_semantic_ledger
from hws.semantic.validator import validate_semantic_fidelity

app = typer.Typer(no_args_is_help=True, help="Human Writing Supersystem CLI")
console = Console()


def default_catalog() -> Path:
    candidate = Path.cwd() / "catalog" / "patterns.yaml"
    if candidate.exists():
        return candidate
    return Path(__file__).resolve().parents[4] / "catalog" / "patterns.yaml"


@app.command("catalog-check")
def catalog_check(catalog: Path | None = None) -> None:
    patterns = load_catalog(catalog or default_catalog())
    families = len({pattern.family for pattern in patterns})
    console.print(f"[green]Catalog valid:[/green] {len(patterns)} patterns across {families} families")


@app.command("scan")
def scan(
    file: Path,
    catalog: Path | None = None,
    json_output: Annotated[
        bool,
        typer.Option("--json", help="Emit the complete evidence report as JSON."),
    ] = False,
    output: Annotated[
        Path | None,
        typer.Option("--output", "-o", help="Write the report to a file."),
    ] = None,
) -> None:
    text = file.read_text(encoding="utf-8")
    patterns = load_catalog(catalog or default_catalog())
    report = analyze_text(text, patterns, source=str(file))

    if json_output or output is not None:
        payload = report_json(report)
        if output is not None:
            output.write_text(payload + "\n", encoding="utf-8")
            console.print(f"[green]Wrote report:[/green] {output}")
        else:
            console.print(payload)
        return

    table = Table(title=f"HWS scan — {file.name}")
    table.add_column("Severity")
    table.add_column("Pattern")
    table.add_column("Evidence")
    table.add_column("Location")
    for finding in report.findings:
        location = (
            f"{finding.line}:{finding.column}"
            if finding.scope == "span" and finding.line is not None
            else "document"
        )
        table.add_row(
            finding.severity,
            finding.pattern_id,
            finding.evidence[:70].replace("\n", " "),
            location,
        )
    console.print(table)
    console.print(
        f"{report.summary.finding_count} finding(s) | "
        f"density={report.summary.weighted_density_per_1000_words:.2f}/1k "
        f"({report.summary.density_class}) | "
        f"protected={report.summary.protected_region_count}"
    )


@app.command("roundtrip-check")
def roundtrip_check(file: Path) -> None:
    text = file.read_text(encoding="utf-8")
    if reconstruct(segment_document(text)) != text:
        raise typer.Exit(code=1)
    console.print("[green]Exact round-trip passed[/green]")


@app.command("ledger")
def ledger(
    file: Path,
    output: Annotated[
        Path | None,
        typer.Option("--output", "-o", help="Write the semantic ledger as JSON."),
    ] = None,
) -> None:
    text = file.read_text(encoding="utf-8")
    payload = build_semantic_ledger(text).model_dump_json(indent=2)
    if output is not None:
        output.write_text(payload + "\n", encoding="utf-8")
        console.print(f"[green]Wrote ledger:[/green] {output}")
    else:
        console.print(payload)


@app.command("validate")
def validate(
    source: Path,
    candidate: Path,
) -> None:
    report = validate_semantic_fidelity(
        source.read_text(encoding="utf-8"),
        candidate.read_text(encoding="utf-8"),
    )
    console.print(report.model_dump_json(indent=2))
    if not report.passed:
        raise typer.Exit(code=2)


@app.command("rewrite-safe")
def rewrite_safe(
    file: Path,
    catalog: Path | None = None,
    output: Annotated[
        Path | None,
        typer.Option("--output", "-o", help="Write the selected rewrite."),
    ] = None,
    report: Annotated[
        Path | None,
        typer.Option("--report", help="Write the candidate-selection report as JSON."),
    ] = None,
) -> None:
    text = file.read_text(encoding="utf-8")
    patterns = load_catalog(catalog or default_catalog())
    result = rewrite_safely(text, patterns, source_name=str(file))

    if output is not None:
        output.write_text(result.selected_text, encoding="utf-8")
        console.print(f"[green]Wrote rewrite:[/green] {output}")
    else:
        console.print(result.selected_text)

    if report is not None:
        report.write_text(result.model_dump_json(indent=2) + "\n", encoding="utf-8")
        console.print(f"[green]Wrote rewrite report:[/green] {report}")

    selected = next(
        candidate for candidate in result.candidates if candidate.name == result.selected_candidate
    )
    if selected.score is not None and not selected.score.valid:
        raise typer.Exit(code=2)


if __name__ == "__main__":
    app()

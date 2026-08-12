from __future__ import annotations

from hws.schemas.report import ScanReport


def report_json(report: ScanReport, indent: int = 2) -> str:
    return report.model_dump_json(indent=indent)

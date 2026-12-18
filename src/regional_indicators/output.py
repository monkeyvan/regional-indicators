import csv
import json
from decimal import Decimal, localcontext
from typing import TextIO

from .analysis import Change

COLUMNS = ("region", "period", "indicator", "unit", "value", "previous", "difference", "percent", "status")


def decimal_text(value: Decimal | None, places: int | None = None) -> str | None:
    if value is None:
        return None
    if places is None:
        return format(value, "f")
    with localcontext() as context:
        context.prec = 220
        rounded = value.quantize(Decimal(1).scaleb(-places))
    return format(rounded, "f")


def change_row(change: Change) -> dict:
    record = change.observation
    return {
        "region": record.region,
        "period": record.period,
        "indicator": record.indicator,
        "unit": record.unit,
        "value": decimal_text(record.value),
        "previous": decimal_text(change.previous),
        "difference": decimal_text(change.difference),
        "percent": decimal_text(change.percent, 4),
        "status": change.status,
    }


def write_changes(changes: list[Change], stream: TextIO, format_name: str) -> None:
    rows = [change_row(change) for change in changes]
    if format_name == "json":
        json.dump(rows, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    elif format_name == "csv":
        writer = csv.DictWriter(stream, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    else:
        raise ValueError(f"unknown output format: {format_name}")

import csv
import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import TextIO

FIELDS = ("region", "period", "indicator", "value", "unit")
MONTH = re.compile(r"([0-9]{4})-(0[1-9]|1[0-2])\Z")


@dataclass(frozen=True)
class Observation:
    region: str
    period: str
    indicator: str
    value: Decimal
    unit: str

    @property
    def month_index(self) -> int:
        year, month = map(int, self.period.split("-"))
        return year * 12 + month - 1


def read_observations(stream: TextIO) -> list[Observation]:
    reader = csv.DictReader(stream, strict=True)
    if reader.fieldnames is None:
        raise ValueError("missing CSV header")
    names = [name.strip() for name in reader.fieldnames]
    if len(names) != len(set(names)) or set(names) != set(FIELDS):
        raise ValueError("header must contain region, period, indicator, value, unit once each")
    reader.fieldnames = names
    observations = []
    seen = set()
    units = {}
    for row in reader:
        line = reader.line_num
        if None in row or any(value is None for value in row.values()):
            raise ValueError(f"line {line}: incorrect number of fields")
        row = {key: value.strip() for key, value in row.items()}
        if not all(row.values()):
            raise ValueError(f"line {line}: empty field")
        if not MONTH.fullmatch(row["period"]) or row["period"].startswith("0000"):
            raise ValueError(f"line {line}: period must be YYYY-MM with a valid year and month")
        try:
            value = Decimal(row["value"])
        except InvalidOperation as error:
            raise ValueError(f"line {line}: invalid value") from error
        if not value.is_finite() or abs(value.adjusted()) > 100 or len(value.as_tuple().digits) > 50:
            raise ValueError(f"line {line}: value must be finite with at most 50 digits and exponent within 100")
        key = (row["region"], row["period"], row["indicator"])
        if key in seen:
            raise ValueError(f"line {line}: duplicate observation {key}")
        seen.add(key)
        unit = units.setdefault(row["indicator"], row["unit"])
        if unit != row["unit"]:
            raise ValueError(f"line {line}: inconsistent unit for {row['indicator']}")
        observations.append(Observation(row["region"], row["period"], row["indicator"], value, row["unit"]))
    if not observations:
        raise ValueError("no observations")
    return observations

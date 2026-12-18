from dataclasses import dataclass
from decimal import Decimal, localcontext
from typing import Iterable

from .data import Observation


@dataclass(frozen=True)
class Change:
    observation: Observation
    previous: Decimal | None
    difference: Decimal | None
    percent: Decimal | None
    status: str


def annual_changes(observations: Iterable[Observation]) -> list[Change]:
    records = list(observations)
    index = {(r.region, r.indicator, r.month_index): r for r in records}
    if len(index) != len(records):
        raise ValueError("duplicate observations")
    result = []
    for record in sorted(records, key=lambda r: (r.region, r.indicator, r.period)):
        previous = index.get((record.region, record.indicator, record.month_index - 12))
        if previous is None:
            result.append(Change(record, None, None, None, "missing_base"))
            continue
        if previous.unit != record.unit:
            raise ValueError("inconsistent units")
        with localcontext() as context:
            context.prec = 60
            difference = record.value - previous.value
            percent = difference / previous.value * 100 if previous.value > 0 else None
        status = "ok" if percent is not None else "nonpositive_base"
        result.append(Change(record, previous.value, difference, percent, status))
    return result

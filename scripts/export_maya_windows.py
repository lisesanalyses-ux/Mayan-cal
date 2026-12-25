from __future__ import annotations

import csv
import json
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from pathlib import Path

GMT_CORRELATION = 584283
TZOLKIN_DAYS = 260
CALENDAR_ROUND_DAYS = 18980


@dataclass(frozen=True)
class CycleWindow:
    anchor_date: str
    jdn: int
    days_since_gmt: int
    next_tzolkin_return: str
    next_calendar_round_return: str


def to_jdn(d: date) -> int:
    year, month, day = d.year, d.month, d.day
    a = (14 - month) // 12
    y_adj = year + 4800 - a
    m_adj = month + 12 * a - 3
    return (
        day
        + (153 * m_adj + 2) // 5
        + 365 * y_adj
        + y_adj // 4
        - y_adj // 100
        + y_adj // 400
        - 32045
    )


def build_windows(start: date, end: date, step_days: int = 1) -> list[CycleWindow]:
    rows: list[CycleWindow] = []
    cur = start
    while cur <= end:
        jdn = to_jdn(cur)
        rows.append(
            CycleWindow(
                anchor_date=cur.isoformat(),
                jdn=jdn,
                days_since_gmt=jdn - GMT_CORRELATION,
                next_tzolkin_return=(cur + timedelta(days=TZOLKIN_DAYS)).isoformat(),
                next_calendar_round_return=(cur + timedelta(days=CALENDAR_ROUND_DAYS)).isoformat(),
            )
        )
        cur += timedelta(days=step_days)
    return rows


def export_windows(rows: list[CycleWindow], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "maya_cycle_windows.csv"
    json_path = out_dir / "maya_cycle_windows.json"

    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "anchor_date",
                "jdn",
                "days_since_gmt",
                "next_tzolkin_return",
                "next_calendar_round_return",
            ],
        )
        writer.writeheader()
        for row in rows:
            writer.writerow(asdict(row))

    json_path.write_text(
        json.dumps(
            {
                "gmt_correlation": GMT_CORRELATION,
                "tzolkin_days": TZOLKIN_DAYS,
                "calendar_round_days": CALENDAR_ROUND_DAYS,
                "windows": [asdict(r) for r in rows],
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


if __name__ == "__main__":
    windows = build_windows(date(2026, 12, 26), date(2027, 12, 31), step_days=1)
    export_windows(windows, Path("exports"))
    print(f"Exportováno {len(windows)} oken do ./exports/")

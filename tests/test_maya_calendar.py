from __future__ import annotations

from datetime import date, timedelta

GMT_CORRELATION = 584283
TZOLKIN_CYCLE_DAYS = 260
CALENDAR_ROUND_DAYS = 18980
HAAB_MONTHS = [
    "Pop", "Wo'", "Sip", "Sotz'", "Sek", "Xul", "Yaxk'in", "Mol", "Ch'en",
    "Yax", "Sak'", "Keh", "Mak", "K'ank'in", "Muwan", "Pax", "Kayab", "Kumk'u",
]
LORDS_OF_NIGHT = ["G9", "G1", "G2", "G3", "G4", "G5", "G6", "G7", "G8"]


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


def to_long_count(days_since_epoch: int) -> tuple[int, int, int, int, int]:
    rem = days_since_epoch
    baktun, rem = divmod(rem, 144000)
    katun, rem = divmod(rem, 7200)
    tun, rem = divmod(rem, 360)
    winal, kin = divmod(rem, 20)
    return baktun, katun, tun, winal, kin


def to_haab(days_since_epoch: int, offset: int = 348) -> tuple[int, str]:
    pos = (days_since_epoch + offset) % 365
    if pos >= 360:
        return pos - 360, "Wayeb'"
    month_idx, day = divmod(pos, 20)
    return day, HAAB_MONTHS[month_idx]


def lord_of_night(days_since_epoch: int) -> str:
    return LORDS_OF_NIGHT[days_since_epoch % 9]


def run_tests() -> None:
    # 1. GMT kotva a Long Count pro 2026-12-25
    target = date(2026, 12, 25)
    jdn = to_jdn(target)
    diff = jdn - GMT_CORRELATION
    assert jdn == 2461400
    assert diff == 1877117
    assert to_long_count(diff) == (13, 0, 14, 3, 17)

    # 2. Páni noci: striktně 9denní perioda
    lords_window = [lord_of_night(diff + i) for i in range(18)]
    assert lords_window[:9] == lords_window[9:]
    assert len(set(lords_window[:9])) == 9

    # 3. Haab' a pokrytí Wayeb' v celém 365denním cyklu
    wayeb_days = [to_haab(diff + i) for i in range(365) if to_haab(diff + i)[1] == "Wayeb'"]
    assert [d for d, _ in wayeb_days] == [0, 1, 2, 3, 4]

    # 4. Návraty cyklů (+260 a +18 980 dní)
    tz_return = target + timedelta(days=TZOLKIN_CYCLE_DAYS)
    cr_return = target + timedelta(days=CALENDAR_ROUND_DAYS)

    diff_tz = to_jdn(tz_return) - GMT_CORRELATION
    diff_cr = to_jdn(cr_return) - GMT_CORRELATION

    assert diff_tz % 260 == diff % 260
    assert diff_cr % 260 == diff % 260
    assert diff_cr % 365 == diff % 365
    assert to_haab(diff_cr) == to_haab(diff)

    print("OK: GMT, Long Count, Páni noci, Wayeb' i návraty cyklů prošly.")


if __name__ == "__main__":
    run_tests()

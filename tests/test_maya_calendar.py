from __future__ import annotations

from datetime import date, timedelta

GMT_CORRELATION = 584283
TZOLKIN_CYCLE_DAYS = 260
CALENDAR_ROUND_DAYS = 18980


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


def next_tzolkin_return(d: date) -> date:
    return d + timedelta(days=TZOLKIN_CYCLE_DAYS)


def next_calendar_round_return(d: date) -> date:
    return d + timedelta(days=CALENDAR_ROUND_DAYS)


def run_tests() -> None:
    # 1. Epochová kotva GMT 584283 (0.0.0.0.0)
    epoch_date = date(3114, 8, 11)  # proleptický gregoriánský orientační test
    epoch_jdn = to_jdn(epoch_date)
    assert epoch_jdn == GMT_CORRELATION, f"Očekáván JDN {GMT_CORRELATION}, vráceno {epoch_jdn}"
    assert to_long_count(epoch_jdn - GMT_CORRELATION) == (0, 0, 0, 0, 0)

    # 2. Kontrola 25. 12. 2026
    target = date(2026, 12, 25)
    target_jdn = to_jdn(target)
    diff = target_jdn - GMT_CORRELATION
    assert target_jdn == 2461400, f"Očekáván JDN 2461400, vráceno {target_jdn}"
    assert diff == 1877117, f"Očekávaný posun 1877117, vráceno {diff}"
    assert to_long_count(diff) == (13, 0, 14, 3, 17)

    # 3. Návraty cyklů (+260 a +18 980 dní)
    tz_return = next_tzolkin_return(target)
    cr_return = next_calendar_round_return(target)

    assert (tz_return - target).days == 260
    assert (cr_return - target).days == 18980

    # Shoda zbytku v 260denním i 18980denním cyklu
    assert (to_jdn(tz_return) - GMT_CORRELATION) % 260 == diff % 260
    assert (to_jdn(cr_return) - GMT_CORRELATION) % 260 == diff % 260
    assert (to_jdn(cr_return) - GMT_CORRELATION) % 365 == diff % 365

    # 4. Zpětná rekonstrukce Long Countu na dny
    b, k, t, w, i = to_long_count(diff)
    reconstructed = b * 144000 + k * 7200 + t * 360 + w * 20 + i
    assert reconstructed == diff

    print("OK: GMT kotva, Long Count i návraty cyklů prošly.")


if __name__ == "__main__":
    run_tests()

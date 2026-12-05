from datetime import date, datetime, timedelta


def eur_value(entry, rate: float) -> float:
    if entry["kind"] == "payout":
        return -(entry["euros"] + entry["points"] / rate)
    return entry["euros"] + entry["points"] / rate


def platform_rate(platform) -> float:
    rate = float(platform["points_per_eur"])
    return rate if rate > 0 else 100.0


def day_bounds(day: date | None = None) -> tuple[str, str]:
    day = day or date.today()
    start = datetime.combine(day, datetime.min.time())
    end = start + timedelta(days=1)
    return start.isoformat(timespec="seconds"), end.isoformat(timespec="seconds")


def platform_day_totals(db, platform, day: date | None = None) -> dict:
    start, end = day_bounds(day)
    rows = db.entries_between(start, end)
    rows = [r for r in rows if r["platform_id"] == platform["id"]]
    rate = platform_rate(platform)
    euros = points = 0.0
    minutes = 0
    count = 0
    for r in rows:
        if r["kind"] == "payout":
            continue
        euros += r["euros"]
        points += r["points"]
        minutes += r["minutes"]
        count += 1
    return {
        "euros": euros,
        "points": points,
        "eur_equivalent": euros + points / rate,
        "minutes": minutes,
        "count": count,
    }


def platform_lifetime(db, platform) -> dict:
    rows = db.conn.execute(
        "SELECT * FROM entries WHERE platform_id = ?", (platform["id"],)
    ).fetchall()
    rate = platform_rate(platform)
    earned = redeemed = 0.0
    minutes = 0
    count = 0
    for r in rows:
        if r["kind"] == "payout":
            redeemed += r["euros"] + r["points"] / rate
            continue
        earned += r["euros"] + r["points"] / rate
        minutes += r["minutes"]
        count += 1
    return {
        "earned_eur": earned,
        "redeemed_eur": redeemed,
        "balance_eur": earned - redeemed,
        "minutes": minutes,
        "count": count,
    }


def hourly_rate(db) -> float | None:
    rows = db.conn.execute(
        "SELECT * FROM entries WHERE kind != 'payout' AND minutes > 0"
    ).fetchall()
    platforms = {p["id"]: p for p in db.platforms()}
    earned = 0.0
    minutes = 0
    for r in rows:
        platform = platforms.get(r["platform_id"])
        if platform is None:
            continue
        earned += (r["euros"] + r["points"] / platform_rate(platform)) * (
            1 if r["kind"] != "payout" else -1
        )
        minutes += r["minutes"]
    if minutes == 0:
        return None
    return earned / minutes * 60.0


def last7_series(db) -> list[tuple[str, float]]:
    platforms = {p["id"]: p for p in db.platforms()}
    out = []
    for offset in range(6, -1, -1):
        day = date.today() - timedelta(days=offset)
        start, end = day_bounds(day)
        total = 0.0
        for r in db.entries_between(start, end):
            if r["kind"] == "payout":
                continue
            platform = platforms.get(r["platform_id"])
            if platform is None:
                continue
            total += r["euros"] + r["points"] / platform_rate(platform)
        out.append((day.strftime("%d/%m"), total))
    return out

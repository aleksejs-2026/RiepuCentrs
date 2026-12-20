"""Synthetic demo only. Never use as manufacturer fitment advice."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from db import initialize, database, one

RIGA = ZoneInfo("Europe/Riga")
SIZES = [
    (205, 55, 16, 6.5, "5x112", 46, 57.1),
    (225, 45, 17, 7.5, "5x112", 49, 57.1),
    (195, 65, 15, 6, "5x100", 38, 57.1),
    (225, 50, 18, 8, "5x120", 34, 72.6),
    (215, 60, 17, 7, "5x114.3", 45, 66.1),
]
CARS = [
    "Volkswagen Golf",
    "Audi A3",
    "Škoda Fabia",
    "BMW 320i",
    "Nissan Qashqai",
    "Škoda Octavia",
    "Volkswagen Passat",
    "Seat Ibiza",
    "BMW 520i",
    "Renault Kadjar",
    "Seat Leon",
    "Audi A4",
    "Volkswagen Polo",
    "BMW X1",
    "Nissan X-Trail",
]
SEASONS = ["Ziemas", "Vasaras", "Vissezonas"]


def seed():
    initialize()
    now = datetime.now(RIGA)
    with database(True) as c:
        if one(c, "SELECT id FROM services LIMIT 1"):
            return
        for i, s in enumerate(["R13–R15", "R16", "R17", "R18", "R19–R20"]):
            c.execute(
                "INSERT INTO services VALUES(?,?,?)",
                (i + 1, "Riepu maiņa " + s, [3000, 3500, 4000, 4500, 5500][i]),
            )
        for i, car in enumerate(CARS):
            brand, model = car.split(" ", 1)
            c.execute(
                "INSERT INTO vehicles VALUES(?,?,?,?,?)",
                (
                    i + 1,
                    brand,
                    model,
                    2018 + i % 4,
                    ["1.6", "2.0", "1.4", "2.0", "1.5"][i % 5],
                ),
            )
            c.execute(
                "INSERT INTO vehicle_sizes VALUES(NULL,?,?,?,?,?,?,?,?)",
                (i + 1, *SIZES[i % 5]),
            )
        for i in range(35):
            w, h, d, rw, pcd, et, dia = SIZES[i % 5]
            idx = i // 5
            brand = [
                "Michelin",
                "Continental",
                "Bridgestone",
                "Nokian",
                "BBS",
                "Ronal",
                "OZ",
            ][idx]
            model = [
                "Alpin 7",
                "PremiumContact 7",
                "Turanza All Season 6",
                "Snowproof 2",
                "SR",
                "R56",
                "Racing",
            ][idx]
            c.execute(
                "INSERT INTO products VALUES(?,?,?,?,?,?,?,1)",
                (
                    i + 1,
                    "riepas" if i < 20 else "diski",
                    brand,
                    model,
                    d,
                    8500 + i * 150,
                    8 + i % 4 * 4,
                ),
            )
            if i < 20:
                c.execute(
                    "INSERT INTO tires VALUES(?,?,?,?,?,?)",
                    (i + 1, w, h, SEASONS[idx % 3], 91 + i % 7, "HVW"[i % 3]),
                )
            else:
                c.execute(
                    "INSERT INTO rims VALUES(?,?,?,?,?,?)",
                    (i + 1, rw, pcd, et, dia, "Vieglmetāla"),
                )
        day = now.date() + timedelta(days=1)
        for i in range(10):
            while day.weekday() > 4:
                day += timedelta(days=1)
            c.execute(
                "INSERT INTO appointments(day,hour,service_id,phone,name) VALUES(?,?,?,?,?)",
                (
                    day.isoformat(),
                    [10, 13, 16][i % 3],
                    1 + i % 5,
                    f"2000000{i}",
                    "Demo " + str(i + 1),
                ),
            )
            if i % 3 == 2:
                day += timedelta(days=1)
        t = int(now.timestamp())
        for i in range(5):
            c.execute(
                "INSERT INTO reservations VALUES(?,?,?,?,?,NULL)",
                (i + 1, f"2000000{i}", t, t + 86400, "reserved"),
            )
            c.execute(
                "INSERT INTO reservation_items SELECT ?,id,2,cents FROM products WHERE id=?",
                (i + 1, 6 + i),
            )


if __name__ == "__main__":
    seed()

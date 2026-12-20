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


def _demo_rows(now):
    # Group rows so the remote database receives one INSERT per table.
    data = {
        t: []
        for t in (
            "services",
            "vehicles",
            "vehicle_sizes",
            "products",
            "tires",
            "rims",
            "appointments",
            "reservations",
            "reservation_items",
        )
    }
    for i, size in enumerate(["R13–R15", "R16", "R17", "R18", "R19–R20"]):
        data["services"].append(
            (i + 1, "Riepu maiņa " + size, [3000, 3500, 4000, 4500, 5500][i])
        )
    for i, car in enumerate(CARS):
        brand, model = car.split(" ", 1)
        variant = ["1.6", "2.0", "1.4", "2.0", "1.5"][i % 5]
        data["vehicles"].append((i + 1, brand, model, 2018 + i % 4, variant))
        data["vehicle_sizes"].append((i + 1, i + 1, *SIZES[i % 5]))
    models = [
        ("Michelin", "Alpin 7"),
        ("Continental", "PremiumContact 7"),
        ("Bridgestone", "Turanza All Season 6"),
        ("Nokian", "Snowproof 2"),
        ("BBS", "SR"),
        ("Ronal", "R56"),
        ("OZ", "Racing"),
    ]
    for i in range(35):
        w, h, d, rw, pcd, et, dia = SIZES[i % 5]
        brand, model = models[i // 5]
        kind = "riepas" if i < 20 else "diski"
        data["products"].append(
            (i + 1, kind, brand, model, d, 8500 + i * 150, 8 + i % 4 * 4, 1)
        )
        if i < 20:
            data["tires"].append(
                (i + 1, w, h, SEASONS[i // 5 % 3], 91 + i % 7, "HVW"[i % 3])
            )
        else:
            data["rims"].append((i + 1, rw, pcd, et, dia, "Vieglmetāla"))
    day = now.date() + timedelta(days=1)
    for i in range(10):
        while day.weekday() > 4:
            day += timedelta(days=1)
        data["appointments"].append(
            (
                i + 1,
                day.isoformat(),
                [10, 13, 16][i % 3],
                1 + i % 5,
                f"2000000{i}",
                "Demo " + str(i + 1),
                "",
                "",
                "confirmed",
            )
        )
        if i % 3 == 2:
            day += timedelta(days=1)
    t = int(now.timestamp())
    for i in range(5):
        data["reservations"].append(
            (i + 1, f"2000000{i}", t, t + 86400, "reserved", None)
        )
        data["reservation_items"].append((i + 1, 6 + i, 2, data["products"][5 + i][5]))
    return data


def seed():
    initialize()
    with database(True) as c:
        if one(c, "SELECT id FROM services LIMIT 1"):
            return
        for table, records in _demo_rows(datetime.now(RIGA)).items():
            group = "(" + ",".join("?" for _ in records[0]) + ")"
            placeholders = ",".join([group] * len(records))
            values = tuple(value for record in records for value in record)
            c.execute(f"INSERT INTO {table} VALUES {placeholders}", values)


if __name__ == "__main__":
    seed()

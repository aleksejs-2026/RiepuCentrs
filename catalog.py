import time
from decimal import Decimal, InvalidOperation
from db import rows
from seed import SEASONS


class Invalid(ValueError):
    pass


def number(raw, low=1, high=99999):
    try:
        n = int(str(raw))
    except ValueError:
        raise Invalid("Ievadiet veselu skaitli.")
    if not low <= n <= high:
        raise Invalid(f"Atļauts skaitlis no {low} līdz {high}.")
    return n


def amount(raw, scale=100):
    try:
        v = Decimal(str(raw).replace(",", "."))
        if v.is_finite() and 0 < v <= 1_000_000 and v * scale == int(v * scale):
            return int(v * scale)
    except (InvalidOperation, ValueError):
        pass
    raise Invalid("Norādiet pozitīvu skaitli ar pareizu precizitāti.")


def clean(raw, limit=60, required=True):
    s = str(raw or "").strip()
    if (required and not s) or len(s) > limit:
        raise Invalid(f"Pārbaudiet ievadītos laukus (līdz {limit} rakstzīmēm).")
    return s


def money(cents):
    return f"{cents / 100:.2f}".replace(".", ",") + " €"


def vehicles(c):
    return rows(
        c,
        """SELECT v.*,s.width,s.profile,s.diameter,s.rim_width,s.pcd,s.et,s.dia
    FROM vehicles v JOIN vehicle_sizes s ON v.id=s.vehicle_id ORDER BY v.brand,v.model""",
    )


def goods(c, kind=None, admin=False, **filters):
    data = rows(
        c,
        """SELECT p.*,t.width,t.profile,t.season,t.load_index,t.speed,
        r.rim_width,r.pcd,r.et,r.dia,r.material,
        COALESCE((SELECT SUM(i.qty) FROM reservation_items i JOIN reservations b
        ON b.id=i.reservation_id WHERE i.product_id=p.id AND b.status='reserved' AND b.expires>?),0) AS held
        FROM products p LEFT JOIN tires t ON p.id=t.product_id
        LEFT JOIN rims r ON p.id=r.product_id ORDER BY p.cents,p.id""",
        int(time.time()),
    )
    result = []
    maximum = amount(filters["price"]) if filters.get("price") else None
    qty = number(filters["qty"], 0) if filters.get("qty") else 0
    for p in data:
        if not admin and not p["visible"] or kind and kind != p["kind"]:
            continue
        p["available"] = p["stock"] - p["held"]
        if maximum and p["cents"] > maximum or p["available"] < qty:
            continue
        p["size"] = (
            f"{p['width']}/{p['profile']} R{p['diameter']} {p['load_index']}{p['speed']}"
            if p["kind"] == "riepas"
            else f"{p['rim_width']:g}J R{p['diameter']} · {p['pcd']} · ET{p['et']} · DIA {p['dia']:g}"
        )
        if (
            filters.get("q", "").strip().casefold()
            not in f"{p['brand']} {p['model']} {p['size']}".casefold()
        ):
            continue
        if any(
            str(filters[k]).lower().replace("×", "x") != str(p[k]).lower()
            for k in (
                "id",
                "diameter",
                "width",
                "profile",
                "season",
                "pcd",
                "et",
                "brand",
                "rim_width",
                "dia",
                "material",
            )
            if filters.get(k) not in (None, "")
        ):
            continue
        result.append(p)
    return result


def services(c):
    return rows(c, "SELECT * FROM services ORDER BY id")


def product(c, f):
    kind = f.get("kind")
    if kind not in ("riepas", "diski"):
        raise Invalid("Nepareiza preču grupa.")
    common = (
        kind,
        clean(f.get("brand")),
        clean(f.get("model")),
        number(f.get("diameter"), 12, 24),
        amount(f.get("price")),
        number(f.get("stock"), 0),
        int(bool(f.get("visible"))),
    )
    if f.get("id"):
        pid = number(f["id"])
        current = goods(c, kind, True, id=pid)
        if not current or current[0]["held"] > common[5]:
            raise Invalid("Atlikums nevar būt mazāks par rezervēto skaitu.")
        c.execute(
            "UPDATE products SET kind=?,brand=?,model=?,diameter=?,cents=?,stock=?,visible=? WHERE id=?",
            (*common, pid),
        )
    else:
        pid = c.execute(
            "INSERT INTO products(kind,brand,model,diameter,cents,stock,visible) VALUES(?,?,?,?,?,?,?)",
            common,
        ).lastrowid
    if kind == "riepas":
        if f.get("season") not in SEASONS:
            raise Invalid("Izvēlieties sezonu.")
        c.execute(
            "INSERT OR REPLACE INTO tires VALUES(?,?,?,?,?,?)",
            (
                pid,
                number(f.get("width"), 100, 400),
                number(f.get("profile"), 20, 95),
                f["season"],
                number(f.get("load_index"), 50, 180),
                clean(f.get("speed"), 2),
            ),
        )
    else:
        c.execute(
            "INSERT OR REPLACE INTO rims VALUES(?,?,?,?,?,?)",
            (
                pid,
                amount(f.get("rim_width"), 10) / 10,
                clean(f.get("pcd"), 12).replace("×", "x"),
                number(f.get("et"), -100, 150),
                amount(f.get("dia"), 10) / 10,
                clean(f.get("material")),
            ),
        )

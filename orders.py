import time
from db import one, rows
from booking import phone
from catalog import goods, number, Invalid

ORDER = {
    "reserved": "Rezervēts",
    "sold": "Pārdots",
    "cancelled": "Atcelts",
    "expired": "Termiņš beidzies",
}


def reserve(c, cart, contact, sell=False, appointment=None):
    if not cart:
        raise Invalid("Grozs ir tukšs.")
    stock = {p["id"]: p for p in goods(c, admin=sell)}
    now = int(time.time())
    rid = c.execute(
        "INSERT INTO reservations(phone,created,expires,status,appointment_id) VALUES(?,?,?,'reserved',?)",
        (phone(contact), now, now + 86400, appointment),
    ).lastrowid
    total = 0
    for key, v in cart.items():
        pid = number(key)
        qty = number(v, 1, 100)
        p = stock.get(pid)
        if not p or qty > p["available"]:
            raise Invalid("Nepietiekams preču daudzums. Pārbaudiet grozu.")
        total += qty * p["cents"]
        c.execute(
            "INSERT INTO reservation_items VALUES(?,?,?,?)", (rid, pid, qty, p["cents"])
        )
    if sell:
        finish(c, rid, "sold")
    return rid, total


def finish(c, rid, state):
    if state not in ("sold", "cancelled") or not one(
        c,
        "SELECT id FROM reservations WHERE id=? AND status='reserved' AND expires>?",
        rid,
        int(time.time()),
    ):
        raise Invalid("Rezervācija vairs nav aktīva.")
    if state == "sold":
        for item in rows(
            c, "SELECT * FROM reservation_items WHERE reservation_id=?", rid
        ):
            c.execute(
                "UPDATE products SET stock=stock-? WHERE id=?",
                (item["qty"], item["product_id"]),
            )
    c.execute("UPDATE reservations SET status=? WHERE id=?", (state, rid))


def orders(c):
    data = rows(
        c,
        """SELECT b.*,CASE WHEN b.status='reserved' AND b.expires<=? THEN 'expired' ELSE b.status END AS state,
        sum(i.qty*i.cents) AS total,group_concat(p.brand || ' ' || p.model || ' (#' || p.id || ') × ' || i.qty, ', ') AS items
        FROM reservations b JOIN reservation_items i ON b.id=i.reservation_id JOIN products p ON p.id=i.product_id
        GROUP BY b.id ORDER BY b.id DESC""",
        int(time.time()),
    )
    return data

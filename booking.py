import re
from datetime import date, datetime, timedelta
from catalog import Invalid, clean, number
from seed import RIGA
from db import one, rows

HOURS = range(9, 18)
STATUS = {
    "confirmed": "Apstiprināts",
    "completed": "Pabeigts",
    "cancelled": "Atcelts",
    "no_show": "Neieradās",
}


def phone(raw):
    s = re.sub(r"[ -]", "", raw or "")
    if not re.fullmatch(r"(?:\+371)?[2-9][0-9]{7}", s):
        raise Invalid(
            "Nederīgs tālruņa numurs. Ievadiet 8 ciparus, pēc izvēles ar +371."
        )
    return s[-8:]


def clock():
    return datetime.now(RIGA)


def parse_day(raw):
    try:
        return date.fromisoformat(raw)
    except (ValueError, TypeError):
        raise Invalid("Norādiet datumu formātā GGGG-MM-DD.")


def slots(c, day, ignore=0):
    d = parse_day(day)
    now = clock()
    if d.weekday() > 4:
        return {}
    busy = {
        r["hour"]
        for r in rows(
            c,
            "SELECT hour FROM appointments WHERE day=? AND status!='cancelled' AND id!=?",
            d.isoformat(),
            ignore,
        )
    }
    blocked = {
        r["hour"]
        for r in rows(c, "SELECT hour FROM blocked_slots WHERE day=?", d.isoformat())
    }
    return {
        h: (
            "Pagājis"
            if now.replace(
                year=d.year,
                month=d.month,
                day=d.day,
                hour=h,
                minute=0,
                second=0,
                microsecond=0,
            )
            <= now
            else "Slēgts"
            if h in blocked
            else "Aizņemts"
            if h in busy
            else "Brīvs"
        )
        for h in HOURS
    }


def next_free(c):
    today = clock().date()
    for i in range(90):
        day = (today + timedelta(days=i)).isoformat()
        for hour, status in slots(c, day).items():
            if status == "Brīvs":
                return day, hour
    return today.isoformat(), None


def book(c, f, edit=0):
    day = parse_day(f.get("day")).isoformat()
    hour = number(f.get("hour"), 9, 17)
    if edit and not one(
        c, "SELECT id FROM appointments WHERE id=? AND status='confirmed'", edit
    ):
        raise Invalid("Pierakstu vairs nevar mainīt.")
    state = slots(c, day, edit).get(hour)
    if state is None or state == "Slēgts":
        raise Invalid("Šajā laikā serviss ir slēgts.")
    if state == "Pagājis":
        raise Invalid("Nevar izvēlēties pagājušu laiku.")
    if state != "Brīvs":
        raise Invalid("Izvēlētais laiks jau ir aizņemts.")
    sid = number(f.get("service"))
    if not one(c, "SELECT id FROM services WHERE id=?", sid):
        raise Invalid("Izvēlieties pakalpojumu.")
    values = (
        day,
        hour,
        sid,
        phone(f.get("phone")),
        clean(f.get("name"), 60, False),
        clean(f.get("car"), 80, False),
        clean(f.get("note"), 250, False),
    )
    if edit:
        c.execute(
            "UPDATE appointments SET day=?,hour=?,service_id=?,phone=?,name=?,car=?,note=? WHERE id=?",
            (*values, edit),
        )
        return edit
    return c.execute(
        "INSERT INTO appointments(day,hour,service_id,phone,name,car,note) VALUES(?,?,?,?,?,?,?)",
        values,
    ).lastrowid


def change(c, f):
    state = f.get("status")
    rid = number(f.get("id"))
    if (
        state not in STATUS
        or state == "confirmed"
        or not one(
            c, "SELECT id FROM appointments WHERE id=? AND status='confirmed'", rid
        )
    ):
        raise Invalid("Neatļauta statusa maiņa.")
    c.execute("UPDATE appointments SET status=? WHERE id=?", (state, rid))


def block(c, f):
    day = parse_day(f.get("day")).isoformat()
    times = HOURS if f.get("hour") == "all" else [number(f.get("hour"), 9, 17)]
    states = slots(c, day)
    for h in times:
        if f.get("mode") == "open":
            c.execute("DELETE FROM blocked_slots WHERE day=? AND hour=?", (day, h))
        elif states.get(h) == "Aizņemts":
            raise Invalid("Vispirms pārceliet vai atceliet esošo pierakstu.")
        elif states.get(h) == "Brīvs":
            c.execute("INSERT INTO blocked_slots VALUES(?,?)", (day, h))

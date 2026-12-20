import os, re, secrets
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
import pytest
from fastapi.testclient import TestClient
from main import app
from catalog import Invalid, goods
from booking import clock, book, block, slots, change
from orders import reserve, finish, orders
from assistant_tools import (
    brivie_laiki,
    meklet_riepas,
    meklet_diskus,
    auto_izmeri,
    pakalpojumu_cenas,
)
from seed import seed
from db import database


@pytest.fixture(autouse=True)
def fresh(tmp_path, monkeypatch):
    monkeypatch.delenv("TURSO_DATABASE_URL", raising=False)
    monkeypatch.delenv("TURSO_AUTH_TOKEN", raising=False)
    monkeypatch.delenv("RENDER", raising=False)
    monkeypatch.setenv("DB_PATH", str(tmp_path / "tests.db"))
    monkeypatch.setenv("ADMIN_PASSWORD", secrets.token_urlsafe(24))
    monkeypatch.setenv("ADMIN_USER", "tester")
    seed()


def future():
    now = clock().date()
    return (now + timedelta(days=21 - now.weekday())).isoformat()


def form(**kw):
    return dict(dict(day=future(), hour=9, service=1, phone="20000000"), **kw)


def test_restart():
    with database(True) as c:
        book(c, form())
    seed()
    with database() as c:
        assert len(goods(c)) == 35
        assert slots(c, future())[9] == "Aizņemts"


@pytest.mark.parametrize(
    "bad",
    [
        dict(hour=18),
        dict(hour=8),
        dict(phone="123"),
        dict(day="2000-01-03"),
        dict(day="2030-01-05"),
        dict(day="2026-02-29"),
        dict(service=333),
    ],
)
def test_bad_input(bad):
    with pytest.raises(Invalid), database(True) as c:
        book(c, form(**bad))


def test_slots_and_mcp():
    day = future()
    assert len(brivie_laiki(day)["rezultati"]) == 9
    with database(True) as c:
        bid = book(c, form())
    assert "09:00" not in brivie_laiki(day)["rezultati"]
    with database(True) as c:
        book(c, form(hour=13), bid)
        assert slots(c, day)[9] == "Brīvs"
        change(c, dict(status="cancelled", id=bid))
        assert slots(c, day)[13] == "Brīvs"
        block(c, dict(day=day, hour="all"))
    assert not brivie_laiki(day)["rezultati"]


@pytest.mark.parametrize("job", ["booking", "order"])
def test_parallel(job):
    def attempt(_):
        try:
            with database(True) as c:
                if job == "booking":
                    book(c, form())
                else:
                    reserve(c, {"1": 8}, "20000000")
            return True
        except Invalid:
            return False

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sum(pool.map(attempt, range(2))) == 1


def test_stock():
    with database(True) as c:
        rid, total = reserve(c, {"1": 4, "22": 4}, "+371 2000 0000")
        assert total == 80600
        assert goods(c, id=1)[0]["available"] == 4
        finish(c, rid, "sold")
        p = goods(c, id=1)[0]
        assert p["stock"] == p["available"] == 4
        with pytest.raises(Invalid):
            finish(c, rid, "sold")
        rid, _ = reserve(c, {"1": 2}, "20000000")
        c.execute("UPDATE reservations SET expires=0 WHERE id=?", (rid,))
        assert goods(c, id=1)[0]["available"] == 4
        assert orders(c)[0]["state"] == "expired"
        with pytest.raises(Invalid):
            finish(c, rid, "sold")


def test_rollback():
    with pytest.raises(Invalid), database(True) as c:
        bid = book(c, form())
        reserve(c, {"1": 1, "2": 100}, "20000000", appointment=bid)
    with database() as c:
        assert slots(c, future())[9] == "Brīvs"
        assert len(orders(c)) == 5 and goods(c, id=1)[0]["available"] == 8


def test_tools():
    data = meklet_riepas(
        platums=205, profils=55, diametrs=16, sezona="ziemas", skaits=4
    )
    assert data["rezultati"][0]["kopa_eur"] == 340
    assert "phone" not in str(data)
    assert not meklet_riepas("XYZ000")["rezultati"]
    assert len(meklet_diskus(diametrs=17, pcd="5×112")["rezultati"]) == 3
    assert auto_izmeri("Volkswagen", "Golf", 2018)["rezultati"]
    assert len(pakalpojumu_cenas()["rezultati"]) == 5


def csrf(client):
    return re.search('name="csrf" value="([^"]+)', client.get("/admin").text)[1]


def test_web():
    with TestClient(app) as client:
        for path in [
            "/",
            "/riepas",
            "/diski",
            "/prece/1",
            "/izmeri?auto=1",
            "/pieraksts",
            "/pakalpojumi",
            "/grozs",
            "/admin",
        ]:
            assert client.get(path).status_code == 200
        assert client.post("/pieraksts", data=form()).status_code == 400
        token = csrf(client)
        r = client.post("/pieraksts", data=form(csrf=token, phone="12"))
        assert r.status_code == 400 and "Nederīgs" in r.text
        assert (
            client.post("/admin/cena", data=dict(csrf=token, id=1, price="5")).url.path
            == "/admin"
        )
        assert pakalpojumu_cenas()["rezultati"][0]["cena_eur"] == 30
        for pid in (1, 22):
            client.post("/grozs/pievienot", data=dict(csrf=token, id=pid, qty=4))
        r = client.post("/pieraksts", data=form(csrf=token, with_cart="on"))
        assert "806,00" in r.text and "RC-" in r.text
        assert client.post("/pieraksts", data=form(csrf=token)).status_code == 400
        login = client.post(
            "/ieiet",
            data=dict(
                csrf=token, login="tester", password=os.environ["ADMIN_PASSWORD"]
            ),
        )
        assert "Šodien" in login.text
        token = csrf(client)
        for tab in ["pieraksti", "prece?pid=1", "noliktava", "rezervacijas", "cenas"]:
            assert client.get("/admin/" + tab).status_code == 200
        client.post("/admin/cena", data=dict(csrf=token, id=1, price="42.50"))
        assert pakalpojumu_cenas()["rezultati"][0]["cena_eur"] == 42.50
        client.post(
            "/admin/prece",
            data=dict(
                csrf=token,
                kind="riepas",
                brand="DEMO",
                model="A2",
                diameter=16,
                stock=4,
                price="65",
                visible="on",
                width=205,
                profile=55,
                season="Ziemas",
                load_index=91,
                speed="V",
            ),
        )
        assert meklet_riepas("DEMO")["rezultati"]


def test_filter_zero_and_reserve_cancel():
    with database(True) as c:
        assert not goods(c, "diski", et=0)
        rid, _ = reserve(c, {"1": 4}, "20000000")
        finish(c, rid, "cancelled")
        assert goods(c, id=1)[0]["available"] == 8


@pytest.mark.parametrize(
    "env",
    [
        {"RENDER": "true"},
        {"TURSO_DATABASE_URL": "libsql://db.example.invalid"},
        {"TURSO_AUTH_TOKEN": "dummy"},
        {"TURSO_DATABASE_URL": "local.db", "TURSO_AUTH_TOKEN": "dummy"},
    ],
)
def test_no_local_fallback(monkeypatch, env):
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    with pytest.raises(RuntimeError, match="TURSO_DATABASE_URL"), database():
        pass


def test_turso_configuration(monkeypatch, tmp_path):
    # Connect through the actual libSQL driver to a disposable local file.
    import libsql

    original = libsql.connect
    url = "libsql://db.example.invalid"
    token = secrets.token_hex()
    monkeypatch.setenv("TURSO_DATABASE_URL", url)
    monkeypatch.setenv("TURSO_AUTH_TOKEN", token)

    def local_driver(*, database, auth_token, isolation_level):
        assert database == url and auth_token == token
        return original(str(tmp_path / "libsql.db"), isolation_level=isolation_level)

    monkeypatch.setattr(libsql, "connect", local_driver)
    seed()
    with database(True) as c:
        bid = book(c, form())
        rid, total = reserve(c, {"1": 4, "22": 4}, "20000000", appointment=bid)
        assert total == 80600 and rid > 0 and bid > 0
    with pytest.raises(Invalid), database(True) as c:
        book(c, form(hour=10))
        book(c, form())
    seed()
    with database() as c:
        assert slots(c, future())[9] == "Aizņemts" and slots(c, future())[10] == "Brīvs"
        assert len(goods(c)) == 35 and goods(c, id=1)[0]["available"] == 4
    assert "09:00" not in brivie_laiki(future())["rezultati"]

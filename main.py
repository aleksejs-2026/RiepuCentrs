import os, secrets
from datetime import datetime, timedelta
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from starlette.concurrency import run_in_threadpool
from db import ROOT, database, one, rows
from catalog import Invalid, goods, services, vehicles, money, number, amount, product
from booking import clock, next_free, slots, parse_day, book, block, change, STATUS
from orders import reserve, finish, orders, ORDER
from security import setup_admin, authenticate, token, check
from seed import seed, RIGA, SEASONS
from assistant_tools import server


@asynccontextmanager
async def lifespan(app):
    seed()
    with database(True) as c:
        setup_admin(c)
    async with server.session_manager.run():
        yield


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.router.routes.extend(server.streamable_http_app().routes)
secret = os.getenv("SESSION_SECRET", "")
if os.getenv("RENDER") and len(secret) < 32:
    raise RuntimeError("Iestatiet SESSION_SECRET")
app.add_middleware(
    SessionMiddleware,
    secret_key=secret or secrets.token_hex(32),
    https_only=bool(os.getenv("RENDER")),
    same_site="lax",
    max_age=7200,
)
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
templates = Jinja2Templates(directory=ROOT / "templates")
templates.env.filters.update(
    money=money,
    lv=lambda s: parse_day(s).strftime("%d.%m.%Y"),
    local=lambda t: datetime.fromtimestamp(t, RIGA).strftime("%d.%m.%Y %H:%M"),
)
templates.env.globals.update(
    seasons=SEASONS,
    statuses=STATUS,
    order_states=ORDER,
    week=["Pr", "Ot", "Tr", "Ce", "Pk", "Se", "Sv"],
)


def page(r, name, **kw):
    return templates.TemplateResponse(
        request=r,
        name=name + ".html",
        context=dict(
            csrf=token(r.session),
            count=sum(r.session.get("cart", {}).values()),
            admin=r.session.get("admin"),
            message=r.session.pop("message", None),
            path=r.url.path,
            q=r.query_params,
            today=clock().date().isoformat(),
            **kw,
        ),
        headers={"Cache-Control": "no-store", "X-Frame-Options": "DENY"},
    )


def go(path):
    return RedirectResponse(path, status_code=303)


@app.exception_handler(Invalid)
def invalid(request: Request, exc: Invalid):
    response = page(request, "error", error=str(exc))
    response.status_code = 400
    return response


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def home(request: Request):
    with database() as c:
        day, hour = next_free(c)
        return page(request, "home", day=day, hour=hour, services=services(c))


@app.get("/pakalpojumi")
def prices(request: Request):
    with database() as c:
        return page(request, "prices", services=services(c))


@app.get("/riepas")
@app.get("/diski")
def listing(request: Request):
    kind = request.url.path[1:]
    with database() as c:
        all_products = goods(c, kind)
        fields = (
            ["brand", "width", "profile", "diameter", "season"]
            if kind == "riepas"
            else ["brand", "diameter", "pcd", "et", "dia", "rim_width", "material"]
        )
        choices = {k: sorted({p[k] for p in all_products}) for k in fields}
        filters = {
            k: v
            for k, v in request.query_params.items()
            if k in fields + ["q", "price", "qty"]
        }
        return page(
            request,
            "catalog",
            kind=kind,
            items=goods(c, kind, **filters),
            choices=choices,
        )


@app.get("/prece/{pid}")
def detail(request: Request, pid: int):
    with database() as c:
        result = goods(c, id=number(pid))
        if not result:
            raise Invalid("Prece nav atrasta.")
        return page(request, "detail", p=result[0])


@app.get("/izmeri")
def fitment(request: Request, auto: int = 0):
    with database() as c:
        cars = vehicles(c)
        car = next((v for v in cars if v["id"] == auto), None)
        items = []
        if car:
            for k, fields in [
                ("riepas", ["diameter", "width", "profile"]),
                ("diski", ["diameter", "et", "rim_width", "pcd", "dia"]),
            ]:
                items.extend(goods(c, k, qty=1, **{f: car[f] for f in fields}))
        return page(request, "cars", cars=cars, car=car, items=items)


@app.get("/pieraksts")
def booking_form(request: Request, day: str = "", edit: int = 0):
    with database() as c:
        old = None
        if edit:
            if not request.session.get("admin"):
                return go("/admin")
            old = one(
                c, "SELECT * FROM appointments WHERE id=? AND status='confirmed'", edit
            )
            if not old:
                raise Invalid("Pieraksts nav atrasts.")
        day = (
            parse_day(day).isoformat()
            if day
            else (old["day"] if old else next_free(c)[0])
        )
        days = [clock().date() + timedelta(days=i) for i in range(10)]
        return page(
            request,
            "booking",
            day=day,
            days=days,
            slots=slots(c, day, edit),
            services=services(c),
            old=old,
            edit=edit,
        )


@app.get("/grozs")
def cart(request: Request):
    with database() as c:
        cart = request.session.get("cart", {})
        products = {str(p["id"]): p for p in goods(c, admin=True)}
        items = [(products[key], v) for key, v in cart.items() if key in products]
        return page(
            request,
            "cart",
            items=items,
            total=sum(p["cents"] * qty for p, qty in items),
        )


@app.get("/apstiprinajums")
def success(request: Request):
    return page(request, "success", receipt=request.session.get("receipt", {}))


def public_action(r, action, f):
    cart = r.session.get("cart", {}).copy()
    if action == "iziet":
        r.session.clear()
        return go("/")
    if action == "ieiet":
        with database() as c:
            uid = authenticate(c, f)
        r.session.clear()
        r.session.update(admin=uid, cart=cart)
        return go("/admin")
    if action in ("grozs/pievienot", "grozs/mainit", "grozs/nonemt"):
        key = str(number(f.get("id")))
        if action == "grozs/nonemt":
            cart.pop(key, None)
        else:
            qty = number(f.get("qty"), 1, 100) + (
                cart.get(key, 0) if action == "grozs/pievienot" else 0
            )
            with database() as c:
                found = goods(c, id=key)
                if not found or qty > min(100, found[0]["available"]):
                    raise Invalid(
                        "Nepietiekams pieejamais daudzums vai pārsniegts 100 gab. limits."
                    )
            cart[key] = qty
        r.session["cart"] = cart
        return go("/grozs")
    if action not in ("pieraksts", "rezervet"):
        raise Invalid("Nezināma darbība.")
    sell = bool(f.get("sale") and r.session.get("admin"))
    edit = number(f["edit"]) if r.session.get("admin") and f.get("edit") else 0
    receipt = {}
    with database(True) as c:
        if action == "pieraksts":
            bid = book(c, f, edit)
            receipt.update(bid=bid, day=f["day"], hour=int(f["hour"]))
        if action == "rezervet" or (f.get("with_cart") and not edit):
            rid, total = reserve(c, cart, f.get("phone"), sell, receipt.get("bid"))
            receipt.update(rid=rid, total=total, sold=sell)
    if "rid" in receipt:
        r.session.pop("cart", None)
    r.session["receipt"] = receipt
    return go("/apstiprinajums")


@app.post("/{action:path}")
async def submit(request: Request, action: str):
    async with request.form(max_fields=40, max_files=0) as f:
        check(request.session, f)
        if action.startswith("admin/"):
            if not request.session.get("admin"):
                return go("/admin")
            return await run_in_threadpool(admin_action, request, action[6:], f)
        return await run_in_threadpool(public_action, request, action, f)


@app.get("/admin")
@app.get("/admin/{tab}")
def administration(
    request: Request, tab: str = "parskats", day: str = "", pid: int = 0
):
    if not request.session.get("admin"):
        return page(request, "login")
    day = parse_day(day).isoformat() if day else clock().date().isoformat()
    with database() as c:
        data = {}
        if tab in ("parskats", "pieraksti"):
            data["appts"] = rows(
                c,
                "SELECT a.*,s.name AS service FROM appointments a JOIN services s ON s.id=a.service_id WHERE day=? ORDER BY hour",
                day,
            )
            data["times"] = slots(c, day)
        if tab in ("parskats", "rezervacijas"):
            data["orders"] = orders(c)
        if tab in ("parskats", "noliktava"):
            data["items"] = goods(
                c,
                admin=True,
                q=request.query_params.get("q", "") if tab == "noliktava" else "",
            )
        if tab == "prece":
            result = goods(c, admin=True, id=number(pid)) if pid else []
            data["p"] = result[0] if result else {}
            data["kind"] = data["p"].get(
                "kind", request.query_params.get("kind", "riepas")
            )
        if tab == "cenas":
            data["services"] = services(c)
        return page(request, "admin", tab=tab, day=day, **data)


def admin_action(r, act, f):
    target = "/admin"
    with database(True) as c:
        if act in ("statuss", "bloks"):
            if act == "statuss":
                change(c, f)
            else:
                block(c, f)
            target += "/pieraksti?day=" + parse_day(f.get("day")).isoformat()
        elif act == "pasutijums":
            finish(c, number(f.get("id")), f.get("state"))
            target += "/rezervacijas"
        elif act == "prece":
            product(c, f)
            target += "/noliktava"
        elif act == "cena":
            c.execute(
                "UPDATE services SET cents=? WHERE id=?",
                (amount(f.get("price")), number(f.get("id"))),
            )
            target += "/cenas"
        else:
            raise Invalid("Nezināma darbība.")
    r.session["message"] = "Izmaiņas saglabātas."
    return go(target)

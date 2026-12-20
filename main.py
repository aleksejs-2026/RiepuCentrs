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


@asynccontextmanager
async def lifespan(app):
    seed()
    with database(True) as c:
        setup_admin(c)
    yield


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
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

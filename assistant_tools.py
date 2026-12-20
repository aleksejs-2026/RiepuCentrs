"""Public read-only tools. Only public catalogue fields leave this module."""

import os
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import ToolAnnotations
from db import database
from catalog import goods, vehicles, services, number
from booking import slots

hosts = ["127.0.0.1:*", "localhost:*", "[::1]:*", "testserver"]
if os.getenv("RENDER_EXTERNAL_HOSTNAME"):
    hosts.append(os.environ["RENDER_EXTERNAL_HOSTNAME"])
server = FastMCP(
    "RiepuCentrs",
    stateless_http=True,
    json_response=True,
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=hosts,
        allowed_origins=["https://" + h for h in hosts]
        + ["http://localhost:*", "http://127.0.0.1:*"],
    ),
)
read = ToolAnnotations(
    readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False
)


def answer(items):
    return (
        {"rezultati": items}
        if items
        else {"zinojums": "Nekas nav atrasts.", "rezultati": []}
    )


@server.tool(annotations=read)
def brivie_laiki(datums: str) -> dict:
    """Lieto brīvo 60 minūšu riepu maiņas laiku meklēšanai. Datums GGGG-MM-DD, Rīgas laiks."""
    with database() as c:
        times = slots(c, datums)
    return {
        "datums": datums,
        **answer([f"{h:02d}:00" for h, s in times.items() if s == "Brīvs"]),
    }


def products(kind, n, **kw):
    n = number(n, 1, 100)
    with database() as c:
        result = goods(c, kind, qty=n, **kw)
    return answer(
        [
            dict(
                modelis=p["brand"] + " " + p["model"],
                izmers=p["size"],
                veids=p["season"] or p["material"],
                pieejami_gab=p["available"],
                cena_eur=p["cents"] / 100,
                skaits=n,
                kopa_eur=n * p["cents"] / 100,
            )
            for p in result
        ]
    )


@server.tool(annotations=read)
def meklet_riepas(
    meklejums: str = "",
    platums: int | None = None,
    profils: int | None = None,
    diametrs: int | None = None,
    sezona: str = "",
    skaits: int = 1,
    cena_lidz: float | None = None,
) -> dict:
    """Lieto jaunu riepu cenas un pieejamā skaita meklēšanai. Sezona ir Ziemas, Vasaras vai Vissezonas. Cena par gabalu EUR. Meklējumā raksti modeli vai zīmolu."""
    return products(
        "riepas",
        skaits,
        q=meklejums,
        width=platums,
        profile=profils,
        diameter=diametrs,
        season=sezona,
        price=cena_lidz,
    )


@server.tool(annotations=read)
def meklet_diskus(
    meklejums: str = "",
    diametrs: int | None = None,
    pcd: str = "",
    et: int | None = None,
    skaits: int = 1,
    cena_lidz: float | None = None,
) -> dict:
    """Lieto jaunu disku atlasei un cenu salīdzināšanai. Piemēram, diametrs 17 un pcd 5x112. Cena par gabalu EUR."""
    return products(
        "diski", skaits, q=meklejums, diameter=diametrs, pcd=pcd, et=et, price=cena_lidz
    )


@server.tool(annotations=read)
def auto_izmeri(
    marka: str = "", modelis: str = "", gads: int | None = None, modifikacija: str = ""
) -> dict:
    """Lieto auto izmēru meklēšanai mācību katalogā. Dati ir izdomāti un nav paredzēti reālai montāžai."""
    with database() as c:
        return {
            "piezime": "Tikai mācību dati.",
            **answer(
                [
                    v
                    for v in vehicles(c)
                    if marka.casefold() in v["brand"].casefold()
                    and modelis.casefold() in v["model"].casefold()
                    and (not gads or v["year"] == gads)
                    and modifikacija in v["variant"]
                ]
            ),
        }


@server.tool(annotations=read)
def pakalpojumu_cenas() -> dict:
    """Lieto, lai uzzinātu servisa cenas par četru riepu maiņu. Ilgums ir viena stunda."""
    with database() as c:
        return answer(
            [
                dict(pakalpojums=s["name"], cena_eur=s["cents"] / 100)
                for s in services(c)
            ]
        )

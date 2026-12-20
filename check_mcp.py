"""Read-only transport smoke test. python check_mcp.py https://HOST/mcp"""

import asyncio, sys
from datetime import timedelta
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from booking import clock


async def run(url):
    day = clock().date() + timedelta(days=7)
    while day.weekday() > 4:
        day += timedelta(days=1)
    args = {
        "brivie_laiki": {"datums": day.isoformat()},
        "meklet_riepas": {"platums": 205, "profils": 55, "diametrs": 16, "skaits": 4},
        "meklet_diskus": {"pcd": "5x112", "diametrs": 17},
        "auto_izmeri": {"marka": "Volkswagen", "modelis": "Golf"},
        "pakalpojumu_cenas": {},
    }
    async with streamable_http_client(url) as (reader, writer, _):
        async with ClientSession(reader, writer) as client:
            await client.initialize()
            tools = (await client.list_tools()).tools
            assert {t.name for t in tools} == set(args)
            for t in tools:
                assert t.annotations.readOnlyHint
                response = await client.call_tool(t.name, args[t.name])
                assert not response.isError, response.content
                print(t.name, response.content[0].text[:150])
            missing = await client.call_tool("meklet_riepas", {"meklejums": "XYZ000"})
            assert "Nekas nav atrasts" in missing.content[0].text


if __name__ == "__main__":
    asyncio.run(run(sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000/mcp"))

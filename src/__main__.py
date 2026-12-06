import asyncio
import json
import os
import sys
from .engine import run_quant_mcp_lookup


async def main() -> None:
    if os.environ.get("LOCAL_CI_TEST") == "1":
        res = run_quant_mcp_lookup("What will be the highest intraday VIX and US 10-year Treasury yield?", horizon_days=15, max_markets=5)
        assert len(res["quantMonteCarlo"]) >= 1, "Yahoo Monte Carlo returned empty"
        assert len(res["quantMonteCarlo"]) >= 1 and (len(res["fredMacro"]) >= 1 or len(res["recentNews"]) >= 1), "No live macro/news feeds returned"
        print(json.dumps(res, indent=2)[:2000])
        print("CI SMOKE TEST PASSED")
        return

    from apify import Actor

    async with Actor:
        inp = await Actor.get_input() or {}
        query = str(inp.get("query") or "What will be the highest intraday VIX level next month?")
        horizon = int(inp.get("horizonTradingDays") or 20)
        max_markets = int(inp.get("maxMarkets") or 5)

        result = run_quant_mcp_lookup(query=query, horizon_days=horizon, max_markets=max_markets)
        await Actor.push_data(result)
        try:
            await Actor.charge(event_name="quant-mcp-lookup", count=1)
        except Exception:
            pass


if __name__ == "__main__":
    asyncio.run(main())

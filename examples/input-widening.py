"""A release of find_orders that gains find_orders_v2's optional sku argument breaks no client, yet accepts calls the
last release refused. The prose's point rests on the two last lines: no breaking change, and sku as the widened input.
The variant is made for this example; the book's server doesn't ship it."""
import asyncio
from datetime import date
from typing import Annotated

from lib import confirmations, contract, shop_tools

from mcp import Client
from mcp.server.mcpserver import MCPServer
from pydantic import Field

release_1 = confirmations.chapter3_tools()
old = release_1["find_orders"]


def find_orders(customer_id: shop_tools.CustomerId, status: shop_tools.Status | None = None,
                placed_since: Annotated[date | None, Field(description="Only orders placed on or after this date, "
                                                                       "YYYY-MM-DD")] = None,
                limit: Annotated[int, Field(ge=1, le=50)] = 10,
                sku: shop_tools.Sku | None = None) -> shop_tools.OrderList:     # find_orders_v2's argument, added in place
    found = old.fn(customer_id, status, placed_since, limit=50)
    return found.model_copy(update={"orders": [o for o in found.orders if sku is None or sku in o.skus][:limit]})


async def listed(server: MCPServer) -> object:
    async with Client(server) as client:                     # listing only: no tool runs, so no shop API is needed
        return next(tool for tool in (await client.list_tools()).tools if tool.name == "find_orders")


async def main() -> None:
    before = MCPServer("shop-support", tools=list(release_1.values()))
    after = MCPServer("shop-support", tools=[t for name, t in release_1.items() if name != "find_orders"])
    after.add_tool(find_orders, title=old.title, description=old.description, annotations=old.annotations)
    was, now = await listed(before), await listed(after)
    print("breaking changes:", ", ".join(contract.breaking_changes(was, now)) or "none")
    print("widened inputs:", ", ".join(contract.widened_inputs(was, now)) or "none")


asyncio.run(main())

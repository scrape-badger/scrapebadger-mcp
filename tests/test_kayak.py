"""Every Kayak tool: its path, its SDK method and arguments, and one call through the real SDK."""

import inspect
import json
from unittest.mock import AsyncMock, patch

import httpx
import pytest
from mcp.types import CallToolResult
from scrapebadger import ScrapeBadger
from scrapebadger.kayak.client import KayakClient

from scrapebadger_mcp.kayak import OPERATIONS
from scrapebadger_mcp.server import TOOL_PATHS, call_tool, list_tools


def test_every_kayak_method_has_a_tool() -> None:
    methods = {n for n, _ in inspect.getmembers(KayakClient, inspect.iscoroutinefunction)}
    assert {method for _, method, _, _ in OPERATIONS.values()} == methods
    assert len(OPERATIONS) == 12
    assert all(TOOL_PATHS[name] == path for name, (path, _, _, _) in OPERATIONS.items())


@pytest.mark.parametrize("name", OPERATIONS)
def test_arguments_and_defaults_are_the_sdk_methods(name: str) -> None:
    _, method, model, _ = OPERATIONS[name]
    params = dict(inspect.signature(getattr(KayakClient, method)).parameters)
    del params["self"]
    assert set(params) == set(model.model_fields)
    for field, info in model.model_fields.items():
        required = params[field].default is inspect.Parameter.empty
        assert info.is_required() == required, field
        if not required:
            assert info.default == params[field].default, field


async def test_call_goes_to_the_endpoint() -> None:
    seen: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={"days": [{"date": "2027-03-09", "level": "low"}]})

    client = ScrapeBadger(api_key="test")
    client._base_client._client = httpx.AsyncClient(
        transport=httpx.MockTransport(answer), base_url="https://scrapebadger.com"
    )
    with (
        patch.dict("os.environ", {"SCRAPEBADGER_API_KEY": "test"}),
        patch("scrapebadger_mcp.server._get_client", AsyncMock(return_value=client)),
    ):
        out = await call_tool("kayak_hotels_calendar", {"destination": "city:34151"})
        bad = await call_tool("kayak_flights_calendar", {"origin": "New York"})
    assert not isinstance(out, CallToolResult)
    assert json.loads(out[0].text)["days"][0]["level"] == "low"
    assert [(r.url.path, dict(r.url.params)) for r in seen] == [
        ("/v1/kayak/hotels/calendar", {"destination": "city:34151", "market": "us"})
    ]
    content = bad.content if isinstance(bad, CallToolResult) else bad
    assert json.loads(content[0].text)["error_type"] == "ValidationError"


async def test_descriptions_say_the_price() -> None:
    tools = {t.name: t for t in await list_tools() if t.name.startswith("kayak_")}
    assert set(tools) == set(OPERATIONS)
    assert all("credit" in (t.description or "") for t in tools.values())

"""Check the staged SDK boundary and every Allegro dispatch binding."""

import inspect

import pytest
from scrapebadger import ScrapeBadger

from scrapebadger_mcp.allegro import OPERATIONS
from scrapebadger_mcp.server import TOOL_PATHS


def test_catalog_matches_sdk_support() -> None:
    assert len(OPERATIONS) == 12
    for name, (path, _, _, _) in OPERATIONS.items():
        if hasattr(ScrapeBadger, "allegro"):
            assert TOOL_PATHS[name] == path
        else:
            assert name not in TOOL_PATHS


@pytest.mark.skipif(not hasattr(ScrapeBadger, "allegro"), reason="requires Allegro SDK")
def test_allegro_tool_signatures() -> None:
    from scrapebadger.allegro.client import AllegroClient

    for _, method, model, _ in OPERATIONS.values():
        params = inspect.signature(getattr(AllegroClient, method)).parameters
        assert set(params) - {"self"} == set(model.model_fields)

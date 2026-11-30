"""search_twitter_community_tweets: GET /v1/twitter/communities/search_tweets (SCR-756)."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any
from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError
from scrapebadger.twitter import CommunitySearchTweetType, CommunityTweet

from scrapebadger_mcp.server import TOOL_PATHS, SearchCommunityTweetsArgs, list_tools
from tests.test_dedicated_tools import dispatched

TOOL = "search_twitter_community_tweets"


def _client(tweets: list[CommunityTweet]) -> tuple[Any, list[SimpleNamespace]]:
    calls: list[SimpleNamespace] = []

    async def search_all(query: str, **kwargs: Any) -> Any:
        calls.append(SimpleNamespace(query=query, **kwargs))
        for tweet in tweets:
            yield tweet

    client = MagicMock()
    client.twitter.communities.search_tweets_across_communities_all = search_all
    return client, calls


def test_the_path_is_the_api_operation() -> None:
    assert TOOL_PATHS[TOOL] == "/v1/twitter/communities/search_tweets"
    assert TOOL_PATHS["search_twitter_communities"] == "/v1/twitter/communities/search"


async def test_the_tool_is_listed_with_its_arguments() -> None:
    tool = next(t for t in await list_tools() if t.name == TOOL)
    assert "community_id and community_name" in (tool.description or "")
    schema = tool.inputSchema
    assert schema["required"] == ["query"]
    assert schema["properties"]["tweet_type"]["enum"] == ["Top", "Latest"]
    assert schema["properties"]["tweet_type"]["default"] == "Top"


async def test_each_tweet_keeps_its_community() -> None:
    client, calls = _client(
        [
            CommunityTweet(id="1", text="hello", community_id="100", community_name="Python"),
            CommunityTweet(id="2", text="no community"),
        ]
    )

    result = await dispatched(TOOL, {"query": "python"}, client)

    assert result["count"] == 2
    first, second = result["tweets"]
    assert (first["id"], first["community_id"], first["community_name"]) == ("1", "100", "Python")
    assert (second["community_id"], second["community_name"]) == (None, None)
    # The Top tab and 20 tweets unless the caller says otherwise.
    assert calls == [
        SimpleNamespace(query="python", tweet_type=CommunitySearchTweetType.TOP, max_items=20)
    ]


async def test_the_latest_tab_and_the_limit_reach_the_sdk() -> None:
    client, calls = _client([])

    result = await dispatched(
        TOOL, {"query": "web 3", "tweet_type": "Latest", "max_results": 50}, client
    )

    assert result == {"tweets": [], "count": 0}
    assert calls == [
        SimpleNamespace(query="web 3", tweet_type=CommunitySearchTweetType.LATEST, max_items=50)
    ]


@pytest.mark.parametrize(
    "arguments",
    [{"query": "x", "tweet_type": "Media"}, {"query": "x", "max_results": 0}, {}],
)
def test_arguments_outside_the_api_are_refused(arguments: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        SearchCommunityTweetsArgs(**arguments)

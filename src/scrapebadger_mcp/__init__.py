"""ScrapeBadger MCP Server.

Model Context Protocol (MCP) server for ScrapeBadger, enabling AI agents
like Claude, ChatGPT, and Cursor to access Twitter/X data, Google Search and AI Mode,
LinkedIn profiles, Grok answers, public Facebook Marketplace listings, Yelp business
search, GitHub repository detail, AutoScout24 listing detail, Allegro, and Kayak flights,
hotels and rental cars.

Example:
    Configure in Claude Desktop's config:

    ```json
    {
        "mcpServers": {
            "scrapebadger": {
                "command": "uvx",
                "args": ["scrapebadger-mcp"],
                "env": {
                    "SCRAPEBADGER_API_KEY": "sb_live_your_key_here"
                }
            }
        }
    }
    ```
"""

from scrapebadger_mcp.server import main, serve

__version__ = "0.16.0"

__all__ = ["__version__", "main", "serve"]

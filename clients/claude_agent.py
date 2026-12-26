"""The MCP connector of the Claude API with the eBay sold prices server (after the example in the Claude docs).

pip install anthropic, then set ANTHROPIC_API_KEY and BARCODES_TOKEN.
"""
import os

import anthropic

reply = anthropic.Anthropic().beta.messages.create(
    model="claude-sonnet-5-6",
    max_tokens=1000,
    betas=["mcp-client-2025-11-20"],
    mcp_servers=[{
        "type": "url",
        "name": "ebay-sold-prices",
        "url": "https://barcodes.gg/mcp",
        "authorization_token": os.environ["BARCODES_TOKEN"],
    }],
    tools=[{"type": "mcp_toolset", "mcp_server_name": "ebay-sold-prices"}],
    messages=[{"role": "user", "content": "What did a used Dyson V11 sell for on ebay.co.uk in the last 90 days, from 80 pounds?"}],
)
print("".join(block.text for block in reply.content if block.type == "text"))

# eBay sold prices MCP server for Claude, ChatGPT, Codex, Cursor and VS Code

## Short answer

To ask an AI assistant for eBay sold prices, connect it to the remote MCP server `https://barcodes.gg/mcp` with an API token.
The tool `lookup_sold_prices` searches eBay at the time of the question. It returns the median price, the units sold, the sell-through rate and up to 200 sold listings.

- No eBay developer account. Use one HTTPS address (Streamable HTTP) without an installation, or the npm package for a client that starts local servers.
- 16 eBay sites, and sales of up to 3 years back.
- One answered search costs one API call. When eBay does not answer, the search costs nothing.
- A new account has 250 test calls for 7 days, without a payment method. After that, plans start at [€19 a month](https://barcodes.gg/pricing).

We run this server at [Barcodes.gg](https://barcodes.gg/ebay-mcp-server), and this repository is ours. It is not a product of eBay.

## Connect it

Make an account on [barcodes.gg](https://barcodes.gg/pricing), then make an API token with the ability "Resale Prices". Replace `YOUR_TOKEN` below.

**Claude Code**

```sh
claude mcp add --transport http ebay-sold-prices https://barcodes.gg/mcp --header "Authorization: Bearer YOUR_TOKEN"
```

**A client that starts local servers** (npm package [@barcodesgg/ebay-sold-prices-mcp](https://www.npmjs.com/package/@barcodesgg/ebay-sold-prices-mcp), Node.js 18.17 or later):

```json
{
  "mcpServers": {
    "ebay-sold-prices": {
      "command": "npx",
      "args": ["-y", "@barcodesgg/ebay-sold-prices-mcp"],
      "env": { "BARCODES_API_TOKEN": "YOUR_TOKEN" }
    }
  }
}
```

**Cursor**: copy [clients/cursor.mcp.json](clients/cursor.mcp.json) to `~/.cursor/mcp.json`.

**VS Code**: copy [clients/vscode.mcp.json](clients/vscode.mcp.json) to `.vscode/mcp.json`.

**Codex**: add [clients/codex.config.toml](clients/codex.config.toml) to `~/.codex/config.toml` and set `BARCODES_TOKEN`.

**Gemini CLI**: add [clients/gemini.settings.json](clients/gemini.settings.json) to `~/.gemini/settings.json`.

**Your own agent**: [clients/claude_agent.py](clients/claude_agent.py) uses the MCP connector of the Claude API.

The Barcodes.gg connector in the Claude and ChatGPT directories works without a token. It has the free barcode tools only, not the eBay search.

## Questions and real answers

We ran these searches on 26 December 2026. The table shows what the assistant gets from the tool.

| Question | Median | Units sold | Sell-through |
|---|---|---|---|
| What did a used Dyson V11 sell for on ebay.co.uk in 90 days, from £80? | £124.94 | 224 | 66% |
| What is the median price of LEGO 75192, new, on ebay.de, from €400? | €681.61 | 146 | 61% |
| Charizard ex 199/165 in PSA 10, last 90 days? | $1,155.00 | 375 | 51% |
| The same card, last 30 days? | $1,075.00 | 122 | 53% |
| DD1391-100 in US 10, new. What did it sell for, and how many did not sell? | $62.77 | 39 | 23% (109 listings did not sell) |

Sell-through is the sold listings divided by the sold and the unsold listings.

More questions that the assistant can answer with this tool:

- "Which sold for more on eBay in 2025, the iPhone 15 Pro 128GB or 256GB? Used only."
- "Show the ten highest auction prices for a Rolex Submariner 16610 in the last year."
- "Read my stock list and write the eBay median next to each item."

## The tool

`lookup_sold_prices` is read-only. The assistant fills in these fields from your question:

| Field | Values |
|---|---|
| `q`, `barcode` or `style_code` | One of the three. `-word` in `q` leaves a word out |
| `size` | A shoe size: `US 10`, `EU 42.5` |
| `site` | `com`, `co.uk`, `de`, `fr`, `it`, `es`, `ca`, `com.au`, `at`, `ch`, `ie`, `nl`, `pl`, `be-fr`, `be-nl`, `com.my` or `all` |
| `condition` | `new`, `new_with_defects`, `refurbished`, `used`, `parts` |
| `buying_format` | `auction`, `fixed_price`, `best_offer` |
| `min_price`, `max_price` | In the currency of the site |
| `days`, or `sold_after` and `sold_before` | 1 to 1095 days. The default is 90 |
| `seller_country`, `buyer_country`, `aspects`, `category` | Filters of eBay |
| `sort`, `count`, `page` | Newest first, 10 to 200 listings on a page |

The summary of the Dyson search:

```json
"summary": {
  "currency": "GBP", "median": 124.94, "average": 131.5, "min": 80.12, "max": 298.23,
  "average_shipping": 5.95, "sales_used": 214, "unmatched_removed": 3,
  "units_sold": 224, "listings_sold": 210, "listings_unsold": 108, "sell_through": 0.6604
}
```

After the summary come the listings: title, price, shipping, units, time of the last sale, auction or fixed price, bids, image and eBay link.

## Test it without an AI client

[ask.py](ask.py) sends the same MCP call from a terminal. It needs Python and no packages.

```sh
python ask.py --tools
export BARCODES_TOKEN=...
python ask.py "dyson v11" site=co.uk condition=used min_price=80
```

```text
Median 124.94 GBP, average 131.5, from 214 sales
Units sold 224, sold listings 210, unsold listings 108, sell-through 66%
```

Without a token, `--tools` shows three free barcode tools. With a token of the prices ability, it shows nine tools.

## Get a good median

- A phone search also finds cases. The server uses the category that eBay suggests and removes titles that miss a word of the search.
- Spare parts can be in the same category as the product. Give a lowest price: "from 80 pounds".
- One card, set or shoe has many versions. Put the number, the grade or the style code in the question.
- Look at `sales_used`. A median of four sales is a weak price.

## Limits

- 200 sold searches a day for each account, and 60 MCP calls a minute.
- The server reads sold prices. It does not see your eBay account, and it does not make, change or show active listings.
- This server is hosted. The repository holds the client files, the test client and the npm package (a local entry to the hosted server), not the source of the server.

## Which eBay MCP server do you need?

| Job | Server |
|---|---|
| Know what an item sold for | This one, or another server for sold data |
| Manage your own eBay listings and orders | A server that signs in with your seller account through the eBay developer APIs |
| Search active offers | A server for the eBay Browse API |

## Related

- [ebay-sold-prices-api](https://github.com/disable-0001/ebay-sold-prices-api): the same search over REST, for Python, Node.js and CSV lists.
- [ebay-price-history-api](https://github.com/disable-0001/ebay-price-history-api): sold prices per month, quarter or year for the last 3 years, with a chart.
- [barcodes-gg-mcp](https://github.com/disable-0001/barcodes-gg-mcp): all tools of the server, with barcodes, style codes and sneaker prices per size.
- [eBay sold listings API](https://barcodes.gg/ebay-sold-listings-api) and its [documentation](https://barcodes.gg/guide/docs/api-instructions/sold-search/).

MIT license.

# eBay sold prices MCP server

This MCP server lets Claude, Cursor, Codex, VS Code or another AI client read what an item really sold for on eBay.
Ask "What did a used Dyson V11 sell for on ebay.co.uk in the last 90 days?" and the client gets the median price, the units sold, the sell-through rate and up to 200 sold listings.

- 16 eBay sites, and sales of up to 3 years back.
- No eBay developer account and no eBay login. You need a Barcodes.gg API token.
- A new account has 250 test calls for 7 days, without a payment method. After that, plans start at [€19 a month](https://barcodes.gg/pricing). One answered search costs one call. When eBay does not answer, it costs nothing.
- No dependencies. Node.js 18.17 or later.

We make this package at [Barcodes.gg](https://barcodes.gg/ebay-mcp-server). It is not a product of eBay.

## Install

Make an account on [barcodes.gg](https://barcodes.gg/pricing) and an API token with the ability "Resale Prices". Put it in `BARCODES_API_TOKEN`.

**Claude Code**

```sh
claude mcp add ebay-sold-prices --env BARCODES_API_TOKEN=YOUR_TOKEN -- npx -y @barcodesgg/ebay-sold-prices-mcp
```

**Claude Desktop** (`claude_desktop_config.json`) and **Cursor** (`~/.cursor/mcp.json`)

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

**VS Code** (`.vscode/mcp.json`)

```json
{
  "servers": {
    "ebay-sold-prices": {
      "command": "npx",
      "args": ["-y", "@barcodesgg/ebay-sold-prices-mcp"],
      "env": { "BARCODES_API_TOKEN": "YOUR_TOKEN" }
    }
  }
}
```

On Windows, some clients need `"command": "cmd"` and `"args": ["/c", "npx", "-y", "@barcodesgg/ebay-sold-prices-mcp"]`.

A client that supports remote servers needs no package. Use the address `https://barcodes.gg/mcp` with the header `Authorization: Bearer YOUR_TOKEN`.

## Questions and real answers

We ran these searches on 26 December 2026.

| Question | Median | Units sold | Sell-through |
|---|---|---|---|
| What did a used Dyson V11 sell for on ebay.co.uk in 90 days, from £80? | £124.94 | 224 | 66% |
| What is the median price of LEGO 75192, new, on ebay.de, from €400? | €681.61 | 146 | 61% |
| Charizard ex 199/165 in PSA 10, last 90 days? | $1,155.00 | 375 | 51% |
| DD1391-100 in US 10, new. What did it sell for, and how many did not sell? | $62.77 | 39 | 23% (109 listings did not sell) |

Sell-through is the sold listings divided by the sold and the unsold listings.

## The tool

`lookup_sold_prices` is read-only. The client fills in the fields from your question.

| Field | Values |
|---|---|
| `q`, `barcode` or `style_code` | One of the three. `-word` in `q` leaves a word out |
| `size` | A shoe size: `US 10`, `EU 42.5` |
| `site` | `com`, `co.uk`, `de`, `fr`, `it`, `es`, `ca`, `com.au`, `at`, `ch`, `ie`, `nl`, `pl`, `be-fr`, `be-nl`, `com.my` or `all` |
| `condition` | `new`, `new_with_defects`, `refurbished`, `used`, `parts` |
| `buying_format` | `auction`, `fixed_price`, `best_offer` |
| `min_price`, `max_price` | In the currency of the site |
| `days`, or `sold_after` and `sold_before` | 1 to 1095 days. The default is 90 |
| `sort`, `count`, `page` | Newest first, 10 to 200 listings on a page |

The start of the answer to the Dyson question:

```json
{
  "currency": "GBP", "median": 124.94, "average": 131.5, "min": 80.12, "max": 298.23,
  "sales_used": 214, "units_sold": 224, "listings_sold": 210, "listings_unsold": 108, "sell_through": 0.6604
}
```

## Is there an official eBay API for sold prices?

Not one that everybody can use. We read the eBay pages on 24 December 2026:

| eBay API | Sold items | Who can use it |
|---|---|---|
| Marketplace Insights API | Yes, 90 days | Developers that eBay approves |
| Finding API (`findCompletedItems`) | It did | Nobody. eBay closed it in February 2025 |
| Browse API | No, active listings only | Developers with an eBay account |

Sources and other services: [eBay Marketplace Insights API alternative](https://barcodes.gg/compare/ebay-marketplace-insights-api-alternative) and [7 sold listings APIs compared](https://barcodes.gg/compare/best-ebay-sold-listings-api).

## Limits

- 200 sold searches a day for each account. This server is not made for bulk exports.
- A median of few sales is a weak price. Look at `sales_used`.
- Spare parts can be in the category of the product. Give a lowest price: "from 80 pounds".
- The server does not see your eBay account and does not make or change listings.
- This package is a small local entry (one file) to the hosted server at `https://barcodes.gg/mcp`. It sends your search and your token to that address and to no other place.

## Related

- [@barcodesgg/barcode-lookup-mcp](https://www.npmjs.com/package/@barcodesgg/barcode-lookup-mcp): barcode and style-code lookup, free tools without an account.
- [eBay sold listings API](https://barcodes.gg/ebay-sold-listings-api): the same search over REST.
- [Source and client files](https://github.com/disable-0001/ebay-sold-prices-mcp-server)

MIT license.

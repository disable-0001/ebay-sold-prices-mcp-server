"""Call the tool lookup_sold_prices of https://barcodes.gg/mcp from a terminal, without an AI client.

Use it to test your token, or to see the exact answer that Claude, Cursor or ChatGPT gets.

    export BARCODES_TOKEN=...
    python ask.py "dyson v11" site=co.uk condition=used min_price=80
    python ask.py style_code=DD1391-100 size="US 10" condition=new --json
    python ask.py --tools          (no token: lists the tools that the server shows)

Python 3.8 or later, no packages.
"""
import json
import os
import sys
import urllib.error
import urllib.request

URL = "https://barcodes.gg/mcp"
NUMBERS = {"min_price": float, "max_price": float, "days": int, "count": int, "page": int}


def arguments(words):
    """Turn ["dyson v11", "site=co.uk", "min_price=80"] into the arguments of the tool."""
    out = {}
    for word in words:
        key, sep, value = word.partition("=")
        if not sep:
            out["q"] = word
        elif key == "raw":
            out[key] = value.lower() == "true"
        else:
            out[key] = NUMBERS.get(key, str)(value)
    if sum(k in out for k in ("q", "barcode", "style_code")) != 1:
        raise SystemExit("Give exactly one search: a keyword, barcode=... or style_code=...")
    return out


def rpc(method, params, token=""):
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": "ebay-sold-prices-mcp-server/1",
    }
    if token:
        headers["Authorization"] = "Bearer " + token
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(URL, body, headers), timeout=90) as answer:
            data = json.loads(answer.read())
    except urllib.error.HTTPError as error:
        raise SystemExit("HTTP %s: %s" % (error.code, error.read().decode("utf-8", "replace")[:300]))
    if "error" in data:
        raise SystemExit("Error: " + data["error"]["message"])
    return data["result"]


def table(result):
    s = result["summary"]
    rate = s.get("sell_through")
    lines = [
        "Median %s %s, average %s, from %s sales" % (s["median"], s["currency"], s["average"], s["sales_used"]),
        "Units sold %s, sold listings %s, unsold listings %s, sell-through %s"
        % (s["units_sold"], s["listings_sold"], s["listings_unsold"], "-" if rate is None else "%.0f%%" % (rate * 100)),
    ]
    return "\n".join(lines)


def main(words):
    sys.stdout.reconfigure(encoding="utf-8")
    token = os.environ.get("BARCODES_TOKEN", "")
    if words == ["--tools"]:
        for tool in rpc("tools/list", {}, token)["tools"]:
            print(tool["name"])
        return
    as_json = "--json" in words
    args = arguments([w for w in words if w != "--json"])
    if not token:
        raise SystemExit("Set BARCODES_TOKEN. The tool lookup_sold_prices needs an API token.")
    answer = rpc("tools/call", {"name": "lookup_sold_prices", "arguments": args}, token)
    if answer.get("isError"):
        raise SystemExit(answer["content"][0]["text"])
    result = answer.get("structuredContent") or json.loads(answer["content"][0]["text"])
    print(json.dumps(result, indent=2, ensure_ascii=False) if as_json else table(result))


if __name__ == "__main__":
    main(sys.argv[1:] or ["--tools"])

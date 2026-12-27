#!/usr/bin/env node
// Local (stdio) entry to the hosted MCP server https://barcodes.gg/mcp. One JSON-RPC message per line in, one per line out.
// This entry shows one tool of that server: lookup_sold_prices. A search needs BARCODES_API_TOKEN.
import { createInterface } from "node:readline";
import { readFileSync } from "node:fs";

const { name, version } = JSON.parse(readFileSync(new URL("./package.json", import.meta.url), "utf8"));
const endpoint = "https://barcodes.gg/mcp";
const token = process.env.BARCODES_API_TOKEN?.trim();
const tool = "lookup_sold_prices";
let protocol;

const send = (message) => process.stdout.write(JSON.stringify(message) + "\n");

async function forward(message) {
  const response = await fetch(endpoint, {
    method: "POST",
    headers: {
      "content-type": "application/json",
      accept: "application/json, text/event-stream",
      "user-agent": `${name}/${version}`,
      ...(protocol && { "mcp-protocol-version": protocol }),
      ...(token && { authorization: `Bearer ${token}` }),
    },
    body: JSON.stringify(message),
    signal: AbortSignal.timeout(90_000),
  });
  const text = await response.text();
  if (message.id === undefined) return; // a notification has no answer
  let answer;
  try {
    answer = JSON.parse(text);
  } catch {
    throw new Error(`${endpoint} answered HTTP ${response.status}`);
  }
  if (message.method === "initialize") protocol = answer.result?.protocolVersion;
  if (message.method === "initialize" && answer.result) {
    answer.result.serverInfo = { name: "ebay-sold-prices", title: "eBay sold prices (Barcodes.gg)", version };
    answer.result.instructions = "Searches eBay sold listings live: median price, units sold, sell-through rate and the sold listings.";
  }
  if (message.method === "tools/list" && answer.result) {
    const found = answer.result.tools.filter((t) => t.name === tool);
    // The server lists the tool only for a token with the ability "Resale Prices". Show the saved copy, so that a client can see it.
    answer.result.tools = found.length ? found : [JSON.parse(readFileSync(new URL("./tool.json", import.meta.url), "utf8"))];
  }
  send(answer);
}

for await (const line of createInterface({ input: process.stdin })) {
  if (!line.trim()) continue;
  let message;
  try {
    message = JSON.parse(line);
  } catch {
    send({ jsonrpc: "2.0", id: null, error: { code: -32700, message: "Parse error" } });
    continue;
  }
  const job = forward(message).catch((error) => {
    if (message.id !== undefined) send({ jsonrpc: "2.0", id: message.id, error: { code: -32603, message: error.message } });
  });
  if (message.method === "initialize") await job; // later calls need the protocol version
}

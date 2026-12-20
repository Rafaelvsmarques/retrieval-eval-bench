import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const html = readFileSync(new URL("../web/index.html", import.meta.url), "utf8");
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];

function element() {
  return {
    value: "", textContent: "",
    addEventListener(name, listener) { this["on" + name] = listener; },
    replaceChildren() {}, append() {}
  };
}

const report = k => ({ query_count: 2, k,
  baseline: { precision: 0, recall: 0, mrr: 0 },
  candidate: { precision: 1, recall: 1, mrr: 1 },
  delta: { precision: 1, recall: 1, mrr: 1 },
  citation_metrics: {}, queries: []
});
const response = data => ({ ok: true, json: async () => data });

test("resposta antiga não sobrescreve a avaliação mais recente", async () => {
  const nodes = new Map();
  const document = {
    getElementById(id) {
      if (!nodes.has(id)) nodes.set(id, element());
      return nodes.get(id);
    },
    createElement: element
  };
  let resolveFirst;
  const pending = new Promise(resolve => { resolveFirst = resolve; });
  let count = 0;
  const fetch = async () => ++count === 1 ? pending : response(report(2));
  vm.runInNewContext(script, { document, fetch });
  const el = document.getElementById;
  const event = { preventDefault() {} };
  el("k").value = "1";
  const first = el("form").onsubmit(event);
  el("k").value = "2";
  await el("form").onsubmit(event);
  resolveFirst(response(report(1)));
  await first;
  assert.equal(el("headline").textContent, "2 consultas avaliadas · k=2");
});

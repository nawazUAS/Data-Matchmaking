// SVG-Graph einer Kombination: Datensätze (blau), Identifikatoren (grün), Mapping-Kanten (gestrichelt).
import { h, s } from "./dom.js";

const COL_W = 170;
const ROW_H = 64;
const PAD_X = 20;
const PAD_Y = 24;
const NODE_H = 34;

function nodeWidth(node) {
  const base = node.kind === "dataset" ? 26 : 22;
  return Math.max(node.kind === "dataset" ? 96 : 64, node.label.length * 8 + base);
}

// Schichtung per BFS ab einem „Randknoten“ (Datensatz mit geringstem Grad), damit Ketten von links nach rechts lesbar sind.
function layout(graph) {
  const adj = new Map(graph.nodes.map((n) => [n.id, new Set()]));
  for (const e of graph.edges) {
    adj.get(e.source)?.add(e.target);
    adj.get(e.target)?.add(e.source);
  }
  const datasets = graph.nodes.filter((n) => n.kind === "dataset");
  const root = [...datasets].sort((a, b) => adj.get(a.id).size - adj.get(b.id).size)[0] || graph.nodes[0];
  const level = new Map([[root.id, 0]]);
  const queue = [root.id];
  while (queue.length) {
    const cur = queue.shift();
    for (const next of [...adj.get(cur)].sort()) {
      if (!level.has(next)) { level.set(next, level.get(cur) + 1); queue.push(next); }
    }
  }
  let extra = 0;
  for (const n of graph.nodes) if (!level.has(n.id)) level.set(n.id, extra++);
  const cols = new Map();
  for (const n of graph.nodes) {
    const l = level.get(n.id);
    if (!cols.has(l)) cols.set(l, []);
    cols.get(l).push(n);
  }
  const maxRows = Math.max(...[...cols.values()].map((c) => c.length));
  const maxCol = Math.max(...cols.keys());
  const pos = new Map();
  for (const [l, nodes] of cols) {
    nodes.forEach((n, i) => {
      const w = nodeWidth(n);
      const x = PAD_X + l * COL_W + (COL_W - 20) / 2;
      const y = PAD_Y + ((maxRows - nodes.length) / 2 + i) * ROW_H + NODE_H / 2;
      pos.set(n.id, { x, y, w });
    });
  }
  return { pos, width: PAD_X * 2 + (maxCol + 1) * COL_W - 20, height: PAD_Y * 2 + (maxRows - 1) * ROW_H + NODE_H };
}

export function renderGraph(graph, title) {
  const { pos, width, height } = layout(graph);
  const svg = s("svg", { class: "graph", viewBox: `0 0 ${width} ${height}`, role: "img",
    "aria-label": title, preserveAspectRatio: "xMidYMid meet" });
  svg.style.maxWidth = `${Math.max(width, 320)}px`;
  svg.append(s("title", {}, title));
  for (const e of graph.edges) {
    const a = pos.get(e.source), b = pos.get(e.target);
    if (!a || !b) continue;
    svg.append(s("line", { class: `g-edge g-edge--${e.kind}`, x1: a.x, y1: a.y, x2: b.x, y2: b.y }));
    if (e.kind === "mapping") {
      svg.append(s("text", { class: "g-label", x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 - 12 }, "Mapping"));
    }
  }
  for (const n of graph.nodes) {
    const p = pos.get(n.id);
    const g = s("g", { class: `g-node ${n.kind === "dataset" ? "g-ds" : "g-id"}` });
    g.append(s("rect", { x: p.x - p.w / 2, y: p.y - NODE_H / 2, width: p.w, height: NODE_H, rx: n.kind === "dataset" ? 9 : 17 }));
    g.append(s("text", { x: p.x, y: p.y }, n.label));
    svg.append(g);
  }
  return h("div", { class: "graphbox" }, svg,
    h("div", { class: "graph-legend" },
      h("span", {}, h("i", { class: "lg-ds" }), "Datensatz"),
      h("span", {}, h("i", { class: "lg-id" }), "Identifikator"),
      h("span", {}, h("i", { class: "lg-line" }), "nutzt Identifikator"),
      h("span", {}, h("i", { class: "lg-map" }), "dokumentierte Mapping-Tabelle")));
}

// DOM helpers: turn plain node trees ({tag, attrs, children, text, on}) into elements.
// Text always goes through textContent, so untrusted strings are never parsed as markup.
const SVG_NS = "http://www.w3.org/2000/svg";

export function make(n, inSvg = false) {
  if (typeof n === "string") return document.createTextNode(n);
  if (!n.tag) return document.createTextNode(n.text ?? "");
  const svgCtx = inSvg || n.tag === "svg";
  const el = svgCtx ? document.createElementNS(SVG_NS, n.tag) : document.createElement(n.tag);
  for (const [k, v] of Object.entries(n.attrs ?? {})) {
    if (v === false || v === null || v === undefined) continue;
    el.setAttribute(k, v === true ? "" : String(v));
  }
  if (n.text !== undefined && n.text !== null) el.textContent = String(n.text);
  for (const c of (n.children ?? []).flat(Infinity)) {
    if (c) el.appendChild(make(c, svgCtx));
  }
  for (const [ev, fn] of Object.entries(n.on ?? {})) el.addEventListener(ev, fn);
  return el;
}

export function mount(container, tree) {
  container.replaceChildren(make(tree));
}

export function h(tag, attrs = {}, children = [], on = undefined) {
  return { tag, attrs, children, on };
}

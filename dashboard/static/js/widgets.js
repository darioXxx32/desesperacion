// Small controls shared by the three views.
import { h } from "./dom.js";

// One choice among a few, all visible. items = [[value, text]]; ids are stable so that focus can be put back.
export function segmented(id, label, items, current, onPick) {
  return h("div", { class: "segmented", role: "group", "aria-label": label }, items.map(([value, text]) =>
    h("button", { type: "button", id: `${id}-${value}`, "aria-pressed": value === current ? "true" : "false" }, [text], {
      click: () => onPick(value),
    })));
}

// A block that stays folded until asked for. The open state lives in the view, because views are rebuilt on change.
export function fold(id, title, note, open, onToggle, children) {
  return h("details", { class: "fold", id, open }, [
    h("summary", { id: `${id}-sum` }, [title, note ? h("span", { class: "fold-note" }, [note]) : null]),
    h("div", { class: "fold-body" }, children),
  ], { toggle: (e) => onToggle(e.currentTarget.open) });
}

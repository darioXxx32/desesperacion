// Boot: server status, hash routing between the three views, and lazy view mounting.
import { T } from "./i18n.js";
import { api } from "./api.js";
import { h, mount } from "./dom.js";
import { mountLive } from "./live.js";
import { mountConfigure } from "./configure.js";
import { mountResults } from "./results.js";

const VIEWS = [
  { id: "en-vivo", label: T.navLive },
  { id: "configurar", label: T.navConfigure },
  { id: "resultados", label: T.navResults },
];

const views = {};
let options = null;

function setStatus(text, bad = false) {
  const el = document.getElementById("estado");
  el.textContent = text;
  el.classList.toggle("bad", bad);
}

function showGlobalError(show) {
  const el = document.getElementById("error-global");
  el.hidden = !show;
  if (show) {
    mount(el, h("p", {}, [T.errServer, " ", h("button", { type: "button", class: "btn" }, [T.retry], { click: () => route() })]));
  }
}

async function loadOptions() {
  try {
    options = await api.options();
    setStatus("");
    showGlobalError(false);
  } catch {
    options = null;
    setStatus(T.connLost, true);
  }
  return options !== null;
}

async function ensureViews() {
  if (!options && !(await loadOptions())) return false;
  if (!views.live) {
    views.live = mountLive(document.getElementById("vista-en-vivo"));
  }
  if (!views.configure) {
    views.configure = mountConfigure(document.getElementById("vista-configurar"), {
      options,
      navigate: (id) => {
        views.live.openRun(id);
        location.hash = "#en-vivo";
      },
    });
  }
  if (!views.results) {
    views.results = mountResults(document.getElementById("vista-resultados"), { options });
  }
  return true;
}

function route() {
  const requested = (location.hash || "#en-vivo").slice(1);
  const current = VIEWS.some((v) => v.id === requested) ? requested : "en-vivo";
  for (const v of VIEWS) {
    document.getElementById(`vista-${v.id}`).hidden = v.id !== current;
  }
  for (const a of document.querySelectorAll("[data-view]")) {
    if (a.dataset.view === current) a.setAttribute("aria-current", "page");
    else a.removeAttribute("aria-current");
  }
  ensureViews().then((ok) => {
    if (!ok) {
      showGlobalError(true);
      return;
    }
    if (current === "en-vivo") views.live.show();
    if (current === "resultados") views.results.show();
  });
}

function boot() {
  document.title = T.title;
  document.getElementById("titulo").textContent = T.h1;
  const nav = document.getElementById("nav");
  nav.setAttribute("aria-label", T.navLabel);
  mount(nav, h("ul", { class: "nav-list" }, VIEWS.map((v) => h("li", {}, [h("a", { href: `#${v.id}`, "data-view": v.id }, [v.label])]))));
  window.addEventListener("hashchange", route);
  route();
}

boot();

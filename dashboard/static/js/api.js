// Thin wrappers over the panel server (dashboard/server.py, contract section "panel server").
export class ApiError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

async function request(method, path, body) {
  const init = { method, headers: {} };
  if (body !== undefined) {
    init.headers["Content-Type"] = "application/json";
    init.body = JSON.stringify(body);
  }
  let res;
  try {
    res = await fetch(path, init);
  } catch {
    throw new ApiError(0, "unreachable");
  }
  let data = null;
  try {
    data = await res.json();
  } catch {
    data = null;
  }
  if (!res.ok) throw new ApiError(res.status, data?.error ?? `HTTP ${res.status}`);
  return data;
}

const enc = encodeURIComponent;

export const api = {
  options: () => request("GET", "/api/options"),
  hub: () => request("GET", "/api/hub"),
  runs: () => request("GET", "/api/runs"),
  run: (id) => request("GET", `/api/runs/${enc(id)}`),
  results: () => request("GET", "/api/results"),
  partition: (query) => request("GET", `/api/partition?${new URLSearchParams(query)}`),
  submit: (configs) => request("POST", "/api/runs", { configs }),
  stop: (id) => request("POST", `/api/runs/${enc(id)}/stop`, {}),
  setClient: (id, client, alive) => request("POST", `/api/runs/${enc(id)}/clients/${enc(client)}`, { alive }),
};

// Opens the run's event stream. onState gets 'open' | 'reconnecting' | 'closed'.
// The browser resends Last-Event-ID itself; the reducer ignores replayed seqs.
export function openStream(id, { onEvent, onState }) {
  const es = new EventSource(`/api/runs/${enc(id)}/stream`);
  es.onopen = () => onState("open");
  es.onmessage = (msg) => {
    let ev;
    try {
      ev = JSON.parse(msg.data);
    } catch {
      return;
    }
    onEvent(ev);
    if (ev.type === "run_finished") {
      es.close();
      onState("closed");
    }
  };
  es.onerror = () => onState(es.readyState === EventSource.CLOSED ? "closed" : "reconnecting");
  return { close: () => es.close() };
}

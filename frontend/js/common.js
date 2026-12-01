async function api(path, opts = {}) {
  const res = await fetch(path, {
    credentials: "same-origin",
    headers: { "Content-Type": "application/json", ...(opts.headers || {}) },
    ...opts,
  });
  const text = await res.text();
  let data = null;
  try { data = text ? JSON.parse(text) : null; } catch { data = { 原始: text }; }
  if (!res.ok) {
    const err = new Error((data && data.错误) || res.statusText || "请求失败");
    err.status = res.status;
    err.data = data;
    throw err;
  }
  return data;
}

async function ensureAuth() {
  try {
    await api("/api/我");
  } catch (e) {
    if (e.status === 401) location.href = "/login";
    throw e;
  }
}

function el(tag, attrs = {}, children = []) {
  const node = document.createElement(tag);
  Object.entries(attrs).forEach(([k, v]) => {
    if (k === "className") node.className = v;
    else if (k === "text") node.textContent = v;
    else if (k.startsWith("on") && typeof v === "function") node.addEventListener(k.slice(2).toLowerCase(), v);
    else node.setAttribute(k, v);
  });
  (Array.isArray(children) ? children : [children]).forEach((c) => {
    if (c == null) return;
    node.appendChild(typeof c === "string" ? document.createTextNode(c) : c);
  });
  return node;
}

function chip(状态) {
  const c = el("span", { className: "chip", text: 状态 });
  if (["已出", "合格", "启用", "待装"].includes(状态)) c.classList.add("ok");
  if (["在窑", "待检", "待处置", "琥珀"].includes(状态)) c.classList.add("warn");
  if (["旁路", "停用", "拒"].some((x) => String(状态).includes(x))) c.classList.add("bad");
  return c;
}

function table(headers, rows) {
  const t = el("table", { className: "table" });
  const thead = el("thead");
  thead.appendChild(el("tr", {}, headers.map((h) => el("th", { text: h }))));
  const tbody = el("tbody");
  rows.forEach((cols) => {
    tbody.appendChild(el("tr", {}, cols.map((c) => el("td", {}, [c]))));
  });
  t.append(thead, tbody);
  return t;
}

document.addEventListener("DOMContentLoaded", () => {
  const btn = document.getElementById("btnLogout");
  if (btn) {
    btn.addEventListener("click", async () => {
      await api("/api/注销", { method: "POST", body: "{}" });
      location.href = "/login";
    });
  }
});


window.KILN_PAGE_KEYS = ["overview","batches","curves","loads","bypass","checks","rules","fixtures"];
window.kilnPagePath = (key) => `/static/js/pages/${key}.js`;

// kiln-bug-15：峰值预检开关胶囊，真值驱动（快照单轨），五页头部同票可见
async function mountPeakswSwitch() {
  const slot = document.getElementById("peakswSwitch");
  if (!slot) return;
  try {
    const d = await api("/api/peaksw/看板");
    slot.innerHTML = "";
    const 开 = d.truth === 1;
    const dot = el("span", {
      className: "chip " + (开 ? "ok" : "warn"),
      text: 开 ? "峰值预检·开" : "峰值预检·关",
    });
    const 注 = el("span", {
      className: "peaksw-note",
      text: `读轨 ${d.active_read} · 闸与开关${d.aligned ? "同票" : "错位"}`,
    });
    slot.append(dot, 注);
    slot.dataset.truth = String(d.truth);
  } catch (e) {
    slot.append(el("span", { className: "chip bad", text: "峰值预检·读值失败" }));
  }
}
document.addEventListener("DOMContentLoaded", mountPeakswSwitch);

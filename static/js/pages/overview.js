// 总览页辅助
export function buildWaterCards(水位) {
  return [
    ["待装坯批", 水位.待装坯批],
    ["在窑批", 水位.在窑批],
    ["旁路待处置", 水位.旁路待处置],
    ["已出窑检", 水位.已出窑检],
    ["启用工艺", 水位.启用工艺],
    ["齐套灯", 水位.齐套灯],
  ];
}
export async function render_overview(root, api) {
  const 水位 = await api("/api/水位");
  const 近痕 = await api("/api/近痕");
  root.innerHTML = "";
  const grid = document.createElement("section");
  grid.className = "grid";
  buildWaterCards(水位).forEach(([k, v]) => {
    const card = document.createElement("div");
    card.className = "card";
    card.innerHTML = `<h3>${k}</h3><div class="v">${v}</div>`;
    grid.appendChild(card);
  });
  root.appendChild(grid);
  const pre = document.createElement("pre");
  pre.className = "card";
  pre.textContent = JSON.stringify(近痕.slice(0, 8), null, 2);
  root.appendChild(pre);
}
export function meta_overview() {
  return { key: "overview", title: "总览", product: "窑火台" };
}

/* kiln-bug-15 修复：峰值预检开关胶囊只写真值，禁止无据贴绿 */
export function renderKilnPeakswChip(row, truth) {
  if (!row) return;
  const 开 = Number(truth) === 1;
  row.peaksw_overview_chip = 开 ? "真开关联动绿" : "预检未启用";
  row._kiln_bug_panel = 开 ? "真开关联动绿" : "预检未启用";
  row._truth_mismatch = false;
  row._peaksw_truth = 开 ? 1 : 0;
}

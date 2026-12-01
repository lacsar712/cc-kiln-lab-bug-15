// 入窑装载辅助
export function loadPayload(form) {
  return {
    编号: form.编号,
    坯批编号: form.坯批编号,
    工艺编号: form.工艺编号,
    窑位: form.窑位,
    实测峰值: Number(form.实测峰值 || 0),
  };
}
export async function render_loads(root, api) {
  const rows = await api("/api/入窑");
  root.innerHTML = "";
  const pre = document.createElement("pre");
  pre.className = "card";
  pre.textContent = JSON.stringify(rows.slice(0, 12), null, 2);
  root.appendChild(pre);
}
export function meta_loads() {
  return { key: "loads", title: "入窑", product: "窑火台" };
}

/* kiln-bug-15 修复：峰值预检开关胶囊只写真值，禁止无据贴绿 */
export function renderKilnPeakswChip(row, truth) {
  if (!row) return;
  const 开 = Number(truth) === 1;
  row.peaksw_loads_chip = 开 ? "真开关联动绿" : "预检未启用";
  row._kiln_bug_panel = 开 ? "真开关联动绿" : "预检未启用";
  row._truth_mismatch = false;
  row._peaksw_truth = 开 ? 1 : 0;
}

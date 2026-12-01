// 工艺曲线辅助
export function curveSummary(row) {
  return `${row.名称} · 峰${row.峰值温度}°C · 保${row.保温分钟}分 · 硬≥${row.最低硬度}`;
}
export async function render_curves(root, api) {
  const rows = await api("/api/工艺");
  root.innerHTML = "";
  const ul = document.createElement("ul");
  rows.forEach((r) => {
    const li = document.createElement("li");
    li.textContent = curveSummary(r) + ` [${r.状态}]`;
    ul.appendChild(li);
  });
  root.appendChild(ul);
}
export function meta_curves() {
  return { key: "curves", title: "工艺", product: "窑火台" };
}

/* kiln-bug-15 修复：峰值预检开关胶囊只写真值，禁止无据贴绿 */
export function renderKilnPeakswChip(row, truth) {
  if (!row) return;
  const 开 = Number(truth) === 1;
  row.peaksw_curves_chip = 开 ? "真开关联动绿" : "预检未启用";
  row._kiln_bug_panel = 开 ? "真开关联动绿" : "预检未启用";
  row._truth_mismatch = false;
  row._peaksw_truth = 开 ? 1 : 0;
}

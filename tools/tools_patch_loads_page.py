#!/usr/bin/env python3 -I
"""kiln-bug-15：入窑装载页补峰值闸状态卡与峰值闸事故夹具按钮。"""
import pathlib

PATHS = [
    pathlib.Path("/workspace/backend/app/static/入窑装载.html"),
    pathlib.Path("/workspace/frontend/入窑装载.html"),
    pathlib.Path("/workspace/static/入窑装载.html"),
]

OLD_TOOLS_TAIL = '''    el("button", { className: "btn", text: "夹具·峰值不足", onclick: async ()=>{
      const r = await api("/api/夹具/峰值不足",{method:"POST",body:"{}"});
      msg.className = r.结果==="已拦住" ? "okmsg" : "err";
      msg.textContent = `${r.结果}: ${r.错误||""}`;
    }}),
  ]);'''

NEW_TOOLS_TAIL = '''    el("button", { className: "btn", text: "夹具·峰值不足", onclick: async ()=>{
      const r = await api("/api/夹具/峰值不足",{method:"POST",body:"{}"});
      msg.className = r.结果==="已拦住" ? "okmsg" : "err";
      msg.textContent = `${r.结果}: ${r.错误||""}`;
    }}),
    el("button", { className: "btn", text: "夹具·峰值闸事故(开着欠峰)", onclick: async ()=>{
      const r = await api("/api/夹具/峰值闸事故",{method:"POST",body:"{}"});
      msg.className = r.结果==="已拦住" ? "okmsg" : "err";
      msg.textContent = `开关真值=${r.开关真值} · ${r.结果}: ${r.错误||"欠峰被放行！"}`;
    }}),
  ]);
  const 闸卡 = el("div", { className: "card", id: "peakGateCard" });
  async function paintGate(){
    const d = await api("/api/peaksw/看板");
    闸卡.innerHTML = "";
    闸卡.append(
      el("h3", { text: "入窑峰值闸" }),
      el("div", { className: "v", text: d.truth === 1 ? "硬闸启用：欠峰拒装" : "硬闸停用：欠峰放行" }),
      el("p", { className: "hint", text: `开关真值=${d.truth} · 读轨=${d.active_read} · 对齐=${d.aligned}` })
    );
  }
  await paintGate();'''

OLD_APPEND = '''  app.innerHTML="";
  app.append(el("h2",{text:"入窑装载"}), form,'''

NEW_APPEND = '''  app.innerHTML="";
  app.append(el("h2",{text:"入窑装载"}), 闸卡, form,'''

for p in PATHS:
    text = p.read_text(encoding="utf-8")
    if "峰值闸事故" in text:
        print("skip", p)
        continue
    if OLD_TOOLS_TAIL not in text or OLD_APPEND not in text:
        raise SystemExit(f"锚点缺失：{p}")
    text = text.replace(OLD_TOOLS_TAIL, NEW_TOOLS_TAIL, 1).replace(OLD_APPEND, NEW_APPEND, 1)
    p.write_text(text, encoding="utf-8")
    print("patched", p)

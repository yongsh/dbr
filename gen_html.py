# -*- coding: utf-8 -*-
"""生成“正文-模板”对照 HTML 页面：左正文右规则，双向联动"""
import html
import json
import re
import time

import jieba
from sksequitur import parse

PATH = r"c:\Users\Y\CodeBuddy\rsww\大般若波罗蜜多经_P0001（简体）@putixia.txt"
OUT = r"c:\Users\Y\CodeBuddy\rsww\大般若_正文模板对照.html"

all_lines = open(PATH, encoding="utf-8-sig").read().splitlines()
vol_re = re.compile(r"^大般若波罗蜜多经（(.+)）$")
pin_re = re.compile(r"^\u3000?((初|第[一二三四五六七八九十]+)分[\u4e00-\u9fff]*品第[一二三四五六七八九十百]+)")

for w in ["般若波罗蜜多", "菩萨摩诃萨", "薄伽梵", "殑伽沙", "俱胝", "那庾多", "舍利子",
          "苾刍", "邬波索迦", "邬波斯迦", "大般若波罗蜜多经", "一切智智"]:
    jieba.add_word(w)

# ---------- 按卷组织正文 ----------
vols = []
cur = None
for l in all_lines:
    s = l.strip()
    mv = vol_re.match(s)
    if mv:
        if cur:
            vols.append(cur)
        cur = {"n": mv.group(1), "pins": [], "paras": []}
        continue
    if cur is None:
        continue
    if not s or s.startswith("[") or "putixia" in s:
        continue
    mp = pin_re.match(s)
    if mp:
        cur["pins"].append(re.sub(r"之[一二三四五六七八九十百]+$", "", mp.group(2)))
        continue
    cur["paras"].append(s)
if cur:
    vols.append(cur)
print(f"卷数 {len(vols)}，段落 {sum(len(v['paras']) for v in vols)}")

# ---------- Sequitur 归纳 ----------
tokens = [t for v in vols for p in v["paras"] for t in jieba.cut(p)]
t0 = time.time()
grammar = parse(tokens)
counts = grammar.counts()
lengths = grammar.lengths()
expansions = grammar.expansions()
print(f"规则 {len(grammar)-1:,}，归纳 {time.time()-t0:.1f}s")

CATS = [
    ("清净递推链", "#d62728", re.compile(r"清净")),
    ("增语问答体", "#ff7f0e", re.compile(r"增语")),
    ("回向体", "#2ca02c", re.compile(r"回向一切智智|无二为方便")),
    ("十方参访叙事", "#1f77b4", re.compile(r"堪忍|顶礼佛足|莲花|童男童女|致问")),
    ("相应判断独白", "#9467bd", re.compile(r"与般若波罗蜜多相应|复次舍利子")),
    ("功德施设/秘密藏", "#17becf", re.compile(r"秘密藏|施设可得|由此般若波罗蜜多")),
    ("空性无所得", "#bcbd22", re.compile(r"无所有不可得|毕竟净|无生无灭|不可施设|本性空故|皆无所有")),
    ("善根菩提修证", "#e377c2", re.compile(r"善根|无上正等菩提|波罗蜜多。是修|憍尸迦|不能修般若")),
    ("固定枚举清单", "#8c564b", re.compile(r"外空|离垢地|不虚妄性|四无所畏|四静虑|八解脱|如来应正等觉明行圆满")),
]
def classify(text):
    for name, _, pat in CATS:
        if pat.search(text):
            return name
    return "其他"

rules = []
for p in grammar:
    if p == 0:
        continue
    c = counts.get(p, 0)
    L = lengths.get(p, 0)
    if c >= 2 and L >= 4:
        text = "".join(map(str, expansions[p]))
        rules.append({"id": p, "count": c, "len": L,
                      "saved": c * (L - 1), "cat": classify(text), "text": text})
rules.sort(key=lambda r: -r["saved"])
rules = rules[:500]
print(f"页面收录模板 {len(rules)} 条")

# ---------- 生成 HTML ----------
CAT_MAP = {name: color for name, color, _ in CATS}
CAT_MAP["其他"] = "#999999"

TEMPLATE = """<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>大般若波罗蜜多经 · 正文-模板对照</title>
<style>
  * { box-sizing: border-box; }
  body { margin:0; font-family:"Microsoft YaHei","SimHei",sans-serif; height:100vh; display:flex; flex-direction:column; }
  header { padding:8px 14px; background:#2b3a4a; color:#fff; flex:0 0 auto; }
  header h1 { font-size:16px; margin:0 0 6px; }
  header .meta { font-size:12px; color:#cdd7e1; margin-bottom:6px; }
  .bar { display:flex; gap:8px; align-items:center; flex-wrap:wrap; font-size:13px; }
  select,input[type=text],button { font-size:13px; padding:4px 8px; border-radius:4px; border:1px solid #8899aa; }
  button { background:#3f6fb5; color:#fff; border:none; cursor:pointer; }
  button:hover { background:#5585cc; }
  #info { color:#ffd54f; font-size:13px; min-width:200px; }
  main { flex:1; display:flex; overflow:hidden; }
  #left { flex:1 1 50%; overflow-y:auto; padding:12px 26px; border-right:3px solid #2b3a4a; background:#fdf9ef; }
  #left h2 { font-size:18px; margin:4px 0 2px; }
  #left .pins { color:#8a6d1a; font-size:13px; margin-bottom:10px; }
  #left p { font-size:15px; line-height:1.95; text-indent:2em; margin:10px 0; cursor:text; }
  #left p:hover { background:#f5edda; }
  mark { padding:1px 0; border-radius:2px; }
  #right { flex:1 1 50%; overflow-y:auto; padding:10px 14px; background:#f4f6f8; }
  #right h2 { font-size:15px; margin:2px 0 8px; color:#2b3a4a; }
  .rule { background:#fff; border:1px solid #d8dde2; border-left:5px solid #ccc; border-radius:4px;
          padding:6px 9px; margin:7px 0; cursor:pointer; font-size:13px; }
  .rule:hover { border-color:#3f6fb5; background:#f0f6ff; }
  .rule.active { outline:2px solid #3f6fb5; }
  .rule .badge { display:inline-block; font-size:11px; color:#fff; border-radius:3px; padding:1px 6px; margin-right:6px; }
  .rule .exp { font-family:inherit; line-height:1.7; display:block; margin-top:3px; word-break:break-all; }
  .rule .exp b { background:#ffe9a8; padding:0 1px; }
  .rule .stat { color:#666; font-size:11px; margin-top:3px; display:block; }
</style>
</head>
<body>
<header>
  <h1>《大般若波罗蜜多经》正文与 Sequitur 模板对照</h1>
  <div class="meta" id="meta"></div>
  <div class="bar">
    <label>卷：<select id="volSel"></select></label>
    <button id="prevBtn">上一卷</button>
    <button id="nextBtn">下一卷</button>
    <input type="text" id="filter" placeholder="模板过滤…" size="18">
    <button id="clearBtn">清除高亮</button>
    <span id="info">提示：点右侧模板→高亮正文；点正文→反查模板</span>
  </div>
</header>
<main>
  <div id="left"><div id="content"></div></div>
  <div id="right"><h2>规则模板（按节省词元排序，点击联动）</h2><div id="ruleList"></div></div>
</main>
<script>
const DATA = __DATA__;
const RULES = __RULES__;
const CAT_COLOR = __CATS__;
const fullText = DATA.map(v => v.paras.join("")).join("");
const esc = s => s.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
const countOcc = (hay, needle) => { let n=0, i=0; while((i=hay.indexOf(needle,i))!==-1){n++;i+=needle.length;} return n; };

let curVol = 0, activeRule = null;
const volSel = document.getElementById("volSel");
DATA.forEach((v,i) => {
  const o = document.createElement("option");
  o.value = i; o.textContent = "卷" + v.n + (v.pins.length ? "（" + v.pins.join("/") + "）" : "");
  volSel.appendChild(o);
});
document.getElementById("meta").textContent =
  "全文 " + fullText.length.toLocaleString() + " 字符 · 卷数 " + DATA.length +
  " · 页面收录模板 " + RULES.length + " 条";

function renderVol() {
  const v = DATA[curVol];
  let h = "<h2>大般若波罗蜜多经（" + v.n + "）</h2>";
  if (v.pins.length) h += '<div class="pins">' + v.pins.join("　") + "</div>";
  v.paras.forEach((p,i) => { h += '<p data-i="' + i + '">' + esc(p) + "</p>"; });
  document.getElementById("content").innerHTML = h;
  document.getElementById("left").scrollTop = 0;
}
function hlRule(r) {
  const color = CAT_COLOR[r.cat] || "#999";
  const v = DATA[curVol];
  let shown = 0;
  v.paras.forEach((p,i) => {
    if (!p.includes(r.text)) return;
    const parts = p.split(r.text);
    let h = esc(parts[0]);
    for (let k=1;k<parts.length;k++) {
      shown++;
      h += '<mark style="background:' + color + '99">' + esc(r.text) + "</mark>" + esc(parts[k]);
    }
    const el = document.querySelector('#content p[data-i="'+i+'"]');
    el.innerHTML = h;
  });
  document.getElementById("info").textContent =
    "[R" + r.id + "] " + r.cat + " · 本卷可见 " + shown + " 处 · 全文 " +
    countOcc(fullText, r.text).toLocaleString() + " 处（模板" + r.len + "词×" + r.count + "次）";
}
function setActive(r) {
  activeRule = r;
  document.querySelectorAll(".rule").forEach(el => el.classList.remove("active"));
  const el = document.querySelector('.rule[data-id="'+r.id+'"]');
  if (el) { el.classList.add("active"); el.scrollIntoView({block:"center"}); }
}
function pickRule(r) { renderVol(); hlRule(r); setActive(r); }

document.getElementById("ruleList").innerHTML = RULES.map(r =>
  '<div class="rule" data-id="'+r.id+'" style="border-left-color:'+(CAT_COLOR[r.cat]||"#999")+'">' +
  '<span class="badge" style="background:'+(CAT_COLOR[r.cat]||"#999")+'">'+r.cat+"</span>" +
  "<b>[R"+r.id+"]</b>×"+r.count+"　词长"+r.len+
  '<span class="stat">节省 '+r.saved.toLocaleString()+" 词元 · 全文 "+countOcc(fullText, r.text).toLocaleString()+" 处</span>" +
  '<span class="exp">'+esc(r.text)+"</span></div>").join("");

document.getElementById("ruleList").addEventListener("click", e => {
  const el = e.target.closest(".rule"); if (!el) return;
  const r = RULES.find(x => x.id === +el.dataset.id);
  if (r) pickRule(r);
});
document.getElementById("filter").addEventListener("input", e => {
  const q = e.target.value.trim();
  document.querySelectorAll(".rule").forEach(el => {
    el.style.display = (!q || el.textContent.includes(q)) ? "" : "none";
  });
});
document.getElementById("volSel").addEventListener("change", e => {
  curVol = +e.target.value; renderVol();
  if (activeRule) hlRule(activeRule);
});
document.getElementById("prevBtn").onclick = () => { if (curVol>0){ curVol--; volSel.value=curVol; renderVol(); if (activeRule) hlRule(activeRule); } };
document.getElementById("nextBtn").onclick = () => { if (curVol<DATA.length-1){ curVol++; volSel.value=curVol; renderVol(); if (activeRule) hlRule(activeRule); } };
document.getElementById("clearBtn").onclick = () => { activeRule=null; renderVol(); document.getElementById("info").textContent="已清除高亮"; };

// 点正文反查模板：找覆盖点击位置的最长模板
document.getElementById("content").addEventListener("click", e => {
  const p = e.target.closest("p"); if (!p) return;
  const text = DATA[curVol].paras[+p.dataset.i];
  let off = 0, node = e.target;
  const range = document.caretRangeFromPoint ? document.caretRangeFromPoint(e.clientX, e.clientY) : null;
  if (range && p.contains(range.startContainer)) {
    off = range.startOffset;
    let n = range.startContainer;
    while (n && n !== p) {
      let sib = n.previousSibling;
      while (sib) { off += (sib.textContent||"").length; sib = sib.previousSibling; }
      n = n.parentNode;
    }
  }
  let best = null;
  for (const r of RULES) {
    if (r.text.length < 4 || !text.includes(r.text)) continue;
    let i = -1;
    while ((i = text.indexOf(r.text, i+1)) !== -1) {
      if (off >= i && off <= i + r.text.length) {
        if (!best || r.text.length > best.text.length) best = r;
        break;
      }
    }
  }
  if (best) { hlRule(best); setActive(best); }
  else document.getElementById("info").textContent = "点击处不在收录的 500 条模板内";
});

renderVol();
</script>
</body>
</html>
"""

data_json = json.dumps(vols, ensure_ascii=False, separators=(",", ":"))
rules_json = json.dumps(rules, ensure_ascii=False, separators=(",", ":"))
cats_json = json.dumps(CAT_MAP, ensure_ascii=False)
page = (TEMPLATE.replace("__DATA__", data_json)
                .replace("__RULES__", rules_json)
                .replace("__CATS__", cats_json))
with open(OUT, "w", encoding="utf-8") as f:
    f.write(page)
print(f"已生成 {OUT}（{len(page)/1e6:.1f} MB）")

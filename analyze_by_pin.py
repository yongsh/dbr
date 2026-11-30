# -*- coding: utf-8 -*-
"""按品切分窗口做 Sequitur 模板统计，导出 CSV/MD/图"""
import csv
import re
import time
from collections import Counter

import jieba
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sksequitur import parse

path = r"c:\Users\Y\CodeBuddy\rsww\大般若波罗蜜多经_P0001（简体）@putixia.txt"
all_lines = open(path, encoding="utf-8-sig").read().splitlines()
vol_heads = [i for i, l in enumerate(all_lines) if re.match(r"^大般若波罗蜜多经（.+）$", l)]
vol_re = re.compile(r"^大般若波罗蜜多经（.+）$")
N_VOLS = len(vol_heads)

pin_re = re.compile(
    r"^\u3000?((初分|第[一二三四五六七八九十百]+分)?([\u4e00-\u9fff]+品第[一二三四五六七八九十百]+"
    r"(之[一二三四五六七八九十百]+)?))\s*$")

# 收集品界（含分名继承）
pins = []   # (行idx0, 品名, 分名)
cur_fen = None
for i, l in enumerate(all_lines):
    m = pin_re.match(l.strip())
    if m:
        fen = m.group(2) or cur_fen
        cur_fen = fen
        pins.append((i, m.group(3), fen))

# 合并 之N 子节：连续同名品（卷间重复的品名行）合并为一个窗口
def norm_label(label):
    return re.sub(r"之[一二三四五六七八九十百]+$", "", label)

# ---------- 自动检测品名异体字 ----------
from itertools import combinations

base_labels = [(norm_label(lb), fen) for _, lb, fen in pins]
pair_hits = Counter()          # frozenset{字A,字B} -> 出现次数
seen_chars = Counter()         # 每个字在多少个品名中出现
for lb, _ in base_labels:
    for ch in set(lb):
        seen_chars[ch] += 1
for (l1, f1), (l2, f2) in combinations(base_labels, 2):
    if f1 != f2 or len(l1) != len(l2) or l1 == l2:
        continue
    diff = [i for i, (a, b) in enumerate(zip(l1, l2)) if a != b]
    if len(diff) == 1:
        pair_hits[frozenset((l1[diff[0]], l2[diff[0]]))] += 1

variant_map = {}               # 异体字 -> 标准字
table_rows = []
for pair, cnt in pair_hits.items():
    a, b = sorted(pair)
    ca, cb = seen_chars[a], seen_chars[b]
    common, rare = (a, b) if ca >= cb else (b, a)
    if rare in variant_map:
        continue
    variant_map[rare] = common
    table_rows.append((rare, common, ca, cb, cnt))

def map_label(label):
    return "".join(variant_map.get(ch, ch) for ch in label)

print("异体字归并表：")
for rare, common, ca, cb, cnt in table_rows:
    print(f"  {rare} -> {common}   （{rare}在{ca}个品名 / {common}在{cb}个品名，配对{cnt}次）")

# 归并表写入 Markdown
with open(r"c:\Users\Y\CodeBuddy\rsww\异体字归并表.md", "w", encoding="utf-8") as f:
    f.write("# 品名异体字归并表（自动检测：同分、同品号、一字之差）\n\n")
    f.write("| 异体字 | 归并为 | 异体字出现品名数 | 标准字出现品名数 | 配对次数 |\n")
    f.write("|---|---|---|---|---|\n")
    for rare, common, ca, cb, cnt in sorted(table_rows):
        f.write(f"| {rare} | {common} | {ca} | {cb} | {cnt} |\n")

groups = []   # (start_idx0, 品名, 分名)，连续同名合并（异体字归并后）
for idx, label, fen in pins:
    nlabel = map_label(norm_label(label))
    if groups and groups[-1][1] == nlabel and groups[-1][2] == fen:
        continue
    groups.append((idx, nlabel, fen))

windows = []   # (start_idx0, end_idx0_exclusive, 品名, 分名)
for k, (idx, label, fen) in enumerate(groups):
    end = groups[k + 1][0] if k + 1 < len(groups) else len(all_lines)
    windows.append((idx, end, label, fen))
print(f"品窗口数：{len(windows)}（合并前品名行 {len(pins)} 条）")

for w in ["般若波罗蜜多", "菩萨摩诃萨", "薄伽梵", "殑伽沙", "俱胝", "那庾多", "舍利子",
          "苾刍", "邬波索迦", "邬波斯迦", "大般若波罗蜜多经", "一切智智"]:
    jieba.add_word(w)

CATEGORIES = [
    ("清净递推链", re.compile(r"清净")),
    ("增语问答体", re.compile(r"增语")),
    ("回向体", re.compile(r"回向一切智智|无二为方便")),
    ("十方参访叙事", re.compile(r"堪忍|顶礼佛足|莲花|童男童女|致问")),
    ("相应判断独白", re.compile(r"与般若波罗蜜多相应|复次舍利子")),
    ("功德施设/秘密藏", re.compile(r"秘密藏|施设可得|由此般若波罗蜜多")),
    ("空性无所得", re.compile(r"无所有不可得|毕竟净|无生无灭|不可施设|本性空故|皆无所有")),
    ("善根菩提修证", re.compile(r"善根|无上正等菩提|波罗蜜多。是修|憍尸迦|不能修般若")),
    ("固定枚举清单", re.compile(r"外空|离垢地|不虚妄性|四无所畏|四静虑|八解脱|如来应正等觉明行圆满")),
]
OTHER = "其他"

def classify(expansion: str) -> str:
    for name, pat in CATEGORIES:
        if pat.search(expansion):
            return name
    return OTHER

def vol_span(start0, end0):
    def vol_of(i):
        cur = 1
        for k, h in enumerate(vol_heads):
            if h <= i:
                cur = k + 1
            else:
                break
        return cur
    return vol_of(start0), max(vol_of(start0), vol_of(end0 - 1))

rows = []
t00 = time.time()
for ws, we, label, fen in windows:
    paras = []
    for l in all_lines[ws:we]:
        s = l.strip()
        if not s or vol_re.match(s) or s.startswith("[") or "putixia" in s or pin_re.match(l):
            continue
        paras.append(s)
    tokens = [t for s in paras for t in jieba.cut(s)]
    if len(tokens) < 300:
        continue
    grammar = parse(tokens)
    counts = grammar.counts()
    lengths = grammar.lengths()
    expansions = grammar.expansions()
    saved = Counter()
    best = (0, "")
    for p in grammar:
        if p == 0:
            continue
        c = counts.get(p, 0)
        L = lengths.get(p, 0)
        if c >= 2 and L >= 2:
            s_ = c * (L - 1)
            saved[classify("".join(map(str, expansions[p])))] += s_
            if s_ > best[0]:
                best = (s_, "".join(map(str, expansions[p])), c)
    tot = max(1, sum(saved.values()))
    v0, v1 = vol_span(ws, we)
    rows.append({
        "品名": label, "分": fen or "", "起卷": v0, "止卷": v1,
        "段数": len(paras), "词元数": len(tokens),
        "规则数": len(grammar) - 1,
        "密度/万词元": round((len(grammar) - 1) / len(tokens) * 10000, 1),
        **{cat: round(saved.get(cat, 0) * 100 / tot, 1) for cat, _ in CATEGORIES},
        "其他%": round(saved.get(OTHER, 0) * 100 / tot, 1),
        "top1签名": f"{best[1][:30]}…×{best[2]}" if best[0] else "",
    })
print(f"共 {len(rows)} 个品窗口，耗时 {time.time()-t00:.1f}s")

# CSV
csv_path = r"c:\Users\Y\CodeBuddy\rsww\模板演变_按品_归并.csv"
with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
    w_ = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w_.writeheader(); w_.writerows(rows)

# MD
md_path = r"c:\Users\Y\CodeBuddy\rsww\模板演变_按品_归并.md"
cats = [c for c, _ in CATEGORIES]
with open(md_path, "w", encoding="utf-8") as f:
    f.write("# 《大般若波罗蜜多经》按品模板统计（Sequitur）\n\n")
    f.write("| 品名 | 分 | 卷 | 词元数 | 密度/万词元 | "
            + " | ".join(cats) + " | 其他% | top1签名 |\n")
    f.write("|" + "---|" * (5 + len(cats) + 2) + "\n")
    for r in rows:
        cells = [r["品名"], r["分"], f"{r['起卷']}-{r['止卷']}", r["词元数"], r["密度/万词元"]]
        cells += [r[c] for c in cats]
        cells += [r["其他%"], r["top1签名"]]
        f.write("| " + " | ".join(map(str, cells)) + " |\n")

# 图：每品一条水平堆叠条（y=品序）
colors = ["#d62728", "#ff7f0e", "#2ca02c", "#1f77b4", "#9467bd", "#17becf",
          "#bcbd22", "#e377c2", "#8c564b", "#bbbbbb"]
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False
chart_rows = [r for r in rows if r["词元数"] >= 10000]   # 主要品，保证可读
fig, ax = plt.subplots(figsize=(13, 0.33 * len(chart_rows) + 2))
ylabels = []
for yi, r in enumerate(chart_rows):
    left = 0.0
    for ci, cat in enumerate(cats + [OTHER]):
        v = r[cat] if cat in r else r[cat + "%"]
        if v <= 0:
            continue
        ax.barh(yi, v, left=left, color=colors[ci], height=0.85,
                label=cat if yi == 0 else None)
        left += v
    ylabels.append(f"{r['品名']}  卷{r['起卷']}-{r['止卷']}  {r['词元数']//1000}k词")
ax.set_yticks(range(len(chart_rows)))
ax.set_yticklabels(ylabels, fontsize=8)
ax.invert_yaxis()
ax.set_xlim(0, 100)
ax.set_xlabel("引擎占比（按节省词元数，%）")
ax.set_title(f"《大般若波罗蜜多经》主要品（≥1万词元，共{len(chart_rows)}品）行文引擎构成")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.10), ncol=5, fontsize=8)
plt.tight_layout()
img = r"c:\Users\Y\CodeBuddy\rsww\模板演变_按品_归并.png"
plt.savefig(img, dpi=130)
print("输出:", csv_path, "|", md_path, "|", img)

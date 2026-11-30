# -*- coding: utf-8 -*-
"""模板演变图：按 50 卷窗口跑 Sequitur，统计各“文体引擎”的占比并绘图"""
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
heads = [i for i, l in enumerate(all_lines) if re.match(r"^大般若波罗蜜多经（.+）$", l)]
N_VOLS = len(heads)
vol_re = re.compile(r"^大般若波罗蜜多经（.+）$")
pin_re = re.compile(r"^\u3000?((初|第[一二三四五六七八九十]+)分[\u4e00-\u9fff]*品第[一二三四五六七八九十百]+)")

for w in ["般若波罗蜜多", "菩萨摩诃萨", "薄伽梵", "殑伽沙", "俱胝", "那庾多", "舍利子",
          "苾刍", "邬波索迦", "邬波斯迦", "大般若波罗蜜多经", "一切智智"]:
    jieba.add_word(w)

# 引擎分类规则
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

WINDOW = 50
records = []          # (窗口标签, Counter(类别->节省词元数), 段数, 词元数, top签名)
for start in range(0, N_VOLS, WINDOW):
    vols = range(start + 1, min(start + WINDOW, N_VOLS) + 1)
    end = heads[min(start + WINDOW, N_VOLS)] if start + WINDOW < N_VOLS else len(all_lines)
    seg_lines = all_lines[heads[start]:end]
    paras = []
    for l in seg_lines:
        s = l.strip()
        if not s or vol_re.match(s) or s.startswith("[") or "putixia" in s or pin_re.match(s):
            continue
        paras.append(s)
    tokens = [t for s in paras for t in jieba.cut(s)]
    if len(tokens) < 100:
        continue
    t0 = time.time()
    grammar = parse(tokens)
    counts = grammar.counts()
    lengths = grammar.lengths()
    expansions = grammar.expansions()
    saved = Counter()
    top_rules = []
    for p in grammar:
        if p == 0:
            continue
        c = counts.get(p, 0)
        L = lengths.get(p, 0)
        if c >= 2 and L >= 2:
            s_ = c * (L - 1)
            if s_ > 0:
                saved[classify("".join(map(str, expansions[p])))] += s_
            top_rules.append((s_, c, L, p))
    top_rules.sort(reverse=True)
    label = f"{vols[0]}-{vols[-1]}"
    records.append((label, saved, len(paras), len(tokens), top_rules[:3], expansions,
                    (len(grammar) - 1) / len(tokens) * 10000))
    print(f"卷{label}: {len(tokens)} 词元, {len(grammar)-1} 规则, {time.time()-t0:.1f}s")

# ---------- 绘图：堆叠面积图 ----------
cat_names = [n for n, _ in CATEGORIES] + [OTHER]
colors = ["#d62728", "#ff7f0e", "#2ca02c", "#1f77b4", "#9467bd", "#17becf",
          "#bcbd22", "#e377c2", "#8c564b", "#bbbbbb"]
labels = [r[0] for r in records]
x = range(len(labels))
totals = [sum(r[1].values()) or 1 for r in records]

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False
fig, (ax, ax2) = plt.subplots(2, 1, figsize=(14, 9), sharex=True,
                              gridspec_kw={"height_ratios": [3, 1.2]})
bottom = [0.0] * len(labels)
for ci, cat in enumerate(cat_names):
    vals = [r[1].get(cat, 0) / t * 100 for r, t in zip(records, totals)]
    ax.plot(x, vals, linewidth=0.8, color=colors[ci])
    ax.fill_between(x, bottom, [b + v for b, v in zip(bottom, vals)],
                    color=colors[ci], alpha=0.85, label=cat)
    bottom = [b + v for b, v in zip(bottom, vals)]
ax.set_ylabel("模板占比 (%)")
ax.set_title("《大般若波罗蜜多经》行文模板演变（每50卷 · Sequitur）")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=5, fontsize=8)

density = [r[6] for r in records]   # 规则数 / 万词元
ax2.bar(x, density, color="#4c72b0", alpha=0.9)
ax2.set_ylabel("规则数/万词元")
ax2.set_xlabel("卷号区间（每50卷）")
ax2.set_title("语法规则密度（越低 = 行文越程式化）", fontsize=10)
for xi, v in zip(x, density):
    ax2.text(xi, v, f"{v:.0f}", ha="center", va="bottom", fontsize=7)
ax2.set_xticks(list(x))
ax2.set_xticklabels(labels, rotation=45, fontsize=8)
plt.tight_layout()
out = r"c:\Users\Y\CodeBuddy\rsww\模板演变图.png"
plt.savefig(out, dpi=150)
print("\n图已保存:", out)

# ---------- 文本表格 ----------
print("\n各窗口主导签名模板：")
for label, saved, np_, nt, top3, expansions, dens in records:
    sig = " | ".join(
        f"[R{p}]×{c} “" + "".join(map(str, expansions[p]))[:28] + "…”"
        for s_, c, L, p in top3)
    print(f"\n卷{label}（{np_}段/{nt}词元）:")
    for cat in cat_names:
        if saved.get(cat):
            print(f"   {cat}: {saved[cat]*100//sum(saved.values())}%")
    print(f"   签名: {sig}")

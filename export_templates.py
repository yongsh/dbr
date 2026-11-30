# -*- coding: utf-8 -*-
"""导出模板演变表（25卷窗口）+ 定位清净递推链的精确起止卷"""
import csv
import re
import time
from collections import Counter

import jieba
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

def window_paras(start, size):
    end = heads[min(start + size, N_VOLS)] if start + size < N_VOLS else len(all_lines)
    paras = []
    for l in all_lines[heads[start]:end]:
        s = l.strip()
        if not s or vol_re.match(s) or s.startswith("[") or "putixia" in s or pin_re.match(s):
            continue
        paras.append(s)
    return paras

# ---------- 1) 25卷窗口统计 ----------
WINDOW = 25
rows = []
for start in range(0, N_VOLS, WINDOW):
    paras = window_paras(start, WINDOW)
    tokens = [t for s in paras for t in jieba.cut(s)]
    if len(tokens) < 100:
        continue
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
            saved[classify("".join(map(str, expansions[p])))] += s_
            top_rules.append((s_, c, L, p))
    top_rules.sort(reverse=True)
    v0, v1 = start + 1, min(start + WINDOW, N_VOLS)
    rows.append({
        "窗口": f"{v0}-{v1}",
        "段数": len(paras),
        "词元数": len(tokens),
        "规则数": len(grammar) - 1,
        "规则密度/万词元": round((len(grammar) - 1) / len(tokens) * 10000, 1),
        **{cat: round(saved.get(cat, 0) * 100 / max(1, sum(saved.values())), 1)
           for cat, _ in CATEGORIES},
        "其他%": round(saved.get(OTHER, 0) * 100 / max(1, sum(saved.values())), 1),
        "top1签名": ("[" + "".join(map(str, expansions[top_rules[0][3]])) + "]"
                     f"×{top_rules[0][1]}") if top_rules else "",
    })
    print(f"卷{v0}-{v1} done")

csv_path = r"c:\Users\Y\CodeBuddy\rsww\模板演变_25卷.csv"
with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)
print("CSV 已保存:", csv_path)

# ---------- 2) 逐卷定位清净链起止 ----------
vol_qingjing = []   # (卷号, 清净计数)
for vi in range(N_VOLS):
    end = heads[vi + 1] if vi + 1 < N_VOLS else len(all_lines)
    text = "".join(all_lines[heads[vi]:end])
    n = len(re.findall(r"清净", text))
    vol_qingjing.append((vi + 1, n))

total_chars = sum(n for _, n in vol_qingjing)
thr = 30   # 单卷"清净"出现次数阈值
in_zone = [v for v, n in vol_qingjing if n >= thr]
zones = []
if in_zone:
    s = prev = in_zone[0]
    for v in in_zone[1:]:
        if v == prev + 1:
            prev = v
        else:
            zones.append((s, prev))
            s = prev = v
    zones.append((s, prev))
md_zone = "; ".join(f"卷{a}–{b}" for a, b in zones)
print("\n清净链高发区（单卷清净≥30次）:", md_zone)

# ---------- 3) Markdown 报告 ----------
md_path = r"c:\Users\Y\CodeBuddy\rsww\模板演变报告.md"
cats = [c for c, _ in CATEGORIES]
with open(md_path, "w", encoding="utf-8") as f:
    f.write("# 《大般若波罗蜜多经》行文模板演变（Sequitur · 25卷窗口）\n\n")
    f.write("占比按各规则的“节省词元数”（出现次数×展开长度）归一化。\n\n")
    f.write("| 窗口 | 段数 | 词元数 | 规则数 | 密度/万词元 | "
             + " | ".join(cats) + " | 其他% | top1签名 |\n")
    f.write("|" + "---|" * (5 + len(cats) + 2) + "\n")
    for r in rows:
        cells = [r["窗口"], r["段数"], r["词元数"], r["规则数"], r["规则密度/万词元"]]
        cells += [r[c] for c in cats]
        cells += [r["其他%"], r["top1签名"][:40]]
        f.write("| " + " | ".join(map(str, cells)) + " |\n")
    f.write(f"\n## 清净递推链高发区\n\n单卷“清净”出现≥{thr}次的连续区间：**{md_zone}**\n\n")
    f.write("各卷清净出现次数 top 10：\n\n")
    for v, n in sorted(vol_qingjing, key=lambda x: -x[1])[:10]:
        f.write(f"- 卷{v}：{n} 次\n")
print("Markdown 已保存:", md_path)

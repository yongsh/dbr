# -*- coding: utf-8 -*-
"""规则形状聚类：把 112K 条规则按“同形异槽”归并为模板族"""
import re
import time
from collections import Counter

import jieba
from sksequitur import parse

path = r"c:\Users\Y\CodeBuddy\rsww\大般若波罗蜜多经_P0001（简体）@putixia.txt"
all_lines = open(path, encoding="utf-8-sig").read().splitlines()

vol_re = re.compile(r"^大般若波罗蜜多经（.+）$")
pin_re = re.compile(r"^\u3000?((初|第[一二三四五六七八九十]+)分[\u4e00-\u9fff]*品第[一二三四五六七八九十百]+)")
for w in ["般若波罗蜜多", "菩萨摩诃萨", "薄伽梵", "殑伽沙", "俱胝", "那庾多", "舍利子",
          "苾刍", "邬波索迦", "邬波斯迦", "大般若波罗蜜多经", "一切智智"]:
    jieba.add_word(w)

paras = [l.strip() for l in all_lines
         if l.strip() and not vol_re.match(l.strip()) and not l.strip().startswith("[")
         and "putixia" not in l and not pin_re.match(l.strip())]
tokens = [t for s in paras for t in jieba.cut(s)]
print(f"词元：{len(tokens):,}")

t0 = time.time()
grammar = parse(tokens)
counts = grammar.counts()
lengths = grammar.lengths()
expansions = grammar.expansions()
print(f"规则 {len(grammar)-1:,}，归纳 {time.time()-t0:.1f}s\n")

# 候选规则：有意义的长模板
cands = []       # (saved, c, L, expansion_tuple)
for p in grammar:
    if p == 0:
        continue
    c = counts.get(p, 0)
    L = lengths.get(p, 0)
    if c >= 2 and L >= 4 and c * (L - 1) >= 10:
        cands.append((c * (L - 1), c, L, tuple(map(str, expansions[p]))))
print(f"候选模板规则：{len(cands):,}")

# ---------- 同长度桶内贪心聚类（容差 k = max(1, len//4) 个槽位） ----------
buckets = {}
for saved, c, L, e in cands:
    buckets.setdefault(L, []).append((saved, c, e))

def shape_key(pat, slots):
    return tuple("◇" if i in slots else t for i, t in enumerate(pat))

families = []    # dict(pattern, slots, members, total_saved)
t0 = time.time()
for L, rules in buckets.items():
    k = max(1, L // 4)
    reps = []    # [pattern_tuple, slots_set, n_members, saved_sum]
    for saved, c, pat in sorted(rules, key=lambda x: -x[0]):
        best, best_diff = None, None
        for rep in reps:
            diff = [i for i, (a, b) in enumerate(zip(rep[0], pat)) if a != b]
            if len(diff) <= k:
                if best is None or len(diff) < len(best_diff):
                    best, best_diff = rep, diff
        if best is None:
            reps.append([list(pat), set(), 1, saved])
        else:
            best[1].update(best_diff)
            best[2] += 1
            best[3] += saved
    for pat, slots, n, saved_sum in reps:
        if n >= 2:
            families.append({
                "pattern": shape_key(pat, slots),
                "members": n,
                "total_saved": saved_sum,
                "len": L,
            })
print(f"聚类完成 {time.time()-t0:.1f}s")

families.sort(key=lambda f: -f["total_saved"])
multi = sum(1 for f in families if f["members"] >= 2)
big = sum(f["members"] for f in families)
print(f"\n形状模板族：{len(families):,}（其中≥2成员的族 {multi:,}，覆盖候选规则 {big:,}/{len(cands):,}）")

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
def classify(text):
    for name, pat in CATEGORIES:
        if pat.search(text):
            return name
    return "其他"

print("\n=== Top 30 模板族（按总节省词元排序，◇为槽位） ===")
cat_tot = Counter()
for f in families[:30]:
    text = "".join(f["pattern"])
    cat_tot[classify(text)] += f["total_saved"]
    print(f"[{f['members']}变体 × {f['len']}词] 节省{f['total_saved']:,}")
    print(f"    {text[:70]}{'…' if len(text) > 70 else ''}")

tot_saved = sum(f["total_saved"] for f in families)
print("\n模板族引擎构成（按节省词元）：")
for cat, v in cat_tot.most_common():
    print(f"  {cat}: {v*100/max(1,tot_saved):.1f}%")

# 导出 CSV
import csv
with open(r"c:\Users\Y\CodeBuddy\rsww\模板族.csv", "w", encoding="utf-8-sig", newline="") as fp:
    wr = csv.writer(fp)
    wr.writerow(["形状模板", "变体数", "词长", "总节省词元", "引擎类别"])
    for f in families:
        text = "".join(f["pattern"])
        wr.writerow([text, f["members"], f["len"], f["total_saved"], classify(text)])
print("\n已保存: c:\\Users\\Y\\CodeBuddy\\rsww\\模板族.csv")

# -*- coding: utf-8 -*-
"""用 Sequitur 算法归纳《大般若经》前10卷的行文模板"""
import re
from sksequitur import parse

path = r"c:\Users\Y\CodeBuddy\rsww\大般若波罗蜜多经_P0001（简体）@putixia.txt"
lines = open(path, encoding="utf-8-sig").read().splitlines()[:206]

vol_re = re.compile(r"^大般若波罗蜜多经（.+）$")
pin_re = re.compile(r"^\u3000?(初分[\u4e00-\u9fff]+品第[一二三四五六七八九十]+)")

paras = []
for l in lines:
    s = l.strip()
    if not s or vol_re.match(s) or s.startswith("[") or "putixia" in s or pin_re.match(s):
        continue
    paras.append(s)

seq = "".join(paras)
print(f"输入：{len(paras)} 段，{len(seq)} 字符\n")

grammar = parse(seq)
counts = grammar.counts()
lengths = grammar.lengths()
expansions = grammar.expansions()
depths = grammar.depths()

n_rules = len([p for p in grammar if p != 0])
print(f"归纳出规则（产生式）：{n_rules} 条\n")

def show(p):
    e = "".join(map(str, expansions[p]))
    return e

# 按"节省字符数"排序：出现次数 × (展开长度 - 1)
rows = []
for p in grammar:
    if p == 0:
        continue
    c = counts.get(p, 0)
    L = lengths.get(p, 0)
    if c >= 2 and L >= 4:  # 至少出现2次、展开长度>=4才有模板意义
        rows.append((c * (L - 1), c, L, depths.get(p, 0), p))
rows.sort(reverse=True)

print("=" * 100)
print("Top 25 行文模板（按 节省字符数 = 出现次数×(展开长度-1) 排序）")
print("=" * 100)
for saved, c, L, d, p in rows[:25]:
    e = show(p)
    if len(e) > 90:
        e = e[:90] + "…"
    print(f"[R{p}] 出现{c}次 展开长{L} 深度{d} 节省{saved}字符")
    print(f"      {e}\n")

# 长模板 top 10（展开最长的规则）
print("=" * 100)
print("Top 10 最长规则")
print("=" * 100)
for saved, c, L, d, p in sorted(rows, key=lambda r: -r[2])[:10]:
    e = show(p)
    print(f"[R{p}] 出现{c}次 展开长{L} 深度{d}")
    print(f"      {e[:150]}{'…' if len(e) > 150 else ''}\n")

# 顶层结构：起始产生式的组成
print("=" * 100)
print("起始产生式（R0）符号数:", len(grammar[0]))
top_syms = [v for v in grammar[0] if isinstance(v, int)]
from collections import Counter
cc = Counter(top_syms)
print("R0 中被引用最多的子规则 top 15:")
for p, n in cc.most_common(15):
    e = show(p)
    print(f"  [R{p}] x{n}  L={lengths.get(p)}  {e[:60]}{'…' if len(e) > 60 else ''}")

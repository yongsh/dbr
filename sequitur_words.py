# -*- coding: utf-8 -*-
"""词元级 Sequitur：jieba 分词后对《大般若经》做语法归纳
用法: python sequitur_words.py [卷数]  (默认 10)
"""
import re
import sys
import time
from collections import Counter

import jieba
from sksequitur import parse

N_VOLS = int(sys.argv[1]) if len(sys.argv) > 1 else 10

path = r"c:\Users\Y\CodeBuddy\rsww\大般若波罗蜜多经_P0001（简体）@putixia.txt"
all_lines = open(path, encoding="utf-8-sig").read().splitlines()

# 动态定位第 N 卷边界
vol_re = re.compile(r"^大般若波罗蜜多经（.+）$")
heads = [i for i, l in enumerate(all_lines) if vol_re.match(l)]
end = heads[N_VOLS] if len(heads) > N_VOLS else len(all_lines)
lines = all_lines[:end]

pin_re = re.compile(r"^\u3000?(初分[\u4e00-\u9fff]+品第[一二三四五六七八九十百]+)")
paras = []
for l in lines:
    s = l.strip()
    if not s or vol_re.match(s) or s.startswith("[") or "putixia" in s or pin_re.match(s):
        continue
    paras.append(s)

# 分词（加自定义词表提高佛经专名切分质量）
for w in ["般若波罗蜜多", "菩萨摩诃萨", "薄伽梵", "殑伽沙", "俱胝", "那庾多",
          "舍利子", "苾刍", "邬波索迦", "邬波斯迦", "大般若波罗蜜多经"]:
    jieba.add_word(w)
tokens = [t for s in paras for t in jieba.cut(s)]
print(f"输入：前{N_VOLS}卷，{len(paras)} 段，{len(tokens)} 个词元\n")

t0 = time.time()
grammar = parse(tokens)
print(f"Sequitur 归纳耗时 {time.time() - t0:.1f} 秒\n")
counts = grammar.counts()
lengths = grammar.lengths()
expansions = grammar.expansions()
n_rules = len([p for p in grammar if p != 0])
print(f"归纳出规则：{n_rules} 条\n")

def show(p, limit=70):
    e = "".join(map(str, expansions[p]))
    return e if len(e) <= limit else e[:limit] + "…"

rows = []
for p in grammar:
    if p == 0:
        continue
    c = counts.get(p, 0)
    L = lengths.get(p, 0)
    if c >= 2 and L >= 2:
        rows.append((c * (L - 1), c, L, p))
rows.sort(reverse=True)

print("=" * 96)
print("Top 30 词级模板（按 节省词元数 = 出现次数×(展开长度-1) 排序）")
print("=" * 96)
for saved, c, L, p in rows[:30]:
    print(f"[R{p}] 出现{c}次 词长{L}")
    print(f"      {show(p)}\n")

# R0 高频子规则
top_syms = Counter(v for v in grammar[0] if isinstance(v, int))
print("R0 中被引用最多的子规则 top 15:")
for p, n in top_syms.most_common(15):
    print(f"  [R{p}] x{n}  词长{lengths.get(p)}  {show(p, 50)}")

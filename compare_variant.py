# -*- coding: utf-8 -*-
"""异体字归并对全书 Sequitur 规则数的影响对比"""
import re
import time

import jieba
from sksequitur import parse

path = r"c:\Users\Y\CodeBuddy\rsww\大般若波罗蜜多经_P0001（简体）@putixia.txt"
text = open(path, encoding="utf-8-sig").read()

VARIANT_MAP = {"挍": "校", "辨": "辩"}   # 来自 异体字归并表.md
text2 = text.translate(str.maketrans(VARIANT_MAP))

# 统计正文（含品名行）中异体字出现次数
for ch in VARIANT_MAP:
    print(f"“{ch}”全文出现 {text.count(ch)} 次 -> 替换为“{VARIANT_MAP[ch]}”")

vol_re = re.compile(r"^大般若波罗蜜多经（.+）$")
pin_re = re.compile(r"^\u3000?((初|第[一二三四五六七八九十]+)分[\u4e00-\u9fff]*品第[一二三四五六七八九十百]+)")

for w in ["般若波罗蜜多", "菩萨摩诃萨", "薄伽梵", "殑伽沙", "俱胝", "那庾多", "舍利子",
          "苾刍", "邬波索迦", "邬波斯迦", "大般若波罗蜜多经", "一切智智"]:
    jieba.add_word(w)

def run(txt, tag):
    tokens = []
    for l in txt.splitlines():
        s = l.strip()
        if not s or vol_re.match(s) or s.startswith("[") or "putixia" in s or pin_re.match(s):
            continue
        tokens.extend(jieba.cut(s))
    t0 = time.time()
    grammar = parse(tokens)
    n_rules = len(grammar) - 1
    counts = grammar.counts()
    lengths = grammar.lengths()
    expansions = grammar.expansions()
    # 重复覆盖度：被规则吸收的词元数
    saved = sum(c * (lengths.get(p, 0)) for p, c in counts.items() if p != 0)
    print(f"[{tag}] 词元 {len(tokens):,} | 规则 {n_rules:,} | "
          f"耗时 {time.time()-t0:.1f}s | 规则覆盖词元 {saved:,} ({saved*100/len(tokens):.1f}%)")
    return n_rules, tokens

n1, t1 = run(text, "原始")
n2, t2 = run(text2, "归并后")
print(f"\n规则数变化: {n1:,} -> {n2:,}（{'减少' if n2 < n1 else '增加'} {abs(n1-n2):,}，"
      f"{abs(n1-n2)*100/n1:.3f}%）")
print(f"词元数变化: {len(t1):,} -> {len(t2):,}")

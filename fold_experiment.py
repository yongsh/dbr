# -*- coding: utf-8 -*-
"""词汇层归并实验：人名/空名/大数 折叠为占位符后重跑全书 Sequitur"""
import re
import time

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
raw_tokens = [t for s in paras for t in jieba.cut(s)]
print(f"基线词元：{len(raw_tokens):,}")

# ---------- 归并词表 ----------
SPEAKERS = {"舍利子", "善现", "憍尸迦", "须菩提", "富楼那", "满慈子", "目连",
            "帝释天", "天帝释", "薄伽梵", "世尊"}          # 发问者/称谓
NUMS = {"一", "二", "三", "四", "五", "六", "七", "八", "九", "十",
        "百", "千", "万", "俱胝", "那庾多", "百千俱胝那庾多",
        "殑伽沙", "殑伽沙等", "无量", "无数"}             # 大数/泛称

def fold(tokens, level):
    out = []
    for t in tokens:
        if level >= 1 and t in SPEAKERS:
            out.append("◇人")
        elif level >= 2 and t.endswith("空") and len(t) >= 2:   # 十八空等空名
            out.append("◇空")
        elif level >= 2 and t in NUMS:
            out.append("◇数")
        else:
            out.append(t)
    return out

def run(tokens, tag):
    t0 = time.time()
    grammar = parse(tokens)
    n = len(grammar) - 1
    counts = grammar.counts()
    lengths = grammar.lengths()
    expansions = grammar.expansions()
    top = sorted(((counts.get(p, 0) * (lengths.get(p, 0) - 1), counts.get(p, 0),
                   lengths.get(p, 0), p) for p in grammar if p != 0), reverse=True)
    print(f"[{tag}] 规则 {n:,}（密度 {n*10000/len(tokens):.0f}/万词元）耗时 {time.time()-t0:.1f}s")
    for s_, c, L, p in top[:4]:
        e = "".join(map(str, expansions[p]))[:38]
        print(f"    [R{p}]×{c} 词长{L}  {e}…")
    return n

t0 = run(raw_tokens, "A0 基线")
t1 = run(fold(raw_tokens, 1), "A1 折叠人名/称谓")
t2 = run(fold(raw_tokens, 2), "A2 再折叠空名/大数")
print(f"\n规则数：A0 {t0:,} -> A1 {t1:,}（{100*(t0-t1)/t0:.1f}%↓）-> A2 {t2:,}（较基线 {100*(t0-t2)/t0:.1f}%↓）")

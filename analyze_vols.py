# -*- coding: utf-8 -*-
"""统计《大般若波罗蜜多经》前10卷的行文规律"""
import re, json

path = r"c:\Users\Y\CodeBuddy\rsww\大般若波罗蜜多经_P0001（简体）@putixia.txt"
with open(path, encoding="utf-8-sig") as f:
    lines = f.read().splitlines()

vol_re = re.compile(r"^大般若波罗蜜多经（([一二三四五六七八九十百]+)）$")
# 卷头行号（1-based），前10卷 + 第11卷作为边界
heads = [(i + 1, vol_re.match(l).group(1)) for i, l in enumerate(lines[:210]) if vol_re.match(l)]
heads = heads[:11]

def cn2num(s):
    d = {"一":1,"二":2,"三":3,"四":4,"五":5,"六":6,"七":7,"八":8,"九":9}
    if s == "十": return 10
    if len(s) == 1: return d[s]
    if len(s) == 2:
        if s[0] == "十": return 10 + d[s[1]]
        return d[s[0]] * 10  # 十前无"一"
    if len(s) == 3 and s[0] == "十":
        return 10 + d[s[2]]
    return None

pin_re = re.compile(r"(初分|第二分|第三分|第四分)[\u4e00-\u9fff]+品第[一二三四五六七八九十]+")

report = []
for k in range(10):
    start, cn = heads[k]
    end = heads[k + 1][0] - 1 if k + 1 < len(heads) else len(lines)
    seg = lines[start - 1:end]          # 含卷头
    body = seg[1:]                      # 卷头之后
    # 过滤空行
    content = [l for l in body if l.strip()]
    # 卷头下一行（译者标注）
    translator = content[0].strip() if content else ""
    # 品名行
    pins = []
    for l in content:
        m = pin_re.search(l)
        if m and len(l) < 40:
            pins.append(m.group(0))
    # 段落统计（正文行 = 除卷头/译者/品名/尾部声明之外的行）
    para_lines = [l for l in content[1:] if not (pin_re.search(l) and len(l) < 40)]
    tail_note = ""
    paras = para_lines
    if para_lines and "putixia" in para_lines[-1]:
        tail_note = para_lines[-1].strip()
        paras = para_lines[:-1]
    nchars = sum(len(l) for l in paras)
    # 段首缩进
    indented = sum(1 for l in paras if l.startswith("\u3000"))
    # 开头句式
    starts = [l.strip()[:14] for l in paras[:3]]
    # "尔时"开头的段落数
    n_ershi = sum(1 for l in paras if l.strip().startswith("尔时"))
    # 品内分节（如 "初分缘起品第一之二"）
    sub = [p for p in pins if re.search(r"品第.+之[一二三四五六七八九十]", p)]
    report.append({
        "卷": cn2num(cn),
        "行范围": f"{start}-{end}",
        "译者标注": translator,
        "品名": pins,
        "品内分节数": len(sub),
        "段落数": len(paras),
        "缩进段落数": indented,
        "总字数": nchars,
        "平均段长": round(nchars / len(paras)) if paras else 0,
        "最长段": max((len(l) for l in paras), default=0),
        "最短段": min((len(l) for l in paras), default=0),
        "'尔时'开头段数": n_ershi,
        "首段开头": starts,
        "尾部声明": tail_note[:40],
    })

print(json.dumps(report, ensure_ascii=False, indent=2))

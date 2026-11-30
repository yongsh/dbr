# 大般若波罗蜜多经 · Sequitur 行文规律分析

用 [Sequitur 语法归纳算法](https://github.com/grantjenks/scikit-sequitur)（jieba 分词后词元级）分析《大般若波罗蜜多经》（玄奘译，615 卷，约 300 万词元）的行文模板结构。

## 在线查看

**[▶ 打开"正文-模板对照"页面](https://yongsh.github.io/dbr/)**（需先开启 GitHub Pages，见下）

左侧正文（按卷切换），右侧 Top 500 条规则模板；点模板高亮正文匹配处，点正文反查所属模板。

## 核心结论

| 发现 | 数据 |
|---|---|
| 全书归纳规则数 | 112,389 条（2,955,739 词元） |
| 正文压缩率 | R0 尺寸 ≈ 原文 15.5% |
| 形状模板族（同形异槽归并） | **约 7,194 个**，其中 ≥5 变体的大家族 1,066 个，贡献一半模板量 |
| 程式化巅峰 | 《难信解品第三十四》（卷 182–285）：清净递推链占 96.5%，规则密度 125/万词元（全书最低） |
| 引擎归属 | 增语问答→教诫教授品 49.2%；回向体→校量功德品；十方叙事→缘起品/现舌相品 |

文体演变 U 型曲线：卷 1–50 多体并存 → 卷 176–300 清净链统治（密度谷底）→ 卷 401 后（第二分起）转自由行文。

## 文件说明

| 文件 | 内容 |
|---|---|
| `大般若_正文模板对照.html` / `index.html` | 交互对照页面（左正文右模板） |
| `analyze_vols.py` | 卷级结构统计（段落句式分布） |
| `sequitur_words.py` | 词元级 Sequitur（`python sequitur_words.py 卷数`） |
| `analyze_evolution.py` | 50 卷窗口引擎占比演变图 |
| `export_templates.py` | 25 卷窗口统计 + 清净链定位 → CSV/MD |
| `analyze_by_pin.py` | 按品切分统计（含异体字自动归并） |
| `shape_cluster.py` | 规则形状聚类 → `模板族.csv`（7,194 模板族） |
| `compare_variant.py` / `fold_experiment.py` | 异体字与词汇折叠对照实验 |
| `gen_html.py` | 生成对照 HTML 页面 |

## 复现

```bash
pip install scikit-sequitur jieba matplotlib
python sequitur_words.py 615      # 全书归纳
python shape_cluster.py           # 模板族聚类
python gen_html.py                # 重新生成对照页面
```

原文来自"菩提下"（putixia.org）公益网站整理的简体电子文本。

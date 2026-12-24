"""Build a standalone bilingual report from the serialized estimates and SVG."""
import csv
import json

from .chart import NAMES


def render(out):
    with (out / "estimates.tsv").open() as f:
        data = {r["design"]: r for r in csv.DictReader(f, delimiter="\t")}
    summary = json.loads((out / "summary.json").read_text())
    cov = summary["covariance_mm2"]
    graphic = (out / "bills.svg").read_text(encoding="utf-8")

    def slope(key):
        return f'{float(data[key]["slope"]):+.3f}'

    def pair(key, label):
        a, b = (f"omit_{key}_pooled", f"omit_{key}_within") if key else ("pooled", "within_species")
        return (f'<tr><th scope="row">{label}</th><td>{data[a]["n"]}</td>'
                f'<td>{slope(a)}</td><td>{slope(b)}</td></tr>')

    def sensitivity(keys):
        return ("""<table><thead><tr><th>Omitted / 剔除</th><th>n</th><th>Pooled / 合并</th>
                <th>Within species / 物种内</th></tr></thead><tbody>""" +
                pair("", "None / 无") + "".join(pair(k, label) for k, label in keys) +
                "</tbody></table>")

    years = sensitivity([(year, year) for year in (2007, 2008, 2009)])
    species = sensitivity(NAMES.items())
    raw, adj = "known_sex_within_species", "within_species_and_sex"
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Penguin bill reversal · 企鹅喙长与喙深</title>
<style>
body{{margin:0;background:#fafbf9;color:#172f46;font:17px/1.55 system-ui,sans-serif}}
main{{max-width:1080px;margin:auto;padding:24px 5% 50px}}h1,h2{{line-height:1.25}}
h1{{font-size:clamp(25px,4vw,38px);margin:10px 0}}h2{{font-size:23px;margin-top:36px}}
p{{margin:.55em 0}}a,b,summary{{color:#006b62}}.scroll{{overflow:auto}}svg{{width:100%;min-width:780px;height:auto}}
table{{font-variant-numeric:tabular-nums;width:100%;border-collapse:collapse;white-space:nowrap}}
th,td{{padding:9px 14px;text-align:right;border-bottom:1px solid #cfdbdd}}th:first-child{{text-align:left}}
thead,tbody tr:first-child{{background:#e4f2ee}}summary{{font-weight:bold;cursor:pointer;padding:12px 0}}
.formula{{margin:17px 0;background:white;padding:16px;border-left:4px solid #047d71;font-weight:bold}}
footer{{margin-top:32px;color:#485e71;font-size:14px;border-top:1px solid #cdd;padding-top:16px}}
@media print{{main{{padding:0}}svg{{min-width:0}}.scroll{{overflow:visible}}details{{break-inside:avoid}}}}
</style></head><body><main>
<b>FIELD DATA　/　PALMER ARCHIPELAGO　/　2007–2009</b>
<h1>Penguin bill reversal · 企鹅喙长与喙深</h1>
<p lang="zh">左图将三个物种合并，右图对每个物种单独拟合。两图使用同一批记录和相同的坐标轴。横轴是喙长，纵轴是喙深，单位均为毫米。</p>
<div class="scroll" tabindex="0">{graphic}</div>
<h2>Why the sign flips / 为什么方向会反转</h2>
<p>Gentoo penguins on average have longer, shallower bills than Adélies. The differences between species means
outweigh the positive association within species. Covariance splits into two contributions, both in mm².</p>
<p lang="zh">巴布亚企鹅的喙平均比阿德利企鹅更长、更浅。物种均值之间的负向关系超过了物种内部的正向关系。下列两部分协方差都以全部完整记录数为分母。</p>
<div class="formula">Within 物种内 {cov["within"]:+.4f}　 +　 Between 物种间 ({cov["between"]:+.4f})
　 ≈　 Total 总计 {cov["total"]:+.4f} mm²</div>
<h2>Which observations matter? / 去掉哪些记录会改变结论？</h2>
<p>Each row refits both models. Expand a comparison to see the slopes in mm/mm.
<br>各行均重新拟合两种模型。点击下方标题可展开或折叠结果。</p>
<details open><summary>Omit one species / 每次剔除一个物种</summary><div class="scroll">{species}</div></details>
<details open><summary>Omit one year / 每次剔除一年</summary><div class="scroll">{years}</div></details>
<h2>Same birds, finer groups / 同一批记录，进一步分组</h2>
<p>For {data[raw]["n"]} birds with recorded sex, the slope changes from <b>{slope(raw)}</b> after centering by
species to <b>{slope(adj)}</b> after centering within each species and sex combination.</p>
<p lang="zh">在有性别记录的 {data[raw]["n"]} 条观测中，按物种去均值后斜率为 {slope(raw)}，按物种和性别组合去均值后降至 {slope(adj)}。两次分析的样本完全相同。</p>
<footer>{summary["source_rows"]} observations · {summary["complete_pairs"]} complete pairs · {summary["sex_missing_in_pairs"]} pairs missing sex.
Species and islands overlap unevenly. These observations cannot establish causation or individual growth.
<br>物种在不同岛屿上的分布不均。数据来自成鸟的横断面测量，不能据此推断因果关系或个体生长轨迹。
<p>Palmer Station LTER and K. Gorman via <a href="https://allisonhorst.github.io/palmerpenguins/">palmerpenguins</a> ·
<a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a></p></footer>
</main></body></html>
"""

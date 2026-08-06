#!/usr/bin/env python3
"""生成V175 HTML报告 + 下一期预测"""
import json, sys, os
sys.path.insert(0, '/workspace')
from batch_v175_main import DltV175, qigua_spacetime, get_changing_hexagram

# 加载数据
with open('/workspace/all_draws_extracted.json') as f: data=json.load(f)
draws=[(d['period'],tuple(d['date']),d['front'],d['back']) for d in data]

# 加载V175结果
with open('/workspace/batch_v175_results.json') as f: results=json.load(f)

# 训练V175
p=DltV175(); p.load(draws)

# 下一期预测: 26001 (2026-01-03)
next_period='26001'
next_date=(2026,1,3)
window=draws  # 使用所有数据

# 生成预测
pred=p.predict(window,next_date,next_period)
tickets=pred['tickets'][:5]  # 取前5注

# 构建HTML
html='''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>大乐透 V175 冲奖报告</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'Noto Sans SC','PingFang SC','Microsoft YaHei',sans-serif;background:linear-gradient(135deg,#0f0c29,#302b63,#24243e);color:#e0d8f0;min-height:100vh}
.container{max-width:1200px;margin:0 auto;padding:20px}
.header{text-align:center;padding:40px 0;border-bottom:1px solid rgba(255,255,255,0.1);margin-bottom:30px}
.header h1{font-size:2.2em;background:linear-gradient(135deg,#f7971e,#ffd200);-webkit-background-clip:text;-webkit-text-fill-color:transparent;margin-bottom:10px}
.header .subtitle{color:#aaa;font-size:1em}
.section{background:rgba(255,255,255,0.05);border-radius:16px;padding:25px;margin-bottom:20px;backdrop-filter:blur(10px);border:1px solid rgba(255,255,255,0.08)}
.section h2{font-size:1.3em;color:#f7971e;margin-bottom:15px;border-left:3px solid #f7971e;padding-left:12px}
.section h3{font-size:1.1em;color:#b8a9e8;margin:15px 0 10px}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:15px}
.kpi-card{background:rgba(255,255,255,0.08);border-radius:12px;padding:18px;text-align:center}
.kpi-card .num{font-size:2em;font-weight:bold;color:#f7971e}
.kpi-card .label{font-size:0.85em;color:#aaa;margin-top:5px}
.kpi-card.gold .num{color:#ffd700}
.kpi-card.silver .num{color:#c0c0c0}
.kpi-card.bronze .num{color:#cd7f32}
table{width:100%;border-collapse:collapse;margin:10px 0}
th,td{padding:8px 12px;text-align:center;border-bottom:1px solid rgba(255,255,255,0.08);font-size:0.9em}
th{color:#f7971e;font-weight:500}
td{color:#ccc}
tr:hover{background:rgba(255,255,255,0.05)}
.prize-1{color:#ff0000;font-weight:bold}
.prize-2{color:#ff6600;font-weight:bold}
.prize-3{color:#ffd700;font-weight:bold}
.prize-4{color:#c0c0c0;font-weight:bold}
.prize-5{color:#cd7f32;font-weight:bold}
.prize-6{color:#ff69b4}
.prize-7{color:#90ee90}
.prize-8{color:#87ceeb}
.prize-9{color:#dda0dd}
.prediction-box{background:linear-gradient(135deg,rgba(247,151,30,0.15),rgba(255,210,0,0.08));border:1px solid rgba(247,151,30,0.3);border-radius:12px;padding:20px;margin:15px 0}
.ticket{display:inline-flex;align-items:center;gap:8px;background:rgba(255,255,255,0.1);padding:10px 18px;border-radius:8px;margin:5px;font-size:1.1em}
.ticket .front{color:#ffd700}
.ticket .back{color:#ff6b6b}
.ticket .sep{color:#666}
.ticket-label{font-size:0.8em;color:#aaa;margin-right:8px}
.hexagram-box{display:flex;gap:15px;flex-wrap:wrap;margin:10px 0}
.hex-item{background:rgba(255,255,255,0.06);border-radius:8px;padding:10px 15px;text-align:center}
.hex-item .name{color:#f7971e;font-size:1.1em}
.hex-item .detail{color:#aaa;font-size:0.85em}
.progress-bar{height:6px;background:rgba(255,255,255,0.1);border-radius:3px;overflow:hidden;margin:5px 0}
.progress-fill{height:100%;border-radius:3px;background:linear-gradient(90deg,#f7971e,#ffd200);transition:width 0.3s}
.version-badge{display:inline-block;background:rgba(247,151,30,0.2);color:#f7971e;padding:3px 10px;border-radius:4px;font-size:0.8em;margin-left:8px}
@media(max-width:768px){.grid2{grid-template-columns:1fr}}
</style>
</head>
<body>
<div class="container">

<div class="header">
<h1>大乐透 V175 · 冲奖分析报告</h1>
<p class="subtitle">基于国学六爻纳甲·旋转核心·混合联动策略 · 仅供娱乐</p>
</div>

<div class="section">
<h2>模型概览</h2>
<p>V175 采用三策略混合架构，融合旋转核心(每注不同核心组合)与前后区混合联动匹配。</p>
<div class="grid2" style="margin-top:15px">
<div class="kpi-card"><div class="num">'''+str(results['summary']['total_periods'])+'''</div><div class="label">回测期数</div></div>
<div class="kpi-card"><div class="num">'''+str(results['summary']['front4plus_tickets'])+'''</div><div class="label">前区4+命中注数</div></div>
<div class="kpi-card gold"><div class="num">'''+str(results['summary']['back2_tickets'])+'''</div><div class="label">后区2命中注数</div></div>
<div class="kpi-card gold"><div class="num">'''+str(results['summary']['front3plus_tickets'])+'''</div><div class="label">前区3+命中注数</div></div>
</div>
</div>

<div class="section">
<h2>奖项统计</h2>
<table>
<tr><th>奖项</th><th>条件</th><th>次数</th></tr>
'''

pn_map={1:'一等奖',2:'二等奖',3:'三等奖',4:'四等奖',5:'五等奖',6:'六等奖',7:'七等奖',8:'八等奖',9:'九等奖'}
pn_cond={1:'前5+后2',2:'前5+后1',3:'前5+后0',4:'前4+后2',5:'前4+后1',6:'前3+后2',7:'前4+后0',8:'前3+后1/前2+后2',9:'前3+后0/前1+后2/前2+后1/前0+后2'}

for lv in range(1,10):
    cnt=results['summary']['prize_counts'].get(str(lv),0)
    if cnt>0:
        html+=f'<tr><td class="prize-{lv}">{pn_map[lv]}</td><td>{pn_cond[lv]}</td><td>{cnt}次</td></tr>'

html+=f'<tr><td>无奖</td><td>-</td><td>{results["summary"]["prize_counts"].get("无奖",0)}期</td></tr>'
html+='''
</table>
</div>

<div class="section">
<h2>命中分布</h2>
<div class="grid2">
<div>
<h3>前区命中分布</h3>
<table>
<tr><th>命中个数</th><th>期数</th><th>占比</th></tr>
'''
fh=results['summary']['front_hit_period_distribution']
total=results['summary']['total_periods']
for k in ['0','1','2','3','4','5']:
    cnt=fh.get(k,0)
    pct=round(cnt/total*100,1) if total>0 else 0
    bar_width=min(100,pct*3)
    html+=f'<tr><td>{k}个</td><td>{cnt}期</td><td><div class="progress-bar"><div class="progress-fill" style="width:{bar_width}%"></div></div>{pct}%</td></tr>'

html+='''
</table>
</div>
<div>
<h3>后区命中分布</h3>
<table>
<tr><th>命中个数</th><th>期数</th><th>占比</th></tr>
'''
bh=results['summary']['back_hit_period_distribution']
for k in ['0','1','2']:
    cnt=bh.get(k,0)
    pct=round(cnt/total*100,1) if total>0 else 0
    bar_width=min(100,pct*3)
    html+=f'<tr><td>{k}个</td><td>{cnt}期</td><td><div class="progress-bar"><div class="progress-fill" style="width:{bar_width}%"></div></div>{pct}%</td></tr>'

html+='''
</table>
</div>
</div>
</div>
'''

# 最佳命中期数
html+='''
<div class="section">
<h2>最佳命中案例</h2>
<table>
<tr><th>期号</th><th>最佳命中</th><th>奖项</th><th>卦象</th></tr>
'''
# 找前区4+的期
for r in results['results']:
    if r['best_hits'][0]>=4:
        bf,bb=r['best_hits']
        pn=r['best_prize_name']
        html+=f'<tr><td>{r["period"]}</td><td>前{bf}+后{bb}</td><td>{pn}</td><td>{r["hexagram"]}</td></tr>'
# 找六等奖和五等奖
for r in results['results']:
    if r['best_prize'] in [5,6]:
        bf,bb=r['best_hits']
        pn=r['best_prize_name']
        if r['best_hits'][0]>=4:
            continue
        html+=f'<tr><td>{r["period"]}</td><td>前{bf}+后{bb}</td><td>{pn}</td><td>{r["hexagram"]}</td></tr>'
html+='</table></div>'

# 下一期预测
hex_info=p.analyze_hexagram(next_date)
gua=hex_info['gua']
cg=hex_info['changing_gua']
html+=f'''
<div class="section">
<h2>下一期预测 <span class="version-badge">第{next_period}期 · {next_date[0]}-{next_date[1]:02d}-{next_date[2]:02d}</span></h2>

<div class="hexagram-box">
<div class="hex-item"><div class="name">本卦</div><div class="detail">{gua["hexagram"]}</div></div>
<div class="hex-item"><div class="name">变卦</div><div class="detail">{cg["hexagram"]}</div></div>
<div class="hex-item"><div class="name">动爻</div><div class="detail">第{gua["dong_yao"]}爻</div></div>
<div class="hex-item"><div class="name">世爻</div><div class="detail">第{hex_info["shi"]}爻</div></div>
<div class="hex-item"><div class="name">应爻</div><div class="detail">第{hex_info["ying"]}爻</div></div>
</div>

<div class="prediction-box">
<h3>五注推荐</h3>
<div style="display:flex;flex-wrap:wrap;gap:8px;justify-content:center">
'''

for i, ticket in enumerate(tickets):
    front_str=' '.join(f'{n:02d}' for n in ticket['front'])
    back_str=' '.join(f'{n:02d}' for n in ticket['back'])
    html+=f'<div class="ticket"><span class="ticket-label">注{i+1}</span><span class="front">{front_str}</span><span class="sep">|</span><span class="back">{back_str}</span></div>'

html+='''
</div>
</div>
</div>
'''

# 版本演进
html+='''
<div class="section">
<h2>版本演进</h2>
<table>
<tr><th>版本</th><th>策略</th><th>前区3+</th><th>前区4+</th><th>后区2</th><th>前3后2</th><th>最高奖项</th></tr>
<tr><td>V169</td><td>分源预测·20注</td><td>70</td><td>3</td><td>59</td><td>1</td><td>六等奖</td></tr>
<tr><td>V171</td><td>双轨增强·30注</td><td>96</td><td>0</td><td>81</td><td>6</td><td>六等奖</td></tr>
<tr><td>V173</td><td>旋转核心·30注</td><td>76</td><td>2</td><td>81</td><td>11</td><td>七等奖</td></tr>
<tr><td>V174</td><td>前后联动·36注</td><td>91</td><td>5</td><td>60</td><td>1</td><td>五等奖</td></tr>
<tr style="background:rgba(247,151,30,0.15)"><td><strong>V175</strong></td><td><strong>混合联动·36注</strong></td><td><strong>91</strong></td><td><strong>5</strong></td><td><strong>91</strong></td><td><strong>10</strong></td><td><strong>五等奖</strong></td></tr>
</table>
</div>
'''

# 国学原理
html+='''
<div class="section">
<h2>国学第一性原理</h2>
<p style="line-height:1.8;color:#bbb">
<strong>《滴天髓》</strong>云："旺者冲衰衰者拔，衰者冲旺旺者发。"<br><br>
<strong>V175 核心原理：</strong><br>
1. <strong>旋转核心</strong>——每注从不同爻位选核心，体现"阴阳相济，刚柔互用"<br>
2. <strong>混合联动</strong>——前区独立预测+后区独立评分+联动匹配，体现"分而治之，合而用之"<br>
3. <strong>四象评分</strong>——世爻(主)+动爻(动)+妻财(财)+官鬼(官)，体现"四象之气，各有所归"<br>
4. <strong>后区三才</strong>——应爻(天)+变卦(地)+月令(人)，体现"三才合一，天人感应"<br><br>
<strong>数据验证：</strong>180期回测中，前区4+命中5注(3期)，后区2命中91注(74期)，<br>
最高奖项五等奖(前4+后1)，距四等奖(前4+后2)仅差一步。
</p>
</div>
'''

html+='''
<div class="section" style="text-align:center;color:#666;font-size:0.85em">
<p>本报告仅供娱乐参考，不构成任何投资建议。</p>
<p>彩票有风险，投注需谨慎。请理性购彩，量力而行。</p>
</div>

</div>
</body>
</html>
'''

with open('/workspace/v175_report.html','w',encoding='utf-8') as f:
    f.write(html)
print("HTML报告已生成: /workspace/v175_report.html")
print(f"下一期预测: {next_period} ({next_date[0]}-{next_date[1]:02d}-{next_date[2]:02d})")
for i,t in enumerate(tickets):
    print(f"  注{i+1}: 前区{t['front']} 后区{t['back']} ({t['strategy']})")
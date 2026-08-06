#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V142 — 历史推演·多维关联模型
====================================

【核心变革 - 从"评分选号"到"模式匹配"】

之前的版本（V133-V141）都是同一个范式：
  1. 给每个号码打分（五行/六亲/权重/频率）
  2. 按分数排序
  3. 选Top N作为"核心池"
  4. 从池子里取号码

这个范式的根本问题：号码是独立评分、独立排序的，号码之间的关联被完全忽略了。
这就是为什么"前区后区就是你的top池子里面的评分"——感觉不对，因为确实不对。

V142 彻底改变范式：
  1. 从最近30-50期历史数据构建"号码关联网络"
  2. 不单独评分，而是评估"完整5数组合"与历史模式的匹配度
  3. 模式匹配的维度：共现关联、区间分布、跨度规律、奇偶比例、遗漏回归
  4. 后区采用"前区联动"——不是独立选后区，而是看前区号码历史上跟哪些后区一起出现

================================================================================
【五大核心维度】
================================================================================

1. 共现关联（权重35%）
   ─────────────────────
   构建35×35共现矩阵，记录每对号码在历史中一起出现的次数。
   选号原则：偏好那些在历史上经常一起出现的号码组合。
   这是对"号码独立评分"范式的根本否定——号码的价值在于它的"关系网络"。

2. 区间分布（权重20%）
   ─────────────────────
   将1-35分为5个区间：[1-7][8-14][15-21][22-28][29-35]
   统计历史中每个区间的号码数量分布模板。
   选号原则：组合的区间分布要匹配历史高频模板。

3. 跨度匹配（权重15%）
   ─────────────────────
   跨度 = max(号码) - min(号码)
   统计历史中跨度的分布。
   选号原则：组合的跨度要落在历史高频跨度范围内。

4. 热号趋势（权重15%）
   ─────────────────────
   最近5-10期出现频率高的号码，权重更高。
   选号原则：保持对近期热号的敏感性。

5. 遗漏回归（权重15%）
   ─────────────────────
   遗漏值越大的号码，越可能"反弹"出现。
   选号原则：适度加入冷号，利用"冷号回补"效应。

================================================================================
【后区联动】
================================================================================
V142的后区不再独立评分，而是：
  1. 统计每个前区号码与哪些后区组合在历史上一起出现
  2. 对一个前区组合，找到"历史上跟这些号码最常一起出现的后区组合"
  3. 这是"前区驱动后区"的原则——后区不是独立选的，而是前区配的

================================================================================
"""

import json, math, sys, random
from collections import Counter
from itertools import combinations

# ============================
# 常量
# ============================

ALL_BACK_PAIRS = [(i,j) for i in range(1,13) for j in range(i+1,13)]

# 5个区间
ZONES = {
    1: range(1, 8),    # 1-7
    2: range(8, 15),   # 8-14
    3: range(15, 22),  # 15-21
    4: range(22, 29),  # 22-28
    5: range(29, 36),  # 29-35
}


# ============================
# V142 主模型类
# ============================

class DltV142:
    """
    V142 — 历史推演·多维关联模型
    
    核心：从"评分选号"到"模式匹配"
    
    V142完全抛弃了"给每个号码打分→取Top N"的范式。
    改为：
      1. 从历史数据构建模式库（共现、区间、跨度、奇偶、遗漏）
      2. 对完整5数组合进行模式匹配评分
      3. 选匹配度最高的5个组合
    """
    
    def __init__(self, history_periods=30):
        self.history_periods = history_periods  # 历史窗口大小
        self.draws = []
    
    def load(self, draws):
        """加载历史开奖数据"""
        self.draws = list(draws)
    
    # ==================================================================
    # 模块一：构建模式库
    # ==================================================================
    
    def build_patterns(self, window):
        """
        从历史窗口构建模式库
        
        参数：
          window: [(period, date, front_list, back_list), ...]
        
        返回：
          patterns: dict
            - cooc: 35×35共现矩阵
            - zone_templates: 区间分布模板频率
            - spans: 跨度分布频率
            - parities: 奇偶分布频率
            - freq: 号码出现频率
            - hot: 热号趋势（最近10期加权）
            - miss: 遗漏值
            - back_assoc: 前区号码→后区组合关联
            - total_hist: 历史总期数
        """
        hist = window[-self.history_periods:] if len(window) > self.history_periods else window
        
        # 1. 共现矩阵 (35×35)
        #    cooc[a][b] = 号码a和b在历史中一起出现的次数
        cooc = [[0] * 35 for _ in range(35)]
        for _, _, front, _ in hist:
            for i in range(5):
                for j in range(i + 1, 5):
                    a, b = front[i] - 1, front[j] - 1
                    cooc[a][b] += 1
                    cooc[b][a] += 1
        
        # 2. 区间分布模板
        zone_templates = Counter()
        for _, _, front, _ in hist:
            zc = [0] * 5
            for n in front:
                for z, r in ZONES.items():
                    if n in r:
                        zc[z - 1] += 1
                        break
            zone_templates[tuple(zc)] += 1
        
        # 3. 跨度分布
        spans = Counter()
        for _, _, front, _ in hist:
            spans[max(front) - min(front)] += 1
        
        # 4. 奇偶分布（前区奇数个数）
        parities = Counter()
        for _, _, front, _ in hist:
            parities[sum(1 for n in front if n % 2 == 1)] += 1
        
        # 5. 号码频率
        freq = Counter()
        for _, _, front, _ in hist:
            for n in front:
                freq[n] += 1
        
        # 6. 遗漏值（距离上次出现的期数）
        miss = [len(window)] * 35
        for i, (_, _, front, _) in enumerate(reversed(window)):
            for n in front:
                miss[n - 1] = min(miss[n - 1], i)
        
        # 7. 热号趋势（最近10期，权重递减）
        hot = Counter()
        for i, (_, _, front, _) in enumerate(reversed(window[-10:])):
            w = 1.0 - i * 0.1  # 最近1.0, 次近0.9, ...
            for n in front:
                hot[n] += w
        
        # 8. 后区关联（前区号码→后区组合）
        back_assoc = {}  # front_num -> Counter of back pairs
        for _, _, front, back in hist:
            bp = tuple(sorted(back))
            for n in front:
                if n not in back_assoc:
                    back_assoc[n] = Counter()
                back_assoc[n][bp] += 1
        
        # 9. 后区组合全局频率
        back_freq = Counter()
        for _, _, _, back in hist:
            back_freq[tuple(sorted(back))] += 1
        
        return {
            'cooc': cooc,
            'zone_templates': zone_templates,
            'spans': spans,
            'parities': parities,
            'freq': freq,
            'hot': hot,
            'miss': miss,
            'back_assoc': back_assoc,
            'back_freq': back_freq,
            'total_hist': len(hist),
        }
    
    # ==================================================================
    # 模块二：5数组合评分
    # ==================================================================
    
    def score_combo(self, combo, patterns):
        """
        对5数组合进行多维模式匹配评分
        
        参数：
          combo: [n1, n2, n3, n4, n5] 排序后的5个前区号码
          patterns: 模式库
        
        返回：
          score: float 0-1
          details: dict 各维度细分
        """
        cooc = patterns['cooc']
        zt = patterns['zone_templates']
        spans = patterns['spans']
        parities = patterns['parities']
        freq = patterns['freq']
        hot = patterns['hot']
        miss = patterns['miss']
        n_hist = patterns['total_hist']
        
        details = {}
        
        # 1. 共现匹配度 (35%)
        # 计算组合内所有号码对的平均共现次数
        # 归一化到[0,1]
        pair_scores = []
        for i in range(5):
            for j in range(i + 1, 5):
                pair_scores.append(cooc[combo[i] - 1][combo[j] - 1])
        max_possible = max(pair_scores) if pair_scores else 1
        # 共现分 = 实际平均共现 / 最大可能共现
        # 但为了让分数更有区分度，使用"非零比例"加权
        nonzero = sum(1 for s in pair_scores if s > 0)
        avg_pair = sum(pair_scores) / max(len(pair_scores), 1)
        cooc_score = (nonzero / len(pair_scores)) * 0.5 + (avg_pair / max(max_possible, 1)) * 0.5
        details['cooc'] = round(cooc_score, 4)
        
        # 2. 区间匹配度 (20%)
        zc = [0] * 5
        for n in combo:
            for z, r in ZONES.items():
                if n in r:
                    zc[z - 1] += 1
                    break
        zt_key = tuple(zc)
        # 该区间模板在历史中出现的频率
        zone_score = zt.get(zt_key, 0) / max(n_hist, 1)
        # 平滑处理：即使没有完全匹配，也看相似度
        if zone_score == 0:
            # 找最相似的模板
            max_sim = 0
            for t, cnt in zt.most_common(5):
                sim = sum(1 for a, b in zip(t, zc) if a == b) / 5
                if sim > max_sim:
                    max_sim = sim
            zone_score = max_sim * 0.3  # 相似模板的折扣
        details['zone'] = round(zone_score, 4)
        
        # 3. 跨度匹配度 (15%)
        span = max(combo) - min(combo)
        # 跨度的频率归一化
        max_span_count = max(spans.values()) if spans else 1
        span_score = spans.get(span, 0) / max_span_count
        # 如果跨度没出现过，找最近跨度
        if span_score == 0:
            nearest = min(spans.keys(), key=lambda s: abs(s - span))
            span_score = (spans.get(nearest, 0) / max_span_count) * 0.5
        details['span'] = round(span_score, 4)
        
        # 4. 热号趋势 (15%)
        max_hot = max(hot.values()) if hot else 1
        hot_score = sum(hot.get(n, 0) for n in combo) / (5 * max_hot)
        details['hot'] = round(hot_score, 4)
        
        # 5. 遗漏回归 (15%)
        # 遗漏值越大越好（冷号回补潜力）
        # 但也不能太大（超过30期几乎不可能）
        miss_score = 0
        for n in combo:
            m = miss[n - 1]
            if m <= 3:
                # 刚出现过的号码，遗漏分低
                miss_score += 0.1
            elif m <= 8:
                # 近期出现过的，中等
                miss_score += 0.3
            elif m <= 15:
                # 中等遗漏，较好
                miss_score += 0.6
            elif m <= 25:
                # 较大遗漏，最好
                miss_score += 1.0
            else:
                # 超大遗漏，可能已死
                miss_score += 0.5
        miss_score = miss_score / 5  # 归一化
        details['miss'] = round(miss_score, 4)
        
        # 综合评分
        weights = [0.35, 0.20, 0.15, 0.15, 0.15]
        final = (
            cooc_score * weights[0] +
            zone_score * weights[1] +
            span_score * weights[2] +
            hot_score * weights[3] +
            miss_score * weights[4]
        )
        
        return final, details
    
    # ==================================================================
    # 模块三：前区组合生成
    # ==================================================================
    
    def generate_front_combos(self, patterns):
        """
        生成5个最优前区组合
        
        策略：
          1. 用共现中心度排序，取Top 15号码作为候选池
          2. 从候选池生成所有C(15,5)=3003个组合
          3. 对每个组合进行模式匹配评分
          4. 选Top 5且满足多样性条件
        
        多样性条件：与已选组合至少有2个不同号码
        """
        cooc = patterns['cooc']
        freq = patterns['freq']
        hot = patterns['hot']
        miss = patterns['miss']
        
        # 1. 综合评分每个号码（但这不是最终评分，只是用于缩小候选池）
        # 综合 = 共现中心度 + 频率 + 热号 + 遗漏潜力
        centrality = []
        for n in range(1, 36):
            cc = sum(cooc[n - 1])  # 共现中心度
            f = freq.get(n, 0)  # 频率
            h = hot.get(n, 0)  # 热号
            m = miss[n - 1]  # 遗漏
            # 遗漏潜力：中等遗漏最好
            if m <= 3:
                mp = 0.1
            elif m <= 8:
                mp = 0.3
            elif m <= 15:
                mp = 0.6
            elif m <= 25:
                mp = 1.0
            else:
                mp = 0.5
            # 综合分（用于缩小候选池，不是最终选号依据）
            total = cc * 0.3 + f * 0.2 + h * 0.2 + mp * 0.3
            centrality.append((total, n))
        
        centrality.sort(key=lambda x: -x[0])
        
        # 2. 取Top 15作为候选池
        top_nums = [n for _, n in centrality[:15]]
        
        # 3. 从候选池生成所有组合并评分
        all_combos = []
        for combo in combinations(top_nums, 5):
            combo = sorted(combo)
            score, details = self.score_combo(combo, patterns)
            all_combos.append((score, combo, details))
        
        # 4. 按评分排序
        all_combos.sort(key=lambda x: -x[0])
        
        # 5. 选Top 5，满足多样性
        selected = []
        for score, combo, details in all_combos:
            if len(selected) >= 5:
                break
            # 多样性：与已选组合至少2个不同
            is_diverse = True
            for _, s_combo, _ in selected:
                diff = len(set(combo) - set(s_combo))
                if diff < 2:
                    is_diverse = False
                    break
            if is_diverse or len(selected) == 0:
                selected.append((score, combo, details))
        
        # 如果候选池不够5个，从全网补充
        if len(selected) < 5:
            # 补充更多号码
            more_nums = [n for _, n in centrality[:20]]
            for combo in combinations(more_nums, 5):
                if len(selected) >= 5:
                    break
                combo = sorted(combo)
                if any(set(combo) == set(s) for _, s, _ in selected):
                    continue
                is_diverse = True
                for _, s_combo, _ in selected:
                    if len(set(combo) - set(s_combo)) < 2:
                        is_diverse = False
                        break
                if is_diverse:
                    score, details = self.score_combo(combo, patterns)
                    selected.append((score, combo, details))
        
        return selected[:5]
    
    # ==================================================================
    # 模块四：后区配对（前区联动）
    # ==================================================================
    
    def select_back_pairs(self, front_combos, patterns):
        """
        为每个前区组合选择后区配对
        
        核心原则：前区驱动后区
        不是独立选后区，而是看前区号码历史上跟哪些后区一起出现
        
        策略：
          1. 对每个前区组合，计算所有后区组合的关联分
          2. 关联分 = 前区号码与该后区组合的历史共现次数
          3. 选关联分最高的后区组合
          4. 5注使用5个不同后区组合（避免重复）
        """
        back_assoc = patterns['back_assoc']
        back_freq = patterns['back_freq']
        total_hist = patterns['total_hist']
        
        # 全局后区频率归一化
        max_bf = max(back_freq.values()) if back_freq else 1
        
        used_pairs = set()
        result = []
        
        for combo in front_combos:
            pair_scores = []
            
            # 对所有可能的后区组合评分
            for bp_tuple in ALL_BACK_PAIRS:
                score = 0
                
                # 1. 前区关联分：每个前区号码与这个后区组合的历史共现
                for n in combo:
                    score += back_assoc.get(n, Counter()).get(bp_tuple, 0)
                
                # 2. 全局频率分：这个后区组合本身的历史出现频率
                score += back_freq.get(bp_tuple, 0) * 0.5
                
                # 3. 多样性惩罚：已经用过的后区组合减分
                if bp_tuple in used_pairs:
                    score *= 0.3
                
                pair_scores.append((score, list(bp_tuple)))
            
            pair_scores.sort(key=lambda x: -x[0])
            
            # 取最佳
            best = pair_scores[0][1]
            used_pairs.add(tuple(best))
            result.append(best)
        
        return result
    
    # ==================================================================
    # 模块五：主预测
    # ==================================================================
    
    def predict(self, window, date, period, **kw):
        """
        V142 主预测：基于历史模式匹配
        
        流程：
          1. 从历史窗口构建模式库
          2. 生成5个最优前区组合（模式匹配）
          3. 为每个前区组合配后区（前区联动）
          4. 返回5注完整预测
        """
        year, month, day = date
        
        # 1. 构建模式库
        patterns = self.build_patterns(window)
        
        # 2. 生成前区组合
        front_selected = self.generate_front_combos(patterns)
        
        # 3. 提取前区组合
        front_combos = [combo for _, combo, _ in front_selected]
        front_scores = [score for score, _, _ in front_selected]
        front_details = [details for _, _, details in front_selected]
        
        # 4. 后区配对
        back_pairs = self.select_back_pairs(front_combos, patterns)
        
        # 5. 构建tickets
        tickets = []
        for i, combo in enumerate(front_combos):
            bp = back_pairs[i] if i < len(back_pairs) else [1, 2]
            tickets.append({
                'front': sorted(combo),
                'back': list(bp),
                'score': round(front_scores[i], 4),
                'details': front_details[i],
                'strategy': f'V142历史推演-注{i+1}',
            })
        
        # 热号统计
        hot_nums = [n for n, _ in Counter(patterns['hot']).most_common(10)]
        
        return {
            'period': period,
            'date': list(date),
            'model': 'V142',
            'patterns': {
                'total_hist': patterns['total_hist'],
                'top_zone_templates': patterns['zone_templates'].most_common(3),
                'top_span': patterns['spans'].most_common(3),
                'hot_nums': hot_nums,
            },
            'tickets': tickets,
        }
    
    # ==================================================================
    # 回测
    # ==================================================================
    
    def backtest(self):
        """
        V142 回测
        与V141回测框架兼容，但预测逻辑完全基于V142的历史模式匹配
        """
        ws = 25  # 最小窗口
        n = len(self.draws)
        
        tfh = 0  # 总前区命中
        tbh = 0  # 总后区命中
        tt = 0   # 总注数
        pc = Counter()  # 奖项计数
        tpc = Counter()  # 每期奖项计数
        fhd = Counter()  # 前区命中分布
        bhd = Counter()  # 后区命中分布
        all_r = []
        
        prize_n = {
            1: '一等奖', 2: '二等奖', 3: '三等奖', 4: '四等奖',
            5: '五等奖', 6: '六等奖', 7: '七等奖', 8: '八等奖', 9: '九等奖',
        }
        
        front3plus_back2 = 0
        front3plus_total = 0
        front4plus_total = 0
        back2_total = 0
        
        # 模式匹配统计
        pattern_hits = {
            'cooc': 0, 'zone': 0, 'span': 0, 'hot': 0, 'miss': 0,
        }
        pattern_total = 0
        
        for i in range(ws, n):
            w = self.draws[:i]
            t = self.draws[i]
            per, date, af, ab = t
            
            sys.stdout.write(f"  {per}...")
            sys.stdout.flush()
            
            try:
                pred = self.predict(w, date, per)
            except Exception as e:
                print(f"  {per} 错误: {e}")
                continue
            
            bf = 0  # 最好前区
            bb = 0  # 最好后区
            bpl = 0  # 最好奖项级别
            bpr = '无奖'
            pfh = 0  # 期前区命中
            pbh = 0  # 期后区命中
            period_has_3plus = False
            period_has_back2 = False
            period_has_prize = False
            tr = []
            
            # 当期最佳模式匹配分
            best_pattern_score = 0
            
            for ti_idx, ticket in enumerate(pred['tickets']):
                pf = ticket['front']
                pb = ticket['back']
                fm = sorted(set(pf) & set(af))
                bm = sorted(set(pb) & set(ab))
                nf = len(fm)
                nb = len(bm)
                tt += 1
                tfh += nf
                tbh += nb
                pfh += nf
                pbh += nb
                fhd[nf] += 1
                bhd[nb] += 1
                if nf > bf:
                    bf = nf
                if nb > bb:
                    bb = nb
                if nf >= 3:
                    period_has_3plus = True
                    front3plus_total += 1
                if nb == 2:
                    period_has_back2 = True
                    back2_total += 1
                if nf >= 4:
                    front4plus_total += 1
                
                # 跟踪模式匹配分
                if 'score' in ticket:
                    best_pattern_score = max(best_pattern_score, ticket['score'])
                
                # 奖项判定
                pl = 0
                pn = '无奖'
                if nf == 5 and nb == 2:
                    pl = 1
                    pn = '一等奖'
                elif nf == 5 and nb == 1:
                    pl = 2
                    pn = '二等奖'
                elif nf == 5 and nb == 0:
                    pl = 3
                    pn = '三等奖'
                elif nf == 4 and nb == 2:
                    pl = 4
                    pn = '四等奖'
                elif nf == 4 and nb == 1:
                    pl = 5
                    pn = '五等奖'
                elif nf == 3 and nb == 2:
                    pl = 6
                    pn = '六等奖'
                elif nf == 4 and nb == 0:
                    pl = 7
                    pn = '七等奖'
                elif (nf == 3 and nb == 1) or (nf == 2 and nb == 2):
                    pl = 8
                    pn = '八等奖'
                elif (nf == 3 and nb == 0) or (nf == 1 and nb == 2) or (nf == 2 and nb == 1) or (nf == 0 and nb == 2):
                    pl = 9
                    pn = '九等奖'
                
                if pl > 0 and pl <= bpl:
                    bpl = pl
                    bpr = pn
                    period_has_prize = True
                
                tr.append({
                    'front_pred': pf,
                    'back_pred': pb,
                    'front_hit': list(fm),
                    'back_hit': list(bm),
                    'front_hit_n': nf,
                    'back_hit_n': nb,
                    'prize_level': pl,
                    'prize_name': pn,
                    'score': ticket.get('score', 0),
                    'details': ticket.get('details', {}),
                    'strategy': ticket.get('strategy', ''),
                })
            
            if bpl > 0:
                pc[bpl] += 1
                tpc[per] = {'level': bpl, 'name': bpr, 'hits': (bf, bb)}
            
            if bf >= 3 and bb == 2:
                front3plus_back2 += 1
            
            all_r.append({
                'period': per,
                'date': list(date),
                'actual_front': af,
                'actual_back': ab,
                'best_hits': (bf, bb),
                'best_prize': bpl,
                'best_prize_name': bpr,
                'has_prize': bpl > 0,
                'has_3plus': period_has_3plus,
                'has_back2': period_has_back2,
                'front_hits': pfh,
                'back_hits': pbh,
                'tickets': tr,
                'best_pattern_score': best_pattern_score,
            })
        
        # 汇总
        n_periods = len(all_r)
        avg_f = tfh / max(tt, 1)
        avg_b = tbh / max(tt, 1)
        avg_f_per_period = sum(r['front_hits'] for r in all_r) / max(n_periods, 1)
        avg_b_per_period = sum(r['back_hits'] for r in all_r) / max(n_periods, 1)
        
        # 奖级统计
        prize_counts = {}
        for level in range(1, 10):
            prize_counts[str(level)] = pc.get(level, 0)
        prize_counts['无奖'] = n_periods - sum(pc.values())
        
        # 前区命中率
        front_hit_rate = {
            '0': sum(1 for r in all_r if r['best_hits'][0] == 0),
            '1': sum(1 for r in all_r if r['best_hits'][0] == 1),
            '2': sum(1 for r in all_r if r['best_hits'][0] == 2),
            '3': sum(1 for r in all_r if r['best_hits'][0] == 3),
            '4': sum(1 for r in all_r if r['best_hits'][0] == 4),
            '5': sum(1 for r in all_r if r['best_hits'][0] == 5),
        }
        
        # 后区命中率
        back_hit_rate = {
            '0': sum(1 for r in all_r if r['best_hits'][1] == 0),
            '1': sum(1 for r in all_r if r['best_hits'][1] == 1),
            '2': sum(1 for r in all_r if r['best_hits'][1] == 2),
        }
        
        summary = {
            'total_periods': n_periods,
            'total_tickets': tt,
            'avg_front_hits_per_ticket': round(avg_f, 4),
            'avg_back_hits_per_ticket': round(avg_b, 4),
            'avg_front_hits_per_period': round(avg_f_per_period, 4),
            'avg_back_hits_per_period': round(avg_b_per_period, 4),
            'front_hit_period_distribution': front_hit_rate,
            'back_hit_period_distribution': back_hit_rate,
            'front3plus_tickets': front3plus_total,
            'front4plus_tickets': front4plus_total,
            'back2_tickets': back2_total,
            'front3plus_back2_periods': front3plus_back2,
            'prize_counts': prize_counts,
        }
        
        return {
            'summary': summary,
            'results': all_r,
            'prize_counts': pc,
            'period_prizes': tpc,
        }


# ============================
# 主程序
# ============================

if __name__ == '__main__':
    with open('/workspace/all_draws_extracted.json') as f:
        data = json.load(f)
    
    draws = [(d['period'], tuple(d['date']), d['front'], d['back']) for d in data]
    print(f"加载 {len(draws)} 期数据")
    
    p = DltV142(history_periods=30)
    p.load(draws)
    
    print("\n" + "=" * 70)
    print("V142 回测开始")
    print("=" * 70)
    print("V142 = 历史推演·多维关联模型")
    print("核心：从'评分选号'到'模式匹配'")
    print("1. 共现矩阵 (35×35) - 号码关联网络")
    print("2. 区间分布模板 - 5区间历史模式")
    print("3. 跨度匹配 - 历史跨度规律")
    print("4. 热号趋势 - 近期频繁号码")
    print("5. 遗漏回归 - 冷号回补效应")
    print("=" * 70)
    
    r = p.backtest()
    
    with open('/workspace/batch_v142_results.json', 'w', encoding='utf-8') as f:
        json.dump(r, f, ensure_ascii=False, indent=2)
    
    s = r['summary']
    print("\n" + "=" * 70)
    print("V142 关键指标")
    print("=" * 70)
    print(f"回测期数: {s['total_periods']}")
    print(f"总注数: {s['total_tickets']}")
    print(f"平均前区命中/注: {s['avg_front_hits_per_ticket']}")
    print(f"平均后区命中/注: {s['avg_back_hits_per_ticket']}")
    print(f"平均前区命中/期: {s['avg_front_hits_per_period']}")
    print(f"平均后区命中/期: {s['avg_back_hits_per_period']}")
    print(f"前区3+命中注数: {s['front3plus_tickets']}")
    print(f"前区4+命中注数: {s['front4plus_tickets']}")
    print(f"后区2命中注数: {s['back2_tickets']}")
    print(f"前区3+后区2同时出现期数: {s['front3plus_back2_periods']}")
    print()
    print("前区命中分布(期):")
    for k in ['0','1','2','3','4','5']:
        print(f"  命中{k}个: {s['front_hit_period_distribution'].get(k, 0)}期")
    print()
    print("后区命中分布(期):")
    for k in ['0','1','2']:
        print(f"  命中{k}个: {s['back_hit_period_distribution'].get(k, 0)}期")
    print()
    print("奖项统计:")
    prize_names = {1:'一等奖',2:'二等奖',3:'三等奖',4:'四等奖',5:'五等奖',
                   6:'六等奖',7:'七等奖',8:'八等奖',9:'九等奖'}
    for level in range(1, 10):
        cnt = s['prize_counts'].get(str(level), 0)
        if cnt > 0:
            print(f"  {prize_names[level]}: {cnt}次")
    print(f"  无奖: {s['prize_counts'].get('无奖', 0)}期")
    print()
    print("三+等奖及以上合计:", sum(v for k, v in s['prize_counts'].items() if k.isdigit() and int(k) <= 4))
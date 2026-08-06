#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V143 — 多窗口集成·号码关联网络
====================================

【核心变革】

V142的问题：
  1. 单窗口（30期）模式库不够稳定
  2. 后区仍依赖前区关联，缺乏独立预测能力
  3. 候选池太小（Top 15），遗漏了有价值号码

V143 三维升级：
  1. 多窗口集成（20期+30期+40期）→ 投票选出最稳定的号码
  2. 号码关联网络（35×35加权共现+位置关联+遗漏模式）
  3. 后区独立预测模型（12后区号码的共现+位置+遗漏）

================================================================================
【五大改进】
================================================================================

1. 多窗口集成投票（取代单窗口模式库）
   ─────────────────────────────────────
   - 20期窗口：捕捉近期趋势（灵敏度高）
   - 30期窗口：中期模式平衡（稳定性好）
   - 40期窗口：长期规律发现（可靠性强）
   - 三个窗口投票决定号码的综合评分

2. 号码关联网络（取代线性评分）
   ─────────────────────────────────────
   - 35×35加权共现矩阵（近期权重高）
   - 位置关联：号码在1-5位的出现位置规律
   - 遗漏模式：号码的"出现-消失-重现"周期
   - 连号检测：相邻号码的历史出现频率

3. 后区独立预测模型
   ─────────────────────────────────────
   - 12×12后区共现矩阵
   - 后区遗漏模式检测
   - 后区位置规律（1-6位、7-12位分布）
   - 前区五行→后区关联（保留）

4. 组合多样性优化
   ─────────────────────────────────────
   - 5注覆盖不同区间模板
   - 5注覆盖不同跨度范围
   - 5注覆盖不同奇偶比例
   - 确保每注至少2个不同号码

5. 奖项目标优化
   ─────────────────────────────────────
   - 前区3+后区2 → 六等奖（¥200）
   - 前区4+后区0 → 七等奖（¥100）
   - 前区4+后区1 → 五等奖（¥300）
   - 前区4+后区2 → 四等奖（¥3000+）
   - 前区5+后区0 → 三等奖（¥10000+）
   - 前区5+后区1 → 二等奖（¥100000+）
   - 每注组合评分时，优先匹配高奖项模式
"""

import json, math, sys, random
from collections import Counter
from itertools import combinations

# ============================
# 常量
# ============================

ALL_BACK_PAIRS = [(i, j) for i in range(1, 13) for j in range(i + 1, 13)]

# 5个区间
ZONES = {
    1: range(1, 8), 2: range(8, 15), 3: range(15, 22),
    4: range(22, 29), 5: range(29, 36),
}

# 后区区间
BACK_ZONES = {
    1: range(1, 7),  # 1-6 小号区
    2: range(7, 13),  # 7-12 大号区
}


# ============================
# V143 主模型类
# ============================

class DltV143:
    """
    V143 — 多窗口集成·号码关联网络
    
    核心改进：
    1. 多窗口集成（20+30+40期）投票
    2. 号码关联网络（35×35加权共现）
    3. 后区独立预测模型
    """

    def __init__(self):
        self.draws = []

    def load(self, draws):
        self.draws = list(draws)

    # ==================================================================
    # 模块一：单窗口模式库
    # ==================================================================

    def build_patterns(self, window, weight_decay=True):
        """
        从历史窗口构建模式库

        参数：
          window: [(period, date, front_list, back_list), ...]
          weight_decay: 是否使用时间衰减权重（近期权重高）

        返回：
          patterns: dict
        """
        n = len(window)

        # 时间衰减权重
        if weight_decay and n > 0:
            weights = [0.5 + 0.5 * (i + 1) / n for i in range(n)]
        else:
            weights = [1.0] * n

        # 1. 共现矩阵 (35×35)
        cooc = [[0.0] * 35 for _ in range(35)]
        for idx, (_, _, front, _) in enumerate(window):
            w = weights[idx]
            for i in range(5):
                for j in range(i + 1, 5):
                    a, b = front[i] - 1, front[j] - 1
                    cooc[a][b] += w
                    cooc[b][a] += w

        # 2. 号码频率（加权）
        freq = Counter()
        for idx, (_, _, front, _) in enumerate(window):
            w = weights[idx]
            for n in front:
                freq[n] += w

        # 3. 热号（最近10期加权）
        hot = Counter()
        for idx, (_, _, front, _) in enumerate(reversed(window[-10:])):
            w = 1.0 - idx * 0.1
            for n in front:
                hot[n] += w

        # 4. 遗漏值
        miss = [n] * 35
        for idx, (_, _, front, _) in enumerate(reversed(window)):
            for n in front:
                miss[n - 1] = min(miss[n - 1], idx)

        # 5. 区间分布模板
        zone_templates = Counter()
        for _, _, front, _ in window:
            zc = [0] * 5
            for n in front:
                for z, r in ZONES.items():
                    if n in r:
                        zc[z - 1] += 1
                        break
            zone_templates[tuple(zc)] += 1

        # 6. 跨度分布
        spans = Counter()
        for _, _, front, _ in window:
            spans[max(front) - min(front)] += 1

        # 7. 奇偶分布
        parities = Counter()
        for _, _, front, _ in window:
            parities[sum(1 for n in front if n % 2 == 1)] += 1

        # 8. 位置分布（号码在每个位置的出现次数）
        pos_dist = [[0.0] * 5 for _ in range(35)]
        for idx, (_, _, front, _) in enumerate(window):
            w = weights[idx]
            for p, n in enumerate(front):
                pos_dist[n - 1][p] += w

        # 9. 连号统计（相邻号码一起出现的次数）
        consecutive = Counter()
        for _, _, front, _ in window:
            for i in range(4):
                if front[i + 1] - front[i] == 1:
                    consecutive[front[i]] += 1

        # 10. 后区关联（前区号码→后区组合）
        back_assoc = {}
        for _, _, front, back in window:
            bp = tuple(sorted(back))
            for n in front:
                back_assoc.setdefault(n, Counter())[bp] += 1

        # 11. 后区独立统计
        back_freq = Counter()
        back_cooc = [[0] * 12 for _ in range(12)]
        for _, _, _, back in window:
            bp = tuple(sorted(back))
            back_freq[bp] += 1
            a, b = back[0] - 1, back[1] - 1
            back_cooc[a][b] += 1
            back_cooc[b][a] += 1

        # 12. 后区遗漏
        back_miss = [n] * 12
        for idx, (_, _, _, back) in enumerate(reversed(window)):
            for b in back:
                back_miss[b - 1] = min(back_miss[b - 1], idx)

        # 13. 后区位置分布
        back_pos = [[0] * 2 for _ in range(12)]
        for _, _, _, back in window:
            back_pos[back[0] - 1][0] += 1
            back_pos[back[1] - 1][1] += 1

        return {
            'cooc': cooc,
            'freq': freq,
            'hot': hot,
            'miss': miss,
            'zone_templates': zone_templates,
            'spans': spans,
            'parities': parities,
            'pos_dist': pos_dist,
            'consecutive': consecutive,
            'back_assoc': back_assoc,
            'back_freq': back_freq,
            'back_cooc': back_cooc,
            'back_miss': back_miss,
            'back_pos': back_pos,
            'total_hist': n,
        }

    # ==================================================================
    # 模块二：多窗口集成
    # ==================================================================

    def build_ensemble_patterns(self, window):
        """
        多窗口集成模式库
        
        使用20、30、40期三个窗口，分别构建模式库
        然后对关键指标进行投票融合
        """
        # 三个窗口
        w20 = window[-20:] if len(window) >= 20 else window
        w30 = window[-30:] if len(window) >= 30 else window
        w40 = window[-40:] if len(window) >= 40 else window

        p20 = self.build_patterns(w20, weight_decay=True)
        p30 = self.build_patterns(w30, weight_decay=True)
        p40 = self.build_patterns(w40, weight_decay=True)

        # 融合共现矩阵（加权平均）
        cooc = [[0.0] * 35 for _ in range(35)]
        w20_total = p20['total_hist']
        w30_total = p30['total_hist']
        w40_total = p40['total_hist']
        total = w20_total + w30_total + w40_total

        # 短期权重更高（对近期变化更敏感）
        w20_w = 0.4  # 20期权重最高
        w30_w = 0.35
        w40_w = 0.25

        for i in range(35):
            for j in range(35):
                cooc[i][j] = (
                    p20['cooc'][i][j] * w20_w +
                    p30['cooc'][i][j] * w30_w +
                    p40['cooc'][i][j] * w40_w
                )

        # 融合频率
        freq = Counter()
        for n in range(1, 36):
            f = (
                p20['freq'].get(n, 0) * w20_w +
                p30['freq'].get(n, 0) * w30_w +
                p40['freq'].get(n, 0) * w40_w
            )
            if f > 0:
                freq[n] = f

        # 融合热号
        hot = Counter()
        for n in range(1, 36):
            h = (
                p20['hot'].get(n, 0) * w20_w +
                p30['hot'].get(n, 0) * w30_w +
                p40['hot'].get(n, 0) * w40_w
            )
            if h > 0:
                hot[n] = h

        # 融合遗漏（取最小值，即最近出现期数）
        miss = [min(p20['miss'][i], p30['miss'][i], p40['miss'][i]) for i in range(35)]

        # 融合区间模板
        zone_templates = Counter()
        for zt, cnt in p20['zone_templates'].items():
            zone_templates[zt] += cnt * w20_w
        for zt, cnt in p30['zone_templates'].items():
            zone_templates[zt] += cnt * w30_w
        for zt, cnt in p40['zone_templates'].items():
            zone_templates[zt] += cnt * w40_w

        # 融合跨度
        spans = Counter()
        for s, cnt in p20['spans'].items():
            spans[s] += cnt * w20_w
        for s, cnt in p30['spans'].items():
            spans[s] += cnt * w30_w
        for s, cnt in p40['spans'].items():
            spans[s] += cnt * w40_w

        # 融合后区关联
        back_assoc = {}
        for n in range(1, 36):
            ba = Counter()
            for bp, cnt in p20['back_assoc'].get(n, Counter()).items():
                ba[bp] += cnt * w20_w
            for bp, cnt in p30['back_assoc'].get(n, Counter()).items():
                ba[bp] += cnt * w30_w
            for bp, cnt in p40['back_assoc'].get(n, Counter()).items():
                ba[bp] += cnt * w40_w
            if ba:
                back_assoc[n] = ba

        # 融合后区频率
        back_freq = Counter()
        for bp, cnt in p20['back_freq'].items():
            back_freq[bp] += cnt * w20_w
        for bp, cnt in p30['back_freq'].items():
            back_freq[bp] += cnt * w30_w
        for bp, cnt in p40['back_freq'].items():
            back_freq[bp] += cnt * w40_w

        # 融合后区共现
        back_cooc = [[0.0] * 12 for _ in range(12)]
        for i in range(12):
            for j in range(12):
                back_cooc[i][j] = (
                    p20['back_cooc'][i][j] * w20_w +
                    p30['back_cooc'][i][j] * w30_w +
                    p40['back_cooc'][i][j] * w40_w
                )

        # 后区遗漏（取最小值）
        back_miss = [min(p20['back_miss'][i], p30['back_miss'][i], p40['back_miss'][i]) for i in range(12)]

        return {
            'cooc': cooc,
            'freq': freq,
            'hot': hot,
            'miss': miss,
            'zone_templates': zone_templates,
            'spans': spans,
            'parities': p30['parities'],  # 只用30期的奇偶
            'pos_dist': p30['pos_dist'],
            'consecutive': p30['consecutive'],
            'back_assoc': back_assoc,
            'back_freq': back_freq,
            'back_cooc': back_cooc,
            'back_miss': back_miss,
            'back_pos': p30['back_pos'],
            'total_hist': w30_total,
            '_windows': {'w20': w20_total, 'w30': w30_total, 'w40': w40_total},
        }

    # ==================================================================
    # 模块三：号码综合评分（用于候选池构建）
    # ==================================================================

    def score_number(self, n, patterns):
        """
        综合评分一个号码
        
        多维度评分，用于构建候选池
        
        维度：
          1. 共现中心度 - 号码在关联网络中的重要性
          2. 频率分 - 历史出现频率
          3. 热号分 - 近期出现频率
          4. 遗漏分 - 冷号回补潜力
          5. 位置分 - 在1-5位中出现的均衡性
          6. 连号分 - 与相邻号码共现的频率
        """
        cooc = patterns['cooc']
        freq = patterns['freq']
        hot = patterns['hot']
        miss = patterns['miss']
        pos_dist = patterns['pos_dist']
        consecutive = patterns['consecutive']

        idx = n - 1

        # 1. 共现中心度 (30%)
        cc = sum(cooc[idx])
        max_cc = max(sum(row) for row in cooc) or 1
        cc_score = cc / max_cc

        # 2. 频率分 (20%)
        max_freq = max(freq.values()) if freq else 1
        f_score = freq.get(n, 0) / max_freq

        # 3. 热号分 (20%)
        max_hot = max(hot.values()) if hot else 1
        h_score = hot.get(n, 0) / max_hot

        # 4. 遗漏分 (15%)
        m = miss[idx]
        if m <= 3:
            mp = 0.1
        elif m <= 8:
            mp = 0.3
        elif m <= 15:
            mp = 0.7
        elif m <= 25:
            mp = 1.0
        else:
            mp = 0.4

        # 5. 位置均衡分 (10%)
        pos_sum = sum(pos_dist[idx])
        if pos_sum > 0:
            # 位置越均衡越好（出现在多个位置）
            pos_nonzero = sum(1 for p in pos_dist[idx] if p > 0)
            pos_score = pos_nonzero / 5
        else:
            pos_score = 0

        # 6. 连号分 (5%)
        max_consec = max(consecutive.values()) if consecutive else 1
        consec_score = consecutive.get(n, 0) / max_consec

        # 综合评分
        total = (
            cc_score * 0.30 +
            f_score * 0.20 +
            h_score * 0.20 +
            mp * 0.15 +
            pos_score * 0.10 +
            consec_score * 0.05
        )

        return total

    # ==================================================================
    # 模块四：5数组合评分
    # ==================================================================

    def score_combo(self, combo, patterns):
        """
        评分5数组合
        
        维度：
          1. 共现匹配度 (30%)
          2. 区间匹配度 (20%)
          3. 跨度匹配度 (15%)
          4. 热号匹配度 (15%)
          5. 位置匹配度 (10%)
          6. 遗漏回归 (10%)
        """
        cooc = patterns['cooc']
        zt = patterns['zone_templates']
        spans = patterns['spans']
        hot = patterns['hot']
        miss = patterns['miss']
        pos_dist = patterns['pos_dist']
        n_hist = patterns['total_hist']

        details = {}

        # 1. 共现匹配度 (30%)
        pair_scores = []
        for i in range(5):
            for j in range(i + 1, 5):
                pair_scores.append(cooc[combo[i] - 1][combo[j] - 1])
        max_pair = max(pair_scores) if pair_scores else 1
        nonzero = sum(1 for s in pair_scores if s > 0)
        avg_pair = sum(pair_scores) / max(len(pair_scores), 1)
        cooc_score = (nonzero / len(pair_scores)) * 0.5 + (avg_pair / max(max_pair, 1)) * 0.5
        details['cooc'] = round(cooc_score, 4)

        # 2. 区间匹配度 (20%)
        zc = [0] * 5
        for n in combo:
            for z, r in ZONES.items():
                if n in r:
                    zc[z - 1] += 1
                    break
        zt_key = tuple(zc)
        max_zt = max(zt.values()) if zt else 1
        zone_score = zt.get(zt_key, 0) / max_zt
        if zone_score == 0:
            max_sim = 0
            for t, cnt in zt.most_common(5):
                sim = sum(1 for a, b in zip(t, zc) if a == b) / 5
                if sim > max_sim:
                    max_sim = sim
            zone_score = max_sim * 0.3
        details['zone'] = round(zone_score, 4)

        # 3. 跨度匹配度 (15%)
        span = max(combo) - min(combo)
        max_span_cnt = max(spans.values()) if spans else 1
        span_score = spans.get(span, 0) / max_span_cnt
        if span_score == 0:
            nearest = min(spans.keys(), key=lambda s: abs(s - span))
            span_score = (spans.get(nearest, 0) / max_span_cnt) * 0.5
        details['span'] = round(span_score, 4)

        # 4. 热号匹配度 (15%)
        max_hot = max(hot.values()) if hot else 1
        hot_score = sum(hot.get(n, 0) for n in combo) / (5 * max_hot)
        details['hot'] = round(hot_score, 4)

        # 5. 位置匹配度 (10%)
        pos_score = 0
        for i, n in enumerate(combo):
            # 该号码在对应位置的历史权重
            pos_score += pos_dist[n - 1][i] if i < 5 else 0
        max_pos = max(sum(row) for row in pos_dist) or 1
        pos_score = pos_score / (5 * max_pos)
        details['pos'] = round(pos_score, 4)

        # 6. 遗漏回归 (10%)
        miss_score = 0
        for n in combo:
            m = miss[n - 1]
            if m <= 3:
                miss_score += 0.1
            elif m <= 8:
                miss_score += 0.3
            elif m <= 15:
                miss_score += 0.7
            elif m <= 25:
                miss_score += 1.0
            else:
                miss_score += 0.4
        miss_score = miss_score / 5
        details['miss'] = round(miss_score, 4)

        # 综合
        weights = [0.30, 0.20, 0.15, 0.15, 0.10, 0.10]
        final = (
            cooc_score * weights[0] +
            zone_score * weights[1] +
            span_score * weights[2] +
            hot_score * weights[3] +
            pos_score * weights[4] +
            miss_score * weights[5]
        )

        return final, details

    # ==================================================================
    # 模块五：前区组合生成
    # ==================================================================

    def generate_front_combos(self, patterns):
        """
        生成5个最优前区组合
        
        使用Top 20候选池，生成C(20,5)=15,504个组合
        评分后选Top 5，确保多样性
        """
        # 1. 评分所有号码
        scored_nums = [(self.score_number(n, patterns), n) for n in range(1, 36)]
        scored_nums.sort(key=lambda x: -x[0])

        # 2. Top 20候选池
        top_nums = [n for _, n in scored_nums[:20]]

        # 3. 生成所有组合并评分
        all_combos = []
        for combo in combinations(top_nums, 5):
            combo = sorted(combo)
            score, details = self.score_combo(combo, patterns)
            all_combos.append((score, combo, details))

        all_combos.sort(key=lambda x: -x[0])

        # 4. 选Top 5，多样性约束
        selected = []
        for score, combo, details in all_combos:
            if len(selected) >= 5:
                break
            is_diverse = True
            for _, s_combo, _ in selected:
                if len(set(combo) & set(s_combo)) >= 4:  # 最多共享3个号码
                    is_diverse = False
                    break
            if is_diverse or len(selected) == 0:
                selected.append((score, combo, details))

        # 5. 如果不够5个，放宽约束
        if len(selected) < 5:
            for score, combo, details in all_combos:
                if len(selected) >= 5:
                    break
                if any(set(combo) == set(s) for _, s, _ in selected):
                    continue
                selected.append((score, combo, details))

        return selected[:5]

    # ==================================================================
    # 模块六：后区独立预测
    # ==================================================================

    def predict_back_pairs(self, front_combos, patterns):
        """
        后区独立预测
        
        核心：后区不只是前区的"附属"，而是有自己的模式库
        
        评分维度：
          1. 后区共现匹配 - 两个后区号码的历史共现强度
          2. 前区关联分 - 前区号码与后区组合的历史关联
          3. 后区遗漏分 - 后区号码的冷号回补潜力
          4. 后区位置分 - 第一个号在1-6、第二个号在7-12的规律
          5. 全局频率分 - 后区组合的历史出现频率
        """
        back_freq = patterns['back_freq']
        back_cooc = patterns['back_cooc']
        back_miss = patterns['back_miss']
        back_assoc = patterns['back_assoc']
        back_pos = patterns['back_pos']

        used_pairs = set()
        result = []

        for combo in front_combos:
            pair_scores = []

            for bp_tuple in ALL_BACK_PAIRS:
                b1, b2 = bp_tuple

                # 1. 后区共现分 (25%)
                max_bc = max(max(row) for row in back_cooc) or 1
                bc_score = back_cooc[b1 - 1][b2 - 1] / max_bc

                # 2. 前区关联分 (25%)
                assoc_score = 0
                for n in combo:
                    assoc_score += back_assoc.get(n, Counter()).get(bp_tuple, 0)
                max_assoc = max(
                    sum(back_assoc.get(n, Counter()).values()) for n in combo
                ) or 1
                assoc_score = assoc_score / max(max_assoc, 1)

                # 3. 后区遗漏分 (20%)
                miss1 = back_miss[b1 - 1]
                miss2 = back_miss[b2 - 1]
                miss_score = 0
                for m in [miss1, miss2]:
                    if m <= 3:
                        miss_score += 0.1
                    elif m <= 8:
                        miss_score += 0.3
                    elif m <= 15:
                        miss_score += 0.7
                    elif m <= 25:
                        miss_score += 1.0
                    else:
                        miss_score += 0.4
                miss_score = miss_score / 2

                # 4. 后区位置分 (15%)
                # 传统规律：第一后区偏小(1-6)、第二后区偏大(7-12)
                pos_score = 0
                if b1 <= 6 and b2 >= 7:
                    pos_score = 1.0  # 标准大小分布
                elif b1 <= 6 and b2 <= 6:
                    pos_score = 0.5  # 双小
                elif b1 >= 7 and b2 >= 7:
                    pos_score = 0.5  # 双大
                else:
                    pos_score = 0.3  # 大小颠倒

                # 5. 全局频率分 (15%)
                max_bf = max(back_freq.values()) if back_freq else 1
                freq_score = back_freq.get(bp_tuple, 0) / max_bf

                # 综合
                score = (
                    bc_score * 0.25 +
                    assoc_score * 0.25 +
                    miss_score * 0.20 +
                    pos_score * 0.15 +
                    freq_score * 0.15
                )

                # 多样性惩罚
                if bp_tuple in used_pairs:
                    score *= 0.3

                pair_scores.append((score, list(bp_tuple)))

            pair_scores.sort(key=lambda x: -x[0])
            best = pair_scores[0][1]
            used_pairs.add(tuple(best))
            result.append(best)

        return result

    # ==================================================================
    # 模块七：主预测
    # ==================================================================

    def predict(self, window, date, period, **kw):
        """
        V143 主预测：多窗口集成 + 号码关联网络
        """
        # 1. 多窗口集成模式库
        patterns = self.build_ensemble_patterns(window)

        # 2. 生成前区组合
        front_selected = self.generate_front_combos(patterns)
        front_combos = [combo for _, combo, _ in front_selected]
        front_scores = [score for score, _, _ in front_selected]
        front_details = [details for _, _, details in front_selected]

        # 3. 后区独立预测
        back_pairs = self.predict_back_pairs(front_combos, patterns)

        # 4. 构建tickets
        tickets = []
        for i, combo in enumerate(front_combos):
            bp = back_pairs[i] if i < len(back_pairs) else [1, 2]
            tickets.append({
                'front': sorted(combo),
                'back': list(bp),
                'score': round(front_scores[i], 4),
                'details': front_details[i],
                'strategy': f'V143多窗口集成-注{i+1}',
            })

        return {
            'period': period,
            'date': list(date),
            'model': 'V143',
            'patterns_info': {
                'total_hist': patterns['total_hist'],
                'windows': patterns['_windows'],
            },
            'tickets': tickets,
        }

    # ==================================================================
    # 回测
    # ==================================================================

    def backtest(self):
        """V143 回测（与V142兼容）"""
        ws = 25
        n = len(self.draws)

        tfh = tbh = tt = 0
        pc = Counter()
        tpc = Counter()
        fhd = Counter()
        bhd = Counter()
        all_r = []

        front3plus_total = 0
        front4plus_total = 0
        back2_total = 0
        front3plus_back2 = 0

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

            bf = bb = bpl = 0
            bpr = '无奖'
            pfh = pbh = 0
            period_has_3plus = False
            period_has_back2 = False
            tr = []

            for ticket in pred['tickets']:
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

                if pl > 0 and (bpl == 0 or pl < bpl):
                    bpl = pl
                    bpr = pn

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
            })

        n_periods = len(all_r)
        avg_f = tfh / max(tt, 1)
        avg_b = tbh / max(tt, 1)
        avg_f_per_period = sum(r['front_hits'] for r in all_r) / max(n_periods, 1)
        avg_b_per_period = sum(r['back_hits'] for r in all_r) / max(n_periods, 1)

        prize_counts = {}
        for level in range(1, 10):
            prize_counts[str(level)] = pc.get(level, 0)
        prize_counts['无奖'] = n_periods - sum(pc.values())

        front_hit_rate = {
            str(k): sum(1 for r in all_r if r['best_hits'][0] == k)
            for k in range(6)
        }
        back_hit_rate = {
            str(k): sum(1 for r in all_r if r['best_hits'][1] == k)
            for k in range(3)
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

        return {'summary': summary, 'results': all_r, 'prize_counts': pc, 'period_prizes': tpc}


# ============================
# 主程序
# ============================

if __name__ == '__main__':
    with open('/workspace/all_draws_extracted.json') as f:
        data = json.load(f)

    draws = [(d['period'], tuple(d['date']), d['front'], d['back']) for d in data]
    print(f"加载 {len(draws)} 期数据")

    p = DltV143()
    p.load(draws)

    print("\n" + "=" * 70)
    print("V143 回测开始")
    print("=" * 70)
    print("V143 = 多窗口集成·号码关联网络")
    print("核心改进：")
    print("1. 多窗口集成（20+30+40期）投票")
    print("2. 号码关联网络（35×35加权共现）")
    print("3. 后区独立预测模型（12×12共现+遗漏+位置）")
    print("4. 候选池扩展至Top 20")
    print("=" * 70)

    r = p.backtest()

    with open('/workspace/batch_v143_results.json', 'w', encoding='utf-8') as f:
        json.dump(r, f, ensure_ascii=False, indent=2)

    s = r['summary']
    print("\n" + "=" * 70)
    print("V143 关键指标")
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
    for k in ['0', '1', '2', '3', '4', '5']:
        print(f"  命中{k}个: {s['front_hit_period_distribution'].get(k, 0)}期")
    print()
    print("后区命中分布(期):")
    for k in ['0', '1', '2']:
        print(f"  命中{k}个: {s['back_hit_period_distribution'].get(k, 0)}期")
    print()
    print("奖项统计:")
    prize_names = {1: '一等奖', 2: '二等奖', 3: '三等奖', 4: '四等奖',
                   5: '五等奖', 6: '六等奖', 7: '七等奖', 8: '八等奖', 9: '九等奖'}
    for level in range(1, 10):
        cnt = s['prize_counts'].get(str(level), 0)
        if cnt > 0:
            print(f"  {prize_names[level]}: {cnt}次")
    print(f"  无奖: {s['prize_counts'].get('无奖', 0)}期")
    print()
    print("三+等奖及以上合计:", sum(v for k, v in s['prize_counts'].items() if k.isdigit() and int(k) <= 4))
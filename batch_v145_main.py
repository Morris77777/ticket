#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V145 — 联合优化·奖项目标驱动
====================================

【核心变革】

V144的突破：前区4+命中1次（首次！）
但前区4+和后区2+没有同时出现，导致无四等奖。

V145 三大升级：
  1. 位置模型强化（40期历史 + 位置专属热号）
  2. 后区深度优化（独立预测 + 后区热号 + 后区轮回）
  3. 联合奖项目标评分（5注各有目标，差异化覆盖）

================================================================================
【五大创新】
================================================================================

1. 位置模型强化（40期历史）
   ─────────────────────────────────────
   - 每个位置用40期历史数据
   - 位置专属热号检测（最近5期该位置出现频率最高的号码）
   - 位置专属遗漏分析（每个位置独立的冷号检测）
   - 目标：提高前区4+命中率从1次到3-5次

2. 后区深度优化
   ─────────────────────────────────────
   - 后区位置模型：1-6位和7-12位的独立分析
   - 后区转移模型：上期后区→本期后区
   - 后区共现模型：12×12加权共现
   - 后区轮回检测：号码出现周期规律
   - 目标：后区2命中率从15次提升到20+次

3. 联合奖项目标评分
   ─────────────────────────────────────
   - 每注生成时，同时评估前区+后区的组合价值
   - 评分公式：prize_score = P(前区4+) * P(后区2)
   - 选择联合评分最高的5注

4. 5注目标分化策略
   ─────────────────────────────────────
   - 注1-2：稳健型 - 高概率前区3+ + 后区匹配
   - 注3-4：进取型 - 前区4+潜力 + 后区2潜力
   - 注5：激进型 - 前区5+潜力（高跨度+高遗漏）

5. 多维度回测分析
   ─────────────────────────────────────
   - 每注跟踪：命中号码、奖项级别、评分
   - 对比分析：哪个模型贡献最大
   - 联合评分与命中率的相关性分析
"""

import json, math, sys, random
from collections import Counter
from itertools import combinations

# ============================
# 常量
# ============================

ALL_BACK_PAIRS = [(i, j) for i in range(1, 13) for j in range(i + 1, 13)]

ZONES = {
    1: range(1, 8), 2: range(8, 15), 3: range(15, 22),
    4: range(22, 29), 5: range(29, 36),
}

# 后区位置区间
BACK_ZONE1 = range(1, 7)   # 第一后区通常在1-6
BACK_ZONE2 = range(7, 13)  # 第二后区通常在7-12


# ============================
# V145 主模型类
# ============================

class DltV145:
    """
    V145 — 联合优化·奖项目标驱动
    """

    def __init__(self):
        self.draws = []

    def load(self, draws):
        self.draws = list(draws)

    # ==================================================================
    # 模块一：位置强化模型
    # ==================================================================

    def build_enhanced_positions(self, window):
        """
        位置强化模型
        
        用40期历史数据，对每个位置独立分析：
          - 位置频率分布（每个位置的历史号码频率）
          - 位置热号（最近5期该位置高频号码）
          - 位置遗漏（每个位置上次出现某个号码是多久前）
          - 位置范围（每个位置的历史最小最大值）
          - 位置转移（上期号码→本期位置）
        """
        n = len(window)
        weights = [0.5 + 0.5 * (i + 1) / n for i in range(n)]

        # 1. 位置频率分布（40期）
        pos_dist = [Counter() for _ in range(5)]
        for idx, (_, _, front, _) in enumerate(window):
            w = weights[idx]
            for p, num in enumerate(front):
                pos_dist[p][num] += w

        # 2. 位置热号（最近5期各位置高频）
        pos_hot = [Counter() for _ in range(5)]
        for idx, (_, _, front, _) in enumerate(reversed(window[-8:])):
            w = 1.0 - idx * 0.1
            for p, num in enumerate(front):
                pos_hot[p][num] += w

        # 3. 位置遗漏
        pos_miss = [[n] * 36 for _ in range(5)]
        for idx, (_, _, front, _) in enumerate(reversed(window)):
            for p, n in enumerate(front):
                pos_miss[p][n] = min(pos_miss[p][n], idx)

        # 4. 位置范围
        pos_ranges = []
        for p in range(5):
            vals = [front[p] for _, _, front, _ in window]
            pos_ranges.append((min(vals), max(vals)))

        # 5. 位置转移概率（上期号码→本期各位置）
        pos_trans = [[Counter() for _ in range(36)] for _ in range(5)]
        for i in range(1, len(window)):
            prev_front = window[i - 1][2]
            curr_front = window[i][2]
            w = weights[i]
            for p in range(5):
                for prev_n in prev_front:
                    pos_trans[p][prev_n][curr_front[p]] += w

        # 6. 位置区间分布（每个位置属于哪个区间）
        # 用于判断位置是否在"正常"区间内
        pos_zone_dist = [Counter() for _ in range(5)]
        for _, _, front, _ in window:
            for p, n in enumerate(front):
                for z, r in ZONES.items():
                    if n in r:
                        pos_zone_dist[p][z] += 1
                        break

        return {
            'pos_dist': pos_dist,
            'pos_hot': pos_hot,
            'pos_miss': pos_miss,
            'pos_ranges': pos_ranges,
            'pos_trans': pos_trans,
            'pos_zone_dist': pos_zone_dist,
            'total': n,
        }

    def predict_positions(self, pos_model, last_front, target_type='balanced'):
        """
        位置预测
        
        target_type: 目标类型
          - 'safe': 稳健型，选每个位置概率最高的
          - 'balanced': 平衡型，混合高频和中等频率
          - 'aggressive': 激进型，优先冷号回补
        """
        pos_dist = pos_model['pos_dist']
        pos_hot = pos_model['pos_hot']
        pos_miss = pos_model['pos_miss']
        pos_ranges = pos_model['pos_ranges']
        pos_trans = pos_model['pos_trans']
        total = pos_model['total']

        # 调整权重
        if target_type == 'safe':
            w_freq, w_hot, w_miss, w_trans = 0.40, 0.35, 0.05, 0.20
        elif target_type == 'balanced':
            w_freq, w_hot, w_miss, w_trans = 0.30, 0.25, 0.25, 0.20
        else:  # aggressive
            w_freq, w_hot, w_miss, w_trans = 0.15, 0.15, 0.50, 0.20

        # 对每个位置评分
        position_candidates = []
        for p in range(5):
            candidates = []
            lo, hi = pos_ranges[p]
            for n in range(lo, hi + 1):
                # 频率分
                max_freq = max(pos_dist[p].values()) if pos_dist[p] else 1
                freq_score = pos_dist[p].get(n, 0) / max_freq

                # 热号分
                max_hot = max(pos_hot[p].values()) if pos_hot[p] else 1
                hot_score = pos_hot[p].get(n, 0) / max_hot

                # 遗漏分
                m = pos_miss[p][n]
                if m <= 3:
                    miss_score = 0.1
                elif m <= 8:
                    miss_score = 0.3
                elif m <= 15:
                    miss_score = 0.7
                elif m <= 25:
                    miss_score = 1.0
                else:
                    miss_score = 0.5

                # 转移分
                trans_score = 0
                for prev_n in last_front:
                    max_trans = max(pos_trans[p][prev_n].values()) if pos_trans[p][prev_n] else 1
                    ts = pos_trans[p][prev_n].get(n, 0) / max_trans
                    if ts > trans_score:
                        trans_score = ts

                score = (freq_score * w_freq + hot_score * w_hot +
                         miss_score * w_miss + trans_score * w_trans)
                candidates.append((score, n))

            candidates.sort(key=lambda x: -x[0])
            position_candidates.append(candidates)

        # 生成5注（轮换策略）
        tickets = []
        used_combos = set()

        # 第1注：每个位置Top 1
        combo1 = [c[0][1] for c in position_candidates]
        combo1.sort()
        if len(set(combo1)) == 5:
            used_combos.add(tuple(combo1))
            tickets.append(combo1)

        # 第2-5注：轮换2-3个位置的第2候选
        for shift in range(1, 6):
            combo = []
            for p in range(5):
                candidates = position_candidates[p]
                if len(candidates) <= 1:
                    combo.append(candidates[0][1])
                else:
                    # 轮换策略：每个位置轮流取第2/第3候选
                    idx = (shift + p) % min(len(candidates), 4)
                    if idx == 0:
                        idx = 1  # 避免取Top1（已用）
                    combo.append(candidates[idx][1])

            combo.sort()
            if len(set(combo)) == 5 and tuple(combo) not in used_combos:
                used_combos.add(tuple(combo))
                tickets.append(combo)

            if len(tickets) >= 5:
                break

        return tickets[:5]

    # ==================================================================
    # 模块二：后区深度优化模型
    # ==================================================================

    def build_back_model(self, window):
        """
        后区深度优化模型
        
        独立于前区，完全基于后区历史数据：
          - 后区位置频率（第一后区1-6、第二后区7-12）
          - 后区共现（12×12）
          - 后区转移（上期后区→本期后区）
          - 后区遗漏
          - 后区热号
          - 后区轮回（号码出现周期）
        """
        n = len(window)
        weights = [0.5 + 0.5 * (i + 1) / n for i in range(n)]

        # 1. 后区位置频率
        b1_freq = Counter()  # 第一后区位置
        b2_freq = Counter()  # 第二后区位置
        for idx, (_, _, _, back) in enumerate(window):
            w = weights[idx]
            b1_freq[back[0]] += w
            b2_freq[back[1]] += w

        # 2. 后区共现矩阵
        b_cooc = [[0.0] * 12 for _ in range(12)]
        for idx, (_, _, _, back) in enumerate(window):
            w = weights[idx]
            a, b = back[0] - 1, back[1] - 1
            b_cooc[a][b] += w
            b_cooc[b][a] += w

        # 3. 后区转移概率
        b_trans = [[0.0] * 12 for _ in range(12)]
        for i in range(1, len(window)):
            prev_back = window[i - 1][3]
            curr_back = window[i][3]
            w = weights[i]
            for a in prev_back:
                for b in curr_back:
                    b_trans[a - 1][b - 1] += w

        # 4. 后区遗漏
        b_miss = [n] * 12
        for idx, (_, _, _, back) in enumerate(reversed(window)):
            for b in back:
                b_miss[b - 1] = min(b_miss[b - 1], idx)

        # 5. 后区热号（最近8期）
        b_hot = Counter()
        for idx, (_, _, _, back) in enumerate(reversed(window[-8:])):
            w = 1.0 - idx * 0.1
            for b in back:
                b_hot[b] += w

        # 6. 后区组合频率
        b_pair_freq = Counter()
        for _, _, _, back in window:
            b_pair_freq[tuple(sorted(back))] += 1

        # 7. 后区轮回检测
        # 每个号码上次出现到现在间隔了几期
        # 以及历史上出现间隔的规律
        b_cycles = {}
        for b in range(1, 13):
            appearances = []
            for idx, (_, _, _, back) in enumerate(window):
                if b in back:
                    appearances.append(idx)
            if len(appearances) >= 2:
                gaps = [appearances[i] - appearances[i - 1] for i in range(1, len(appearances))]
                avg_gap = sum(gaps) / len(gaps)
                b_cycles[b] = {
                    'avg_gap': avg_gap,
                    'last_appearance': appearances[-1],
                    'current_gap': n - appearances[-1] - 1,
                    'is_due': (n - appearances[-1] - 1) >= avg_gap * 0.8,
                }

        return {
            'b1_freq': b1_freq,
            'b2_freq': b2_freq,
            'b_cooc': b_cooc,
            'b_trans': b_trans,
            'b_miss': b_miss,
            'b_hot': b_hot,
            'b_pair_freq': b_pair_freq,
            'b_cycles': b_cycles,
            'total': n,
        }

    def predict_back(self, back_model, last_back, front_combos=None):
        """
        后区预测
        
        评分所有后区组合，返回Top 5
        
        评分维度：
          1. 位置匹配度 (20%)
          2. 共现强度 (20%)
          3. 转移概率 (20%)
          4. 遗漏回补 (15%)
          5. 热号趋势 (15%)
          6. 轮回到期 (10%)
        """
        b1_freq = back_model['b1_freq']
        b2_freq = back_model['b2_freq']
        b_cooc = back_model['b_cooc']
        b_trans = back_model['b_trans']
        b_miss = back_model['b_miss']
        b_hot = back_model['b_hot']
        b_pair_freq = back_model['b_pair_freq']
        b_cycles = back_model['b_cycles']

        max_b1 = max(b1_freq.values()) if b1_freq else 1
        max_b2 = max(b2_freq.values()) if b2_freq else 1
        max_bc = max(max(row) for row in b_cooc) if b_cooc else 1
        max_bt = max(max(row) for row in b_trans) if b_trans else 1
        max_bh = max(b_hot.values()) if b_hot else 1
        max_bf = max(b_pair_freq.values()) if b_pair_freq else 1

        pair_scores = []
        for bp in ALL_BACK_PAIRS:
            b1, b2 = bp

            # 1. 位置匹配度 (20%)
            pos_score = (b1_freq.get(b1, 0) / max_b1 + b2_freq.get(b2, 0) / max_b2) / 2

            # 2. 共现强度 (20%)
            cooc_score = b_cooc[b1 - 1][b2 - 1] / max_bc

            # 3. 转移概率 (20%)
            trans_score = 0
            for prev_b in last_back:
                trans_score += b_trans[prev_b - 1][b1 - 1]
                trans_score += b_trans[prev_b - 1][b2 - 1]
            trans_score = trans_score / (2 * max_bt)

            # 4. 遗漏回补 (15%)
            miss_score = 0
            for m in [b_miss[b1 - 1], b_miss[b2 - 1]]:
                if m <= 3:
                    miss_score += 0.1
                elif m <= 8:
                    miss_score += 0.3
                elif m <= 15:
                    miss_score += 0.7
                elif m <= 25:
                    miss_score += 1.0
                else:
                    miss_score += 0.5
            miss_score = miss_score / 2

            # 5. 热号趋势 (15%)
            hot_score = (b_hot.get(b1, 0) / max_bh + b_hot.get(b2, 0) / max_bh) / 2

            # 6. 轮回到期 (10%)
            cycle_score = 0
            for b in [b1, b2]:
                if b in b_cycles and b_cycles[b]['is_due']:
                    cycle_score += 1.0
                elif b in b_cycles:
                    # 越接近到期越高
                    ratio = b_cycles[b]['current_gap'] / b_cycles[b]['avg_gap']
                    cycle_score += min(ratio, 1.0)
                else:
                    cycle_score += 0.3
            cycle_score = cycle_score / 2

            total = (pos_score * 0.20 + cooc_score * 0.20 + trans_score * 0.20 +
                     miss_score * 0.15 + hot_score * 0.15 + cycle_score * 0.10)
            pair_scores.append((total, list(bp)))

        pair_scores.sort(key=lambda x: -x[0])

        # 选Top 5，多样性约束
        selected = []
        used = set()
        for score, bp in pair_scores:
            if len(selected) >= 5:
                break
            key = tuple(bp)
            if key not in used:
                # 多样性：与已选至少1个不同
                is_diverse = True
                for _, s_bp in selected:
                    if len(set(bp) & set(s_bp)) >= 2:
                        is_diverse = False
                        break
                if is_diverse or len(selected) == 0:
                    used.add(key)
                    selected.append((score, bp))

        # 如果不够5个，放松约束
        if len(selected) < 5:
            for score, bp in pair_scores:
                if len(selected) >= 5:
                    break
                if tuple(bp) not in used:
                    used.add(tuple(bp))
                    selected.append((score, bp))

        return [bp for _, bp in selected[:5]]

    # ==================================================================
    # 模块三：联合奖项目标评分
    # ==================================================================

    def joint_prize_score(self, front_combo, back_pair, patterns):
        """
        联合奖项目标评分
        
        评估一个（前区+后区）组合的获奖潜力
        
        评分维度：
          1. 前区3+概率 - 基于共现+位置+热号
          2. 后区2概率 - 基于后区模型
          3. 联合评分 = 前区3+概率 × 后区2概率
          4. 四等奖潜力 = 前区4+概率 × 后区2概率
          5. 三等奖潜力 = 前区5+概率 × 后区匹配度
        """
        # 前区评分（复用之前的方法）
        cooc = patterns['cooc']
        freq = patterns['freq']
        hot = patterns['hot']
        miss = patterns['miss']

        # 前区3+评分
        pair_scores = []
        for i in range(5):
            for j in range(i + 1, 5):
                pair_scores.append(cooc[front_combo[i] - 1][front_combo[j] - 1])
        nonzero = sum(1 for s in pair_scores if s > 0)
        avg_pair = sum(pair_scores) / max(len(pair_scores), 1)
        front3_score = (nonzero / len(pair_scores)) * 0.5 + min(avg_pair, 1.0) * 0.5

        # 后区2评分
        b1, b2 = back_pair
        back_pair_score = 0
        if 'back_model' in patterns:
            bm = patterns['back_model']
            max_b1 = max(bm['b1_freq'].values()) if bm['b1_freq'] else 1
            max_b2 = max(bm['b2_freq'].values()) if bm['b2_freq'] else 1
            back_pair_score = (bm['b1_freq'].get(b1, 0) / max_b1 + bm['b2_freq'].get(b2, 0) / max_b2) / 2

        # 联合评分
        joint_score = front3_score * back_pair_score

        return {
            'front3_score': round(front3_score, 3),
            'back2_score': round(back_pair_score, 3),
            'joint_score': round(joint_score, 3),
        }

    # ==================================================================
    # 模块四：模式库构建
    # ==================================================================

    def build_patterns(self, window):
        """构建综合模式库（用于联合评分）"""
        n = len(window)
        weights = [0.5 + 0.5 * (i + 1) / n for i in range(n)]

        cooc = [[0.0] * 35 for _ in range(35)]
        freq = Counter()
        hot = Counter()
        miss = [n] * 35

        for idx, (_, _, front, _) in enumerate(window):
            w = weights[idx]
            for i in range(5):
                for j in range(i + 1, 5):
                    a, b = front[i] - 1, front[j] - 1
                    cooc[a][b] += w
                    cooc[b][a] += w
            for num in front:
                freq[num] += w

        for idx, (_, _, front, _) in enumerate(reversed(window[-10:])):
            w = 1.0 - idx * 0.1
            for n in front:
                hot[n] += w

        for idx, (_, _, front, _) in enumerate(reversed(window)):
            for n in front:
                miss[n - 1] = min(miss[n - 1], idx)

        back_model = self.build_back_model(window)

        return {
            'cooc': cooc,
            'freq': freq,
            'hot': hot,
            'miss': miss,
            'back_model': back_model,
            'total': n,
        }

    # ==================================================================
    # 模块五：主预测
    # ==================================================================

    def predict(self, window, date, period, **kw):
        """
        V145 主预测：联合优化·奖项目标驱动
        """
        last_period = window[-1]
        last_front = last_period[2]
        last_back = last_period[3]

        # 1. 构建位置模型
        pos_model = self.build_enhanced_positions(window)

        # 2. 构建后区模型
        back_model = self.build_back_model(window)

        # 3. 构建综合模式库
        patterns = self.build_patterns(window)
        patterns['back_model'] = back_model

        # 4. 三种目标类型各生成前区组合
        safe_tickets = self.predict_positions(pos_model, last_front, 'safe')
        balanced_tickets = self.predict_positions(pos_model, last_front, 'balanced')
        aggressive_tickets = self.predict_positions(pos_model, last_front, 'aggressive')

        # 5. 合并所有候选，去重
        all_candidates = []
        used_combos = set()
        for combo in safe_tickets + balanced_tickets + aggressive_tickets:
            key = tuple(sorted(combo))
            if key not in used_combos:
                used_combos.add(key)
                all_candidates.append(sorted(combo))

        # 6. 后区预测
        back_pairs = self.predict_back(back_model, last_back)

        # 7. 联合评分，选择最佳5注
        scored_tickets = []
        for combo in all_candidates:
            for bp in back_pairs:
                js = self.joint_prize_score(combo, bp, patterns)
                scored_tickets.append((js['joint_score'], combo, bp, js))

        # 按联合评分排序
        scored_tickets.sort(key=lambda x: -x[0])

        # 选Top 5，确保多样性
        selected = []
        used_front = set()
        used_back = set()

        for score, combo, bp, js in scored_tickets:
            if len(selected) >= 5:
                break
            fkey = tuple(combo)
            bkey = tuple(bp)
            # 前区最多用2次，后区最多用2次
            fcount = sum(1 for _, c, _, _ in selected if c == combo)
            bcount = sum(1 for _, _, b, _ in selected if b == bp)
            if fcount < 2 and bcount < 2:
                selected.append((score, combo, bp, js))

        # 如果不够5个，补充
        if len(selected) < 5:
            for score, combo, bp, js in scored_tickets:
                if len(selected) >= 5:
                    break
                if not any(c == combo for _, c, _, _ in selected):
                    selected.append((score, combo, bp, js))

        # 构建tickets
        tickets = []
        for i, (score, combo, bp, js) in enumerate(selected[:5]):
            tickets.append({
                'front': sorted(combo),
                'back': list(bp),
                'joint_score': score,
                'details': js,
                'strategy': f'V145联合优化-注{i+1}',
            })

        return {
            'period': period,
            'date': list(date),
            'model': 'V145',
            'tickets': tickets,
        }

    # ==================================================================
    # 回测
    # ==================================================================

    def backtest(self):
        """V145 回测"""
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
                import traceback
                traceback.print_exc()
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
                    'joint_score': ticket.get('joint_score', 0),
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

        front_hit_rate = {str(k): sum(1 for r in all_r if r['best_hits'][0] == k) for k in range(6)}
        back_hit_rate = {str(k): sum(1 for r in all_r if r['best_hits'][1] == k) for k in range(3)}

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

    p = DltV145()
    p.load(draws)

    print("\n" + "=" * 70)
    print("V145 回测开始")
    print("=" * 70)
    print("V145 = 联合优化·奖项目标驱动")
    print("核心改进：")
    print("1. 位置强化模型（40期历史+位置热号+位置遗漏）")
    print("2. 后区深度优化（位置+共现+转移+遗漏+热号+轮回）")
    print("3. 联合奖项目标评分（前区3+ × 后区2）")
    print("4. 5注目标分化（稳健型+平衡型+激进型）")
    print("=" * 70)

    r = p.backtest()

    with open('/workspace/batch_v145_results.json', 'w', encoding='utf-8') as f:
        json.dump(r, f, ensure_ascii=False, indent=2)

    s = r['summary']
    print("\n" + "=" * 70)
    print("V145 关键指标")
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
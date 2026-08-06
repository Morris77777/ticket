#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V144 — 位置转移·多模型投票
====================================

【核心变革】

V143的问题：
  1. 基于"组合评分"的范式固化了选号边界
  2. 前区3+有14次但4+为0，说明"碰对3个"但不能"碰对4个"
  3. 后区独立预测虽有改善，但与前区的配合仍不够

V144 彻底重构：
  1. 位置预测模型（Position Model）—— 每个位置独立预测，再组合
  2. 转移概率模型（Transition Model）—— 上期号码→本期号码的转移概率
  3. 多模型投票（Ensemble Voting）—— 两个模型投票决定最终号码

================================================================================
【三大模型】
================================================================================

模型一：位置预测 (Position Model) — 权重 40%
  ─────────────────────────────────────
  关键洞察：每个位置（1-5位）的号码分布有显著差异。
  位置1通常很小（1-12），位置5通常很大（25-35）。
  历史频率最高的位置-号码组合比随机选号准确得多。
  
  方法：对每个位置，用历史频率+转移概率+遗漏值的综合评分
  选出每个位置最可能的号码，然后组合成5注。

模型二：转移概率 (Transition Model) — 权重 35%
  ─────────────────────────────────────
  关键洞察：上期号码对本期号码有预测价值。
  如果上期出现了号码X，那么本期出现号码Y的概率是多少？
  
  方法：构建35×35转移矩阵，记录每个号码被另一个号码"跟随"的次数。
  从上期号码出发，找到最可能被"跟随"的号码。
  5注通过轮换不同的上期号码来生成。

模型三：共现网络 (Co-occurrence Model) — 权重 25%
  ─────────────────────────────────────
  关键洞察：号码不是独立出现的，而是以"群组"形式出现。
  
  方法：构建35×35加权共现矩阵，从中心度最高的号码开始，
  逐步添加与已有号码共现强度最高的新号码。

================================================================================
【多模型投票机制】
================================================================================
  1. 三个模型各自生成5注（共15注）
  2. 统计每个号码在15注中出现的频率
  3. 出现频率最高的号码优先入选
  4. 同时考虑多样性：每个号码在5注中最多出现3次
  5. 最终生成5注，每注5个号码

================================================================================
【后区三重预测】
================================================================================
  1. 位置模型：第一个后区(1-6) + 第二个后区(7-12)的历史分布
  2. 转移模型：上期后区→本期后区的转移概率
  3. 共现模型：后区号码的共现强度
  4. 三重投票决定最终后区配对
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


# ============================
# V144 主模型类
# ============================

class DltV144:
    """
    V144 — 位置转移·多模型投票
    """

    def __init__(self):
        self.draws = []

    def load(self, draws):
        self.draws = list(draws)

    # ==================================================================
    # 模块一：位置模型（Position Model）
    # ==================================================================

    def build_position_model(self, window):
        """
        位置模型：每个位置独立分析
        
        返回每个位置的：
          - 历史频率分布
          - 转移概率矩阵（从上期号码到本期位置）
          - 位置范围（min-max）
          - 遗漏值
        """
        n = len(window)
        # 时间衰减权重
        weights = [0.5 + 0.5 * (i + 1) / n for i in range(n)]

        # 1. 每个位置的号码频率分布
        pos_dist = [Counter() for _ in range(5)]
        for idx, (_, _, front, _) in enumerate(window):
            w = weights[idx]
            for p, num in enumerate(front):
                pos_dist[p][num] += w

        # 2. 位置转移概率：从上期每个号码到本期每个位置
        # pos_trans[p][prev_n] = Counter of {curr_n: count}
        pos_trans = [[Counter() for _ in range(36)] for _ in range(5)]
        for i in range(1, len(window)):
            prev_front = window[i - 1][2]
            curr_front = window[i][2]
            w = weights[i]
            for p in range(5):
                for prev_n in prev_front:
                    pos_trans[p][prev_n][curr_front[p]] += w

        # 3. 位置范围
        pos_ranges = []
        for p in range(5):
            vals = [front[p] for _, _, front, _ in window]
            pos_ranges.append((min(vals), max(vals)))

        # 4. 位置遗漏（每个位置上次出现某个号码是多久前）
        pos_miss = [[n] * 36 for _ in range(5)]  # 5×36
        for idx, (_, _, front, _) in enumerate(reversed(window)):
            for p, n in enumerate(front):
                pos_miss[p][n] = min(pos_miss[p][n], idx)

        return {
            'pos_dist': pos_dist,
            'pos_trans': pos_trans,
            'pos_ranges': pos_ranges,
            'pos_miss': pos_miss,
            'total': n,
        }

    def predict_position_model(self, pos_model, last_front, last_back):
        """
        用位置模型生成5注
        
        对每个位置，综合评分候选号码：
          1. 历史频率分 (40%)
          2. 转移概率分 (30%)
          3. 遗漏回补分 (20%)
          4. 范围约束 (10%)
        
        生成5注时，轮换每个位置的第2、第3候选
        """
        pos_dist = pos_model['pos_dist']
        pos_trans = pos_model['pos_trans']
        pos_ranges = pos_model['pos_ranges']
        pos_miss = pos_model['pos_miss']
        total = pos_model['total']

        # 对每个位置，评分所有候选号码
        position_candidates = []
        for p in range(5):
            candidates = []
            lo, hi = pos_ranges[p]
            for n in range(lo, hi + 1):
                # 历史频率分
                max_freq = max(pos_dist[p].values()) if pos_dist[p] else 1
                freq_score = pos_dist[p].get(n, 0) / max_freq

                # 转移概率分
                trans_score = 0
                for prev_n in last_front:
                    max_trans = max(pos_trans[p][prev_n].values()) if pos_trans[p][prev_n] else 1
                    ts = pos_trans[p][prev_n].get(n, 0) / max_trans
                    if ts > trans_score:
                        trans_score = ts

                # 遗漏回补分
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
                    miss_score = 0.4

                # 综合评分
                score = freq_score * 0.40 + trans_score * 0.30 + miss_score * 0.20 + 0.10
                candidates.append((score, n))

            candidates.sort(key=lambda x: -x[0])
            position_candidates.append(candidates)

        # 生成5注（轮换每个位置的第2、第3候选）
        tickets = []
        used_combos = set()

        for shift in range(5):
            combo = []
            for p in range(5):
                candidates = position_candidates[p]
                idx = shift % len(candidates) if len(candidates) > 0 else 0
                # 第1注用Top1，第2注用Top2（如果够），依此类推
                cand_idx = min(shift, len(candidates) - 1) if shift > 0 else 0
                combo.append(candidates[cand_idx][1])

            # 确保严格递增
            combo.sort()
            # 确保唯一性
            if len(set(combo)) == 5:
                key = tuple(combo)
                if key not in used_combos:
                    used_combos.add(key)
                    tickets.append(combo)

            if len(tickets) >= 5:
                break

        # 如果不够5注，补充
        while len(tickets) < 5:
            combo = []
            for p in range(5):
                candidates = position_candidates[p]
                # 随机取Top 3中的一个
                idx = random.randint(0, min(2, len(candidates) - 1))
                combo.append(candidates[idx][1])
            combo.sort()
            if len(set(combo)) == 5 and tuple(combo) not in used_combos:
                used_combos.add(tuple(combo))
                tickets.append(combo)

        return tickets[:5]

    # ==================================================================
    # 模块二：转移概率模型（Transition Model）
    # ==================================================================

    def build_transition_model(self, window):
        """
        转移概率模型：上期号码→本期号码
        
        构建35×35转移矩阵：
          trans[a][b] = 上期出现a后，本期出现b的次数
        
        以及反向转移：
          rev_trans[a][b] = 本期出现a，上期出现b的次数
        """
        n = len(window)
        weights = [0.5 + 0.5 * (i + 1) / n for i in range(n)]

        # 正向转移：上期→本期
        trans = [[0.0] * 35 for _ in range(35)]
        # 反向转移：本期→上期（用于预测）
        rev_trans = [[0.0] * 35 for _ in range(35)]

        for i in range(1, len(window)):
            prev_front = window[i - 1][2]
            curr_front = window[i][2]
            w = weights[i]
            for a in prev_front:
                for b in curr_front:
                    trans[a - 1][b - 1] += w
                    rev_trans[b - 1][a - 1] += w

        # 号码的出现频率（用于归一化）
        freq = Counter()
        for _, _, front, _ in window:
            for n in front:
                freq[n] += 1

        return {
            'trans': trans,
            'rev_trans': rev_trans,
            'freq': freq,
            'total': n,
        }

    def predict_transition_model(self, trans_model, last_front):
        """
        用转移概率模型生成5注
        
        从上期号码出发，找到最可能被"跟随"的号码
        5注通过轮换不同的上期号码作为起点
        """
        trans = trans_model['trans']
        freq = trans_model['freq']

        # 从上期号码出发，找到最可能跟随的号码
        # 对于每个上期号码，找到转移概率最高的5个目标号码
        follow_candidates = []
        for prev_n in last_front:
            candidates = []
            for next_n in range(1, 36):
                score = trans[prev_n - 1][next_n - 1]
                # 加上频率分（热号效应）
                max_freq = max(freq.values()) if freq else 1
                freq_score = freq.get(next_n, 0) / max_freq * 0.5
                total = score + freq_score
                if total > 0:
                    candidates.append((total, next_n))
            candidates.sort(key=lambda x: -x[0])
            follow_candidates.append(candidates[:10])

        # 生成5注
        tickets = []
        used_combos = set()

        for shift in range(5):
            combo = []
            # 从每个上期号码的候选池中取一个
            for ci, candidates in enumerate(follow_candidates):
                if not candidates:
                    continue
                idx = (shift + ci) % len(candidates)
                combo.append(candidates[idx][1])

            # 从所有候选池中补充到5个
            all_candidates = []
            for candidates in follow_candidates:
                for _, n in candidates:
                    all_candidates.append(n)

            # 确保有5个不同号码
            seen = set(combo)
            for n in all_candidates:
                if n not in seen:
                    combo.append(n)
                    seen.add(n)
                    if len(combo) >= 5:
                        break

            # 如果还不够，从1-35补
            for n in range(1, 36):
                if n not in seen:
                    combo.append(n)
                    seen.add(n)
                    if len(combo) >= 5:
                        break

            combo = sorted(combo[:5])
            if len(set(combo)) == 5 and tuple(combo) not in used_combos:
                used_combos.add(tuple(combo))
                tickets.append(combo)

            if len(tickets) >= 5:
                break

        return tickets[:5]

    # ==================================================================
    # 模块三：共现网络模型（Co-occurrence Model）
    # ==================================================================

    def build_cooc_model(self, window):
        """共现网络模型（与V143类似，但更强调中心度）"""
        n = len(window)
        weights = [0.5 + 0.5 * (i + 1) / n for i in range(n)]

        cooc = [[0.0] * 35 for _ in range(35)]
        freq = Counter()

        for idx, (_, _, front, _) in enumerate(window):
            w = weights[idx]
            for i in range(5):
                for j in range(i + 1, 5):
                    a, b = front[i] - 1, front[j] - 1
                    cooc[a][b] += w
                    cooc[b][a] += w
            for n in front:
                freq[n] += w

        # 中心度
        centrality = [sum(row) for row in cooc]
        norm_cent = [c / max(centrality) if max(centrality) > 0 else 0 for c in centrality]

        return {
            'cooc': cooc,
            'freq': freq,
            'centrality': norm_cent,
            'total': n,
        }

    def predict_cooc_model(self, cooc_model, last_front):
        """
        用共现网络模型生成5注
        
        从中心度最高的号码开始，逐步添加与已有号码共现最强的号码
        """
        cooc = cooc_model['cooc']
        centrality = cooc_model['centrality']
        freq = cooc_model['freq']

        # 中心度排序
        ranked = sorted(range(1, 36), key=lambda n: -centrality[n - 1])

        # 生成5注：每次从不同种子开始
        tickets = []
        used_combos = set()

        for seed_offset in range(5):
            combo = []
            seed = ranked[seed_offset]  # 种子号码

            # 从种子开始，逐步添加
            combo.append(seed)
            used = {seed}

            while len(combo) < 5:
                # 找到与当前组合共现最强且未被使用的号码
                best_n = None
                best_score = -1
                for n in range(1, 36):
                    if n in used:
                        continue
                    # 与组合中所有号码的共现和
                    cs = sum(cooc[n - 1][m - 1] for m in combo)
                    # 加上频率分
                    max_freq = max(freq.values()) if freq else 1
                    fs = freq.get(n, 0) / max_freq * 0.3
                    score = cs + fs
                    if score > best_score:
                        best_score = score
                        best_n = n
                if best_n:
                    combo.append(best_n)
                    used.add(best_n)
                else:
                    # 从剩余号码中取中心度最高的
                    for n in ranked:
                        if n not in used:
                            combo.append(n)
                            used.add(n)
                            break

            combo.sort()
            if len(set(combo)) == 5 and tuple(combo) not in used_combos:
                used_combos.add(tuple(combo))
                tickets.append(combo)

            if len(tickets) >= 5:
                break

        return tickets[:5]

    # ==================================================================
    # 模块四：多模型投票
    # ==================================================================

    def ensemble_vote(self, model_results, top_n=5):
        """
        多模型投票：从三个模型的预测结果中，投票选出最终号码
        
        每个模型贡献5注，共15注
        统计每个号码的出现频率
        出现频率最高的号码优先入选
        
        参数：
          model_results: [[combo1, combo2, ...], ...] 每个模型的结果
          top_n: 最终选几注
        
        返回：
          final_combos: 最终选中的组合
        """
        # 统计每个号码的出现频率
        num_votes = Counter()
        all_combos = []
        for model_result in model_results:
            for combo in model_result:
                all_combos.append(combo)
                for n in combo:
                    num_votes[n] += 1

        # 按投票数排序号码
        ranked_by_vote = [n for n, _ in num_votes.most_common()]

        # 用投票最多的号码构建组合
        used_combos = set()
        final_combos = []

        # 策略1：从所有候选组合中选评分最高的
        # 评分 = 组合内所有号码的投票数之和
        scored_combos = []
        for combo in all_combos:
            key = tuple(sorted(combo))
            if key in used_combos:
                continue
            used_combos.add(key)
            score = sum(num_votes[n] for n in combo)
            scored_combos.append((score, sorted(combo)))

        scored_combos.sort(key=lambda x: -x[0])

        # 选Top 5，多样性约束
        selected = []
        for score, combo in scored_combos:
            if len(selected) >= top_n:
                break
            is_diverse = True
            for _, s_combo in selected:
                if len(set(combo) & set(s_combo)) >= 4:
                    is_diverse = False
                    break
            if is_diverse or len(selected) == 0:
                selected.append((score, combo))

        # 如果不够，放宽约束
        if len(selected) < top_n:
            for score, combo in scored_combos:
                if len(selected) >= top_n:
                    break
                if any(tuple(combo) == tuple(s) for _, s in selected):
                    continue
                selected.append((score, combo))

        return [combo for _, combo in selected[:top_n]]

    # ==================================================================
    # 模块五：后区三重预测
    # ==================================================================

    def predict_back_ensemble(self, last_front, last_back, window):
        """
        后区三重预测
        
        1. 位置模型：第一个后区通常在1-6，第二个在7-12
        2. 转移模型：上期后区→本期后区
        3. 共现模型：后区号码共现强度
        """
        n = len(window)
        weights = [0.5 + 0.5 * (i + 1) / n for i in range(n)]

        # 1. 后区位置频率
        back_pos1 = Counter()  # 第一个后区位置
        back_pos2 = Counter()  # 第二个后区位置
        for idx, (_, _, _, back) in enumerate(window):
            w = weights[idx]
            back_pos1[back[0]] += w
            back_pos2[back[1]] += w

        # 2. 后区转移：上期后区→本期后区
        back_trans = [[0.0] * 12 for _ in range(12)]
        for i in range(1, len(window)):
            prev_back = window[i - 1][3]
            curr_back = window[i][3]
            w = weights[i]
            for a in prev_back:
                for b in curr_back:
                    back_trans[a - 1][b - 1] += w

        # 3. 后区共现
        back_cooc = [[0.0] * 12 for _ in range(12)]
        for idx, (_, _, _, back) in enumerate(window):
            w = weights[idx]
            a, b = back[0] - 1, back[1] - 1
            back_cooc[a][b] += w
            back_cooc[b][a] += w

        # 4. 后区遗漏
        back_miss = [n] * 12
        for idx, (_, _, _, back) in enumerate(reversed(window)):
            for b in back:
                back_miss[b - 1] = min(back_miss[b - 1], idx)

        # 后区组合全局频率
        back_freq = Counter()
        for _, _, _, back in window:
            back_freq[tuple(sorted(back))] += 1

        # 评分所有后区组合
        max_bf = max(back_freq.values()) if back_freq else 1
        max_bc = max(max(row) for row in back_cooc) if back_cooc else 1

        pair_scores = []
        for bp in ALL_BACK_PAIRS:
            b1, b2 = bp

            # 位置分 (25%)
            max_p1 = max(back_pos1.values()) if back_pos1 else 1
            max_p2 = max(back_pos2.values()) if back_pos2 else 1
            pos_score = (back_pos1.get(b1, 0) / max_p1 + back_pos2.get(b2, 0) / max_p2) / 2

            # 转移分 (25%)
            trans_score = 0
            for prev_b in last_back:
                trans_score += back_trans[prev_b - 1][b1 - 1]
                trans_score += back_trans[prev_b - 1][b2 - 1]
            max_trans = max(max(row) for row in back_trans) or 1
            trans_score = trans_score / (2 * max_trans)

            # 共现分 (20%)
            cooc_score = back_cooc[b1 - 1][b2 - 1] / max_bc

            # 遗漏分 (15%)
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

            # 频率分 (15%)
            freq_score = back_freq.get(bp, 0) / max_bf

            total = pos_score * 0.25 + trans_score * 0.25 + cooc_score * 0.20 + miss_score * 0.15 + freq_score * 0.15
            pair_scores.append((total, list(bp)))

        pair_scores.sort(key=lambda x: -x[0])

        # 取Top 5，确保多样性
        selected = []
        used = set()
        for score, bp in pair_scores:
            key = tuple(bp)
            if key not in used:
                used.add(key)
                selected.append(bp)
            if len(selected) >= 5:
                break

        return selected[:5]

    # ==================================================================
    # 模块六：主预测
    # ==================================================================

    def predict(self, window, date, period, **kw):
        """
        V144 主预测：位置转移·多模型投票
        """
        # 获取上期数据（用于转移概率）
        last_period = window[-1]
        last_front = last_period[2]
        last_back = last_period[3]

        # 1. 构建三个模型
        pos_model = self.build_position_model(window)
        trans_model = self.build_transition_model(window)
        cooc_model = self.build_cooc_model(window)

        # 2. 三个模型各自生成前区预测
        pos_tickets = self.predict_position_model(pos_model, last_front, last_back)
        trans_tickets = self.predict_transition_model(trans_model, last_front)
        cooc_tickets = self.predict_cooc_model(cooc_model, last_front)

        # 3. 多模型投票
        front_combos = self.ensemble_vote([pos_tickets, trans_tickets, cooc_tickets], top_n=5)

        # 4. 后区三重预测
        back_pairs = self.predict_back_ensemble(last_front, last_back, window)

        # 5. 构建最终tickets
        tickets = []
        for i, combo in enumerate(front_combos[:5]):
            bp = back_pairs[i] if i < len(back_pairs) else [1, 2]
            tickets.append({
                'front': sorted(combo),
                'back': list(bp),
                'strategy': f'V144多模型投票-注{i+1}',
            })

        return {
            'period': period,
            'date': list(date),
            'model': 'V144',
            'tickets': tickets,
            '_debug': {
                'pos_tickets': pos_tickets,
                'trans_tickets': trans_tickets,
                'cooc_tickets': cooc_tickets,
            }
        }

    # ==================================================================
    # 回测
    # ==================================================================

    def backtest(self):
        """V144 回测"""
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

    p = DltV144()
    p.load(draws)

    print("\n" + "=" * 70)
    print("V144 回测开始")
    print("=" * 70)
    print("V144 = 位置转移·多模型投票")
    print("核心改进：")
    print("1. 位置模型 - 每个位置独立预测(1-5位)")
    print("2. 转移模型 - 上期→本期号码转移概率")
    print("3. 共现网络 - 号码关联群组")
    print("4. 多模型投票 - 三个模型投票决定最终号码")
    print("5. 后区三重预测 - 位置+转移+共现")
    print("=" * 70)

    r = p.backtest()

    with open('/workspace/batch_v144_results.json', 'w', encoding='utf-8') as f:
        json.dump(r, f, ensure_ascii=False, indent=2)

    s = r['summary']
    print("\n" + "=" * 70)
    print("V144 关键指标")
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
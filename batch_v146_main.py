#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V146 — 后区优先·历史回放
====================================

【核心变革】

V144的问题：前区4+和后区2从未同时出现。
根本原因：前区优先→后区匹配的范式导致前后区"各说各话"。

V146 彻底反转范式：
  1. 后区优先预测（12个号码，更容易预测）
  2. 历史回放匹配（前区号码是"后区的影子"）
  3. 3注共享后区 → 最大化前区覆盖

================================================================================
【范式反转】
================================================================================

传统范式（V142-V145）：
  前区预测 → 生成前区组合 → 再匹配后区 × 5注
  问题：前区4+和后区2发生在不同期数

V146新范式：
  后区预测 → 找到Top 3后区组合 → 
  每个后区组合，从历史中找"当这个后区出现时，前区最常出现的号码"
  → 共3个后区×2个前区变体=6注（取前5）
  
  优势：当后区预测正确时，前区也大概率正确

================================================================================
【后区优先策略】
================================================================================

1. 后区预测（用V144后区三重预测）
   - 预测Top 3后区组合（不是5个）
   - 3个后区，1个正确就够

2. 历史回放（核心）
   - 对每个后区组合，从历史数据中找到：
     A. 该后区出现时，前区号码出现频率最高的3个号码（"后区的影子"）
     B. 该后区出现时，前区号码共现最强的另外2个号码
   - 这5个号码 = 1注

3. 变体生成
   - 每个后区组合生成2个前区变体
   - 变体1：取Top 3影子 + Top 2共现
   - 变体2：取Top 3影子 + 另外2个（轮换）
   - 3个后区×2个变体=6注，取前5

================================================================================
"""

import json, math, sys, random
from collections import Counter
from itertools import combinations

ALL_BACK_PAIRS = [(i, j) for i in range(1, 13) for j in range(i + 1, 13)]


class DltV146:
    """
    V146 — 后区优先·历史回放
    """

    def __init__(self):
        self.draws = []

    def load(self, draws):
        self.draws = list(draws)

    # ==================================================================
    # 模块一：后区预测（独立于前区）
    # ==================================================================

    def predict_back(self, window):
        """
        后区预测：从30期历史预测Top 3后区组合
        
        评分维度：
          1. 转移概率（上期后区→本期后区）
          2. 位置匹配（第一后区1-6，第二后区7-12）
          3. 共现强度
          4. 遗漏回补
          5. 热号趋势
        """
        n = len(window)
        weights = [0.5 + 0.5 * (i + 1) / n for i in range(n)]

        last_back = window[-1][3]

        # 1. 后区转移矩阵
        b_trans = [[0.0] * 12 for _ in range(12)]
        for i in range(1, len(window)):
            prev_back = window[i - 1][3]
            curr_back = window[i][3]
            w = weights[i]
            for a in prev_back:
                for b in curr_back:
                    b_trans[a - 1][b - 1] += w

        # 2. 位置频率
        b1_freq = Counter()
        b2_freq = Counter()
        for _, _, _, back in window:
            b1_freq[back[0]] += 1
            b2_freq[back[1]] += 1

        # 3. 共现
        b_cooc = [[0.0] * 12 for _ in range(12)]
        for _, _, _, back in window:
            a, b = back[0] - 1, back[1] - 1
            b_cooc[a][b] += 1
            b_cooc[b][a] += 1

        # 4. 遗漏
        b_miss = [n] * 12
        for idx, (_, _, _, back) in enumerate(reversed(window)):
            for b in back:
                b_miss[b - 1] = min(b_miss[b - 1], idx)

        # 5. 热号
        b_hot = Counter()
        for idx, (_, _, _, back) in enumerate(reversed(window[-8:])):
            w = 1.0 - idx * 0.1
            for b in back:
                b_hot[b] += w

        # 6. 组合频率
        b_pair_freq = Counter()
        for _, _, _, back in window:
            b_pair_freq[tuple(sorted(back))] += 1

        max_b1 = max(b1_freq.values()) if b1_freq else 1
        max_b2 = max(b2_freq.values()) if b2_freq else 1
        max_bc = max(max(row) for row in b_cooc) or 1
        max_bt = max(max(row) for row in b_trans) or 1
        max_bh = max(b_hot.values()) if b_hot else 1
        max_bf = max(b_pair_freq.values()) if b_pair_freq else 1

        pair_scores = []
        for bp in ALL_BACK_PAIRS:
            b1, b2 = bp

            # 转移分
            trans_score = 0
            for prev_b in last_back:
                trans_score += b_trans[prev_b - 1][b1 - 1]
                trans_score += b_trans[prev_b - 1][b2 - 1]
            trans_score = trans_score / (2 * max_bt) if max_bt > 0 else 0

            # 位置分
            pos_score = (b1_freq.get(b1, 0) / max_b1 + b2_freq.get(b2, 0) / max_b2) / 2

            # 共现分
            cooc_score = b_cooc[b1 - 1][b2 - 1] / max_bc

            # 遗漏分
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

            # 热号分
            hot_score = (b_hot.get(b1, 0) / max_bh + b_hot.get(b2, 0) / max_bh) / 2

            # 频率分
            freq_score = b_pair_freq.get(bp, 0) / max_bf

            total = (trans_score * 0.25 + pos_score * 0.20 + cooc_score * 0.20 +
                     miss_score * 0.15 + hot_score * 0.10 + freq_score * 0.10)
            pair_scores.append((total, list(bp)))

        pair_scores.sort(key=lambda x: -x[0])

        # 返回Top 3
        return [bp for _, bp in pair_scores[:3]]

    # ==================================================================
    # 模块二：历史回放（核心）
    # ==================================================================

    def historical_playback(self, back_pair, window):
        """
        历史回放：对给定后区组合，找到历史上"最佳前区"
        
        步骤：
          1. 从历史数据中，找到所有出现该后区组合的期数
          2. 统计这些期数中，前区号码的出现频率
          3. 取频率最高的Top 3号码作为"影子号码"
          4. 再从影子号码的共现网络中，找2个最匹配的号码
          5. 没有该后区历史时，退回到30期共现网络
        
        返回：
          (shadow_nums, cooc_nums): (影子号码, 共现号码)
        """
        hist = window[-30:] if len(window) > 30 else window

        # 1. 找到所有出现该后区组合的期数
        matching_periods = []
        for _, _, front, back in hist:
            if sorted(back) == sorted(back_pair):
                matching_periods.append(front)

        # 2. 如果有匹配历史，使用历史回放
        if matching_periods:
            # 统计前区号码频率
            front_freq = Counter()
            for front in matching_periods:
                for n in front:
                    front_freq[n] += 1

            # 取Top 3影子号码
            shadow_nums = [n for n, _ in front_freq.most_common(3)]

            # 从影子号码的共现网络中找2个最匹配的号码
            # 共现矩阵（只从匹配期数构建）
            cooc = [[0] * 35 for _ in range(35)]
            for front in matching_periods:
                for i in range(5):
                    for j in range(i + 1, 5):
                        a, b = front[i] - 1, front[j] - 1
                        cooc[a][b] += 1
                        cooc[b][a] += 1

            # 找与影子号码共现最强的号码（不在影子号码中）
            used = set(shadow_nums)
            cooc_candidates = []
            for n in range(1, 36):
                if n in used:
                    continue
                # 与所有影子号码的共现和
                cc = sum(cooc[n - 1][s - 1] for s in shadow_nums)
                if cc > 0:
                    cooc_candidates.append((cc, n))

            cooc_candidates.sort(key=lambda x: -x[0])
            cooc_nums = [n for _, n in cooc_candidates[:2]]

            return shadow_nums, cooc_nums

        # 3. 没有匹配历史，退回到30期共现网络
        else:
            # 构建30期共现矩阵
            cooc = [[0] * 35 for _ in range(35)]
            freq = Counter()
            for _, _, front, _ in hist:
                for i in range(5):
                    for j in range(i + 1, 5):
                        a, b = front[i] - 1, front[j] - 1
                        cooc[a][b] += 1
                        cooc[b][a] += 1
                for n in front:
                    freq[n] += 1

            # 取频率最高的Top 3
            shadow_nums = [n for n, _ in freq.most_common(3)]

            # 找与影子号码共现最强的
            used = set(shadow_nums)
            cooc_candidates = []
            for n in range(1, 36):
                if n in used:
                    continue
                cc = sum(cooc[n - 1][s - 1] for s in shadow_nums)
                if cc > 0:
                    cooc_candidates.append((cc, n))

            cooc_candidates.sort(key=lambda x: -x[0])
            cooc_nums = [n for _, n in cooc_candidates[:2]]

            return shadow_nums, cooc_nums

    # ==================================================================
    # 模块三：变体生成
    # ==================================================================

    def generate_variants(self, back_pair, shadow_nums, cooc_nums, window):
        """
        为同一个后区组合生成2个前区变体
        
        变体1：Top 3影子 + Top 2共现
        变体2：Top 3影子 + 另外2个（轮换）
        
        如果号码不够，从全局补充
        """
        variants = []

        # 变体1：影子 + 共现
        combo1 = list(shadow_nums) + list(cooc_nums[:2])
        if len(combo1) < 5:
            # 补充
            used = set(combo1)
            for n in range(1, 36):
                if n not in used:
                    combo1.append(n)
                    used.add(n)
                    if len(combo1) >= 5:
                        break
        variants.append(sorted(combo1[:5]))

        # 变体2：影子 + 轮换共现
        # 从共现候选池中取另外2个
        hist = window[-30:] if len(window) > 30 else window
        # 构建共现候选池（排除已用的）
        cooc = [[0] * 35 for _ in range(35)]
        for _, _, front, _ in hist:
            for i in range(5):
                for j in range(i + 1, 5):
                    a, b = front[i] - 1, front[j] - 1
                    cooc[a][b] += 1
                    cooc[b][a] += 1

        used = set(shadow_nums)
        used.update(cooc_nums[:2])
        alt_candidates = []
        for n in range(1, 36):
            if n in used:
                continue
            cc = sum(cooc[n - 1][s - 1] for s in shadow_nums)
            if cc > 0:
                alt_candidates.append((cc, n))
        alt_candidates.sort(key=lambda x: -x[0])
        alt_nums = [n for _, n in alt_candidates[:2]]

        combo2 = list(shadow_nums) + list(alt_nums)
        if len(combo2) < 5:
            used2 = set(combo2)
            for n in range(1, 36):
                if n not in used2:
                    combo2.append(n)
                    used2.add(n)
                    if len(combo2) >= 5:
                        break
        variants.append(sorted(combo2[:5]))

        return variants

    # ==================================================================
    # 模块四：主预测
    # ==================================================================

    def predict(self, window, date, period, **kw):
        """
        V146 主预测：后区优先·历史回放
        """
        # 1. 后区预测（Top 3）
        back_pairs = self.predict_back(window)

        # 2. 对每个后区组合，历史回放
        all_tickets = []
        used_combos = set()

        for bp in back_pairs:
            # 历史回放
            shadow_nums, cooc_nums = self.historical_playback(bp, window)

            if len(shadow_nums) < 3:
                # 影子号码不够，退回到30期频率
                hist = window[-30:] if len(window) > 30 else window
                freq = Counter()
                for _, _, front, _ in hist:
                    for n in front:
                        freq[n] += 1
                shadow_nums = [n for n, _ in freq.most_common(3)]

            # 生成2个变体
            variants = self.generate_variants(bp, shadow_nums, cooc_nums, window)

            for variant in variants:
                key = tuple(variant)
                if key not in used_combos:
                    used_combos.add(key)
                    strategy = f'V146后区优先-{bp[0]},{bp[1]}'
                    all_tickets.append({
                        'front': variant,
                        'back': list(bp),
                        'strategy': strategy,
                    })

        # 取前5注
        # 确保5注使用不同的后区组合（最多2注共享同一个后区）
        tickets = []
        back_count = {}
        for ticket in all_tickets:
            if len(tickets) >= 5:
                break
            bk = tuple(ticket['back'])
            if back_count.get(bk, 0) < 2:
                back_count[bk] = back_count.get(bk, 0) + 1
                tickets.append(ticket)

        # 如果不够5注，补充
        if len(tickets) < 5:
            for ticket in all_tickets:
                if len(tickets) >= 5:
                    break
                if not any(t['front'] == ticket['front'] for t in tickets):
                    tickets.append(ticket)

        return {
            'period': period,
            'date': list(date),
            'model': 'V146',
            'tickets': tickets[:5],
        }

    # ==================================================================
    # 回测
    # ==================================================================

    def backtest(self):
        """V146 回测"""
        ws = 25
        n = len(self.draws)

        tfh = tbh = tt = 0
        pc = Counter()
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
                    'strategy': ticket.get('strategy', ''),
                })

            if bpl > 0:
                pc[bpl] += 1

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

        return {'summary': summary, 'results': all_r, 'prize_counts': pc, 'period_prizes': {}}


# ============================
# 主程序
# ============================

if __name__ == '__main__':
    with open('/workspace/all_draws_extracted.json') as f:
        data = json.load(f)

    draws = [(d['period'], tuple(d['date']), d['front'], d['back']) for d in data]
    print(f"加载 {len(draws)} 期数据")

    p = DltV146()
    p.load(draws)

    print("\n" + "=" * 70)
    print("V146 回测开始")
    print("=" * 70)
    print("V146 = 后区优先·历史回放")
    print("核心改进：")
    print("1. 范式反转 - 后区优先预测，前区历史回放")
    print("2. 后区Top 3 + 每个后区2个前区变体")
    print("3. 历史回放 - 后区出现时，前区最常出现的号码")
    print("=" * 70)

    r = p.backtest()

    with open('/workspace/batch_v146_results.json', 'w', encoding='utf-8') as f:
        json.dump(r, f, ensure_ascii=False, indent=2)

    s = r['summary']
    print("\n" + "=" * 70)
    print("V146 关键指标")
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
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V147 — 前后联动·历史回放匹配
====================================

【核心变革】

V146的突破：后区优先使前区3+后区2同时出现从0→2次
但后区2命中率从15降到了6

V147 = V144前区强预测 + V146历史回放联动

核心思路：
  1. 前区：用V144的多模型投票（已验证前区4+命中1次）
  2. 后区：用V144的强预测（已验证后区2命中15次）
  3. 联动：用V146的历史回放匹配前区和后区
  4. 关键：不是"前区→后区"或"后区→前区"，而是"历史匹配"

================================================================================
【V147 双轨联动】
================================================================================

Track 1 — 前区驱动（3注）
  Generate 5 front combos using V144 multi-model ensemble
  For each combo, find the back pair that appears most frequently with these numbers
  → 3 tickets where front is the primary driver

Track 2 — 后区驱动（2注）
  Generate 5 back pairs using V144 back prediction
  For each pair, find the front numbers that appear most frequently
  → 2 tickets where back is the primary driver

This ensures:
  - When front is strong, back is matched (Track 1)
  - When back is strong, front is matched (Track 2)
  - Combined: 5 tickets covering both scenarios
"""

import json, math, sys, random
from collections import Counter
from itertools import combinations

ALL_BACK_PAIRS = [(i, j) for i in range(1, 13) for j in range(i + 1, 13)]
ZONES = {1: range(1, 8), 2: range(8, 15), 3: range(15, 22), 4: range(22, 29), 5: range(29, 36)}


class DltV147:
    """V147 — 前后联动·历史回放匹配"""

    def __init__(self):
        self.draws = []

    def load(self, draws):
        self.draws = list(draws)

    # ==================================================================
    # 模块一：前区预测（V144多模型）
    # ==================================================================

    def predict_front(self, window):
        """V144多模型前区预测，返回5个前区组合"""
        last_front = window[-1][2]
        n = len(window)
        weights = [0.5 + 0.5 * (i + 1) / n for i in range(n)]

        # 1. 位置模型
        pos_dist = [Counter() for _ in range(5)]
        pos_hot = [Counter() for _ in range(5)]
        pos_miss = [[n] * 36 for _ in range(5)]
        pos_trans = [[Counter() for _ in range(36)] for _ in range(5)]

        for idx, (_, _, front, _) in enumerate(window):
            w = weights[idx]
            for p, num in enumerate(front):
                pos_dist[p][num] += w

        for idx, (_, _, front, _) in enumerate(reversed(window[-8:])):
            w = 1.0 - idx * 0.1
            for p, num in enumerate(front):
                pos_hot[p][num] += w

        for idx, (_, _, front, _) in enumerate(reversed(window)):
            for p, n in enumerate(front):
                pos_miss[p][n] = min(pos_miss[p][n], idx)

        for i in range(1, len(window)):
            prev_front = window[i - 1][2]
            curr_front = window[i][2]
            w = weights[i]
            for p in range(5):
                for prev_n in prev_front:
                    pos_trans[p][prev_n][curr_front[p]] += w

        # 位置范围
        pos_ranges = []
        for p in range(5):
            vals = [front[p] for _, _, front, _ in window]
            pos_ranges.append((min(vals), max(vals)))

        # 对每个位置评分
        position_candidates = []
        for p in range(5):
            candidates = []
            lo, hi = pos_ranges[p]
            for n in range(lo, hi + 1):
                max_freq = max(pos_dist[p].values()) if pos_dist[p] else 1
                max_hot = max(pos_hot[p].values()) if pos_hot[p] else 1
                freq_score = pos_dist[p].get(n, 0) / max_freq
                hot_score = pos_hot[p].get(n, 0) / max_hot
                m = pos_miss[p][n]
                miss_score = 0.1 if m <= 3 else (0.3 if m <= 8 else (0.7 if m <= 15 else (1.0 if m <= 25 else 0.5)))
                trans_score = 0
                for prev_n in last_front:
                    mt = max(pos_trans[p][prev_n].values()) if pos_trans[p][prev_n] else 1
                    ts = pos_trans[p][prev_n].get(n, 0) / mt
                    if ts > trans_score:
                        trans_score = ts
                score = freq_score * 0.30 + hot_score * 0.25 + miss_score * 0.25 + trans_score * 0.20
                candidates.append((score, n))
            candidates.sort(key=lambda x: -x[0])
            position_candidates.append(candidates)

        # 生成5个前区组合
        combos = []
        used = set()
        for shift in range(5):
            combo = []
            for p in range(5):
                c = position_candidates[p]
                idx = min(shift, len(c) - 1) if shift > 0 else 0
                combo.append(c[idx][1])
            combo.sort()
            if len(set(combo)) == 5 and tuple(combo) not in used:
                used.add(tuple(combo))
                combos.append(combo)
            if len(combos) >= 5:
                break

        # 补充到5个
        while len(combos) < 5:
            combo = []
            for p in range(5):
                c = position_candidates[p]
                idx = random.randint(0, min(2, len(c) - 1))
                combo.append(c[idx][1])
            combo.sort()
            if len(set(combo)) == 5 and tuple(combo) not in used:
                used.add(tuple(combo))
                combos.append(combo)

        return combos[:5]

    # ==================================================================
    # 模块二：后区预测（V144三重预测）
    # ==================================================================

    def predict_back(self, window):
        """V144后区三重预测，返回5个后区组合"""
        n = len(window)
        weights = [0.5 + 0.5 * (i + 1) / n for i in range(n)]
        last_back = window[-1][3]

        b1_freq, b2_freq = Counter(), Counter()
        b_cooc = [[0.0] * 12 for _ in range(12)]
        b_trans = [[0.0] * 12 for _ in range(12)]
        b_miss = [n] * 12
        b_hot = Counter()
        b_pair_freq = Counter()

        for idx, (_, _, _, back) in enumerate(window):
            w = weights[idx]
            b1_freq[back[0]] += w
            b2_freq[back[1]] += w
            a, b = back[0] - 1, back[1] - 1
            b_cooc[a][b] += w
            b_cooc[b][a] += w
            b_pair_freq[tuple(sorted(back))] += 1

        for i in range(1, len(window)):
            prev_back = window[i - 1][3]
            curr_back = window[i][3]
            w = weights[i]
            for a in prev_back:
                for b in curr_back:
                    b_trans[a - 1][b - 1] += w

        for idx, (_, _, _, back) in enumerate(reversed(window)):
            for b in back:
                b_miss[b - 1] = min(b_miss[b - 1], idx)

        for idx, (_, _, _, back) in enumerate(reversed(window[-8:])):
            w = 1.0 - idx * 0.1
            for b in back:
                b_hot[b] += w

        max_b1 = max(b1_freq.values()) or 1
        max_b2 = max(b2_freq.values()) or 1
        max_bc = max(max(row) for row in b_cooc) or 1
        max_bt = max(max(row) for row in b_trans) or 1
        max_bh = max(b_hot.values()) or 1
        max_bf = max(b_pair_freq.values()) or 1

        scored_pairs = []
        for bp in ALL_BACK_PAIRS:
            b1, b2 = bp
            pos_score = (b1_freq.get(b1, 0) / max_b1 + b2_freq.get(b2, 0) / max_b2) / 2
            cooc_score = b_cooc[b1 - 1][b2 - 1] / max_bc
            trans_score = sum(b_trans[prev_b - 1][b1 - 1] + b_trans[prev_b - 1][b2 - 1] for prev_b in last_back) / (2 * max_bt)
            miss_score = sum(0.1 if m <= 3 else (0.3 if m <= 8 else (0.7 if m <= 15 else (1.0 if m <= 25 else 0.5))) for m in [b_miss[b1 - 1], b_miss[b2 - 1]]) / 2
            hot_score = (b_hot.get(b1, 0) / max_bh + b_hot.get(b2, 0) / max_bh) / 2
            freq_score = b_pair_freq.get(bp, 0) / max_bf
            total = pos_score * 0.20 + cooc_score * 0.20 + trans_score * 0.20 + miss_score * 0.15 + hot_score * 0.15 + freq_score * 0.10
            scored_pairs.append((total, list(bp)))

        scored_pairs.sort(key=lambda x: -x[0])
        return [bp for _, bp in scored_pairs[:5]]

    # ==================================================================
    # 模块三：历史回放匹配
    # ==================================================================

    def build_historical_assoc(self, window):
        """
        构建历史关联矩阵：
          front_to_back[n][bp] = 前区号码n与后区组合bp同时出现的次数
          back_to_front[bp][n] = 后区组合bp与前区号码n同时出现的次数
        """
        n = len(window)
        weights = [0.5 + 0.5 * (i + 1) / n for i in range(n)]

        ftb = {}
        btf = {}

        for idx, (_, _, front, back) in enumerate(window):
            w = weights[idx]
            bp = tuple(sorted(back))

            for fn in front:
                ftb.setdefault(fn, Counter())[bp] += w

            for fn in front:
                btf.setdefault(bp, Counter())[fn] += w

        return {'ftb': ftb, 'btf': btf}

    def match_back_for_front(self, front_combo, assoc, back_pairs):
        """前区驱动：对前区组合，找到匹配度最高的后区"""
        ftb = assoc['ftb']
        scores = []
        for bp in back_pairs:
            bk = tuple(bp)
            score = sum(ftb.get(n, Counter()).get(bk, 0) for n in front_combo)
            scores.append((score, bp))
        scores.sort(key=lambda x: -x[0])
        return scores[0][1] if scores else back_pairs[0]

    def match_front_for_back(self, back_pair, assoc, front_combos):
        """后区驱动：对后区组合，找到匹配度最高的前区"""
        btf = assoc['btf']
        bk = tuple(back_pair)
        front_hist = btf.get(bk, Counter())
        if not front_hist:
            return front_combos[0] if front_combos else [1, 2, 3, 4, 5]

        # 从历史中取前区号码
        top_nums = [n for n, _ in front_hist.most_common(5)]
        if len(top_nums) >= 5:
            return sorted(top_nums[:5])
        # 补充
        used = set(top_nums)
        for n in range(1, 36):
            if n not in used:
                top_nums.append(n)
                used.add(n)
                if len(top_nums) >= 5:
                    break
        return sorted(top_nums[:5])

    # ==================================================================
    # 模块四：主预测
    # ==================================================================

    def predict(self, window, date, period, **kw):
        """V147 主预测：前后联动·历史回放匹配"""
        # 1. 前区预测（5个组合）
        front_combos = self.predict_front(window)

        # 2. 后区预测（5个组合）
        back_pairs = self.predict_back(window)

        # 3. 历史关联矩阵
        assoc = self.build_historical_assoc(window)

        # 4. Track 1：前区驱动（3注）
        used_back = set()
        track1 = []
        for i, combo in enumerate(front_combos[:3]):
            bp = self.match_back_for_front(combo, assoc, back_pairs)
            used_back.add(tuple(bp))
            track1.append({
                'front': sorted(combo),
                'back': list(bp),
                'strategy': f'V147前区驱动-注{i+1}',
            })

        # 5. Track 2：后区驱动（2注）
        track2 = []
        unused_back = [bp for bp in back_pairs if tuple(bp) not in used_back]
        # 确保有足够后区
        while len(unused_back) < 2:
            for bp in back_pairs:
                if tuple(bp) not in used_back:
                    unused_back.append(bp)
                    if len(unused_back) >= 2:
                        break
            if len(unused_back) < 2:
                unused_back = back_pairs[:2]

        for i, bp in enumerate(unused_back[:2]):
            combo = self.match_front_for_back(bp, assoc, front_combos)
            track2.append({
                'front': sorted(combo),
                'back': list(bp),
                'strategy': f'V147后区驱动-注{len(track1)+i+1}',
            })

        # 6. 合并（先取Track 1，再取Track 2，确保5注）
        all_tickets = track1 + track2
        # 去重
        seen = set()
        tickets = []
        for t in all_tickets:
            key = (tuple(t['front']), tuple(t['back']))
            if key not in seen:
                seen.add(key)
                tickets.append(t)
            if len(tickets) >= 5:
                break

        # 如果不够5注，补充
        if len(tickets) < 5:
            for combo in front_combos:
                if len(tickets) >= 5:
                    break
                for bp in back_pairs:
                    if len(tickets) >= 5:
                        break
                    key = (tuple(sorted(combo)), tuple(bp))
                    if key not in seen:
                        seen.add(key)
                        tickets.append({
                            'front': sorted(combo),
                            'back': list(bp),
                            'strategy': f'V147补充-注{len(tickets)+1}',
                        })

        return {
            'period': period,
            'date': list(date),
            'model': 'V147',
            'tickets': tickets[:5],
        }

    # ==================================================================
    # 回测
    # ==================================================================

    def backtest(self):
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

    p = DltV147()
    p.load(draws)

    print("\n" + "=" * 70)
    print("V147 回测开始")
    print("=" * 70)
    print("V147 = 前后联动·历史回放匹配")
    print("核心改进：")
    print("1. 前区驱动（3注）+ 后区驱动（2注）双轨策略")
    print("2. 历史回放匹配：前区→后区 & 后区→前区双向联动")
    print("3. V144强预测 + V146联动机制融合")
    print("=" * 70)

    r = p.backtest()

    with open('/workspace/batch_v147_results.json', 'w', encoding='utf-8') as f:
        json.dump(r, f, ensure_ascii=False, indent=2)

    s = r['summary']
    print("\n" + "=" * 70)
    print("V147 关键指标")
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
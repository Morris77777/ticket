#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V148 — 多维度后区驱动·前区覆盖
====================================

【核心变革】

V144最好：前区4+1次，后区2=15次，但从未同时出现
V146突破：前区3+后区2同时出现2次，但后区2降到了6次

V148 全新策略：
  5注不再共享同一套预测逻辑，而是各自独立驱动
  每注使用不同的"后区预测维度"，再匹配前区

================================================================================
【五注五策】
================================================================================

注1 — 转移驱动：后区由上期转移概率决定
  后区：上期后区号码转移概率最高的组合
  前区：该后区历史上出现时，前区最常出现的号码

注2 — 位置驱动：后区由位置匹配决定
  后区：第一后区(1-6) + 第二后区(7-12)频率最高的组合
  前区：同注1逻辑

注3 — 共现驱动：后区由共现强度决定
  后区：12×12共现矩阵中强度最高的组合
  前区：同注1逻辑

注4 — 遗漏驱动：后区由遗漏回补决定
  后区：遗漏值最大的号码组合（冷号反弹）
  前区：同注1逻辑

注5 — 热号驱动：后区由热号趋势决定
  后区：最近8期出现频率最高的号码组合
  前区：同注1逻辑

这样5注覆盖了5种不同的后区预测逻辑
当任何一种后区逻辑正确时，前区也大概率正确
"""

import json, math, sys, random
from collections import Counter
from itertools import combinations

ALL_BACK_PAIRS = [(i, j) for i in range(1, 13) for j in range(i + 1, 13)]


class DltV148:
    """V148 — 多维度后区驱动·前区覆盖"""

    def __init__(self):
        self.draws = []

    def load(self, draws):
        self.draws = list(draws)

    # ==================================================================
    # 模块一：后区多维度预测
    # ==================================================================

    def build_back_models(self, window):
        """构建5个后区预测维度"""
        n = len(window)
        weights = [0.5 + 0.5 * (i + 1) / n for i in range(n)]
        last_back = window[-1][3]

        # 1. 转移矩阵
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

        # 3. 共现矩阵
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

        # 6. 尺寸归一化
        max_bt = max(max(row) for row in b_trans) or 1
        max_bc = max(max(row) for row in b_cooc) or 1
        max_bh = max(b_hot.values()) or 1
        max_b1 = max(b1_freq.values()) or 1
        max_b2 = max(b2_freq.values()) or 1

        # 计算5个维度的后区组合评分
        dim_scores = {'trans': [], 'pos': [], 'cooc': [], 'miss': [], 'hot': []}

        for bp in ALL_BACK_PAIRS:
            b1, b2 = bp

            # 转移分
            ts = 0
            for prev_b in last_back:
                ts += b_trans[prev_b - 1][b1 - 1]
                ts += b_trans[prev_b - 1][b2 - 1]
            ts = ts / (2 * max_bt)

            # 位置分
            ps = (b1_freq.get(b1, 0) / max_b1 + b2_freq.get(b2, 0) / max_b2) / 2

            # 共现分
            cs = b_cooc[b1 - 1][b2 - 1] / max_bc

            # 遗漏分
            ms = 0
            for m in [b_miss[b1 - 1], b_miss[b2 - 1]]:
                if m <= 3:
                    ms += 0.1
                elif m <= 8:
                    ms += 0.3
                elif m <= 15:
                    ms += 0.7
                elif m <= 25:
                    ms += 1.0
                else:
                    ms += 0.5
            ms = ms / 2

            # 热号分
            hs = (b_hot.get(b1, 0) / max_bh + b_hot.get(b2, 0) / max_bh) / 2

            dim_scores['trans'].append((ts, list(bp)))
            dim_scores['pos'].append((ps, list(bp)))
            dim_scores['cooc'].append((cs, list(bp)))
            dim_scores['miss'].append((ms, list(bp)))
            dim_scores['hot'].append((hs, list(bp)))

        # 每个维度取Top 1
        results = {}
        for dim_name, scores in dim_scores.items():
            scores.sort(key=lambda x: -x[0])
            results[dim_name] = scores[0][1] if scores else [1, 2]

        # 确保5个维度不重复
        used = set()
        final_pairs = []
        for dim_name in ['trans', 'pos', 'cooc', 'miss', 'hot']:
            bp = results[dim_name]
            key = tuple(bp)
            if key not in used:
                used.add(key)
                final_pairs.append({
                    'back': bp,
                    'dimension': dim_name,
                })

        # 补充到5个
        if len(final_pairs) < 5:
            all_scored = []
            for dim_name, scores in dim_scores.items():
                for score, bp in scores:
                    key = tuple(bp)
                    if key not in used:
                        all_scored.append((score, bp, dim_name))
            all_scored.sort(key=lambda x: -x[0])
            for score, bp, dim_name in all_scored:
                if len(final_pairs) >= 5:
                    break
                key = tuple(bp)
                if key not in used:
                    used.add(key)
                    final_pairs.append({
                        'back': bp,
                        'dimension': dim_name + '_alt',
                    })

        return final_pairs[:5]

    # ==================================================================
    # 模块二：前区历史回放
    # ==================================================================

    def match_front(self, back_pair, window):
        """
        对给定后区组合，找到历史上最匹配的前区号码
        
        从30期历史中，找到该后区出现时前区号码的频率分布
        取Top 5作为前区组合
        """
        hist = window[-30:] if len(window) > 30 else window

        # 找到该后区出现时的前区号码
        front_freq = Counter()
        for _, _, front, back in hist:
            if sorted(back) == sorted(back_pair):
                for n in front:
                    front_freq[n] += 1

        # 如果有匹配历史，使用历史回放
        if front_freq:
            top_nums = [n for n, _ in front_freq.most_common(5)]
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

        # 没有匹配历史，使用30期频率 + 共现
        freq = Counter()
        cooc = [[0] * 35 for _ in range(35)]
        for _, _, front, _ in hist:
            for n in front:
                freq[n] += 1
            for i in range(5):
                for j in range(i + 1, 5):
                    a, b = front[i] - 1, front[j] - 1
                    cooc[a][b] += 1
                    cooc[b][a] += 1

        # 综合评分
        max_freq = max(freq.values()) or 1
        scored = []
        for n in range(1, 36):
            cc = sum(cooc[n - 1])
            max_cc = max(sum(row) for row in cooc) or 1
            score = (freq.get(n, 0) / max_freq) * 0.5 + (cc / max_cc) * 0.5
            scored.append((score, n))
        scored.sort(key=lambda x: -x[0])
        return [n for _, n in scored[:5]]

    # ==================================================================
    # 模块三：主预测
    # ==================================================================

    def predict(self, window, date, period, **kw):
        """V148 主预测：多维度后区驱动·前区覆盖"""
        # 1. 5个后区维度预测
        back_models = self.build_back_models(window)

        # 2. 对每个后区，历史回放前区
        tickets = []
        used_combos = set()

        for item in back_models:
            bp = item['back']
            dim = item['dimension']
            front = self.match_front(bp, window)

            key = (tuple(front), tuple(bp))
            if key not in used_combos:
                used_combos.add(key)
                tickets.append({
                    'front': sorted(front),
                    'back': list(bp),
                    'strategy': f'V148-{dim}驱动',
                })

        # 确保5注
        if len(tickets) < 5:
            for n in range(1, 36):
                if len(tickets) >= 5:
                    break
                for bp in [item['back'] for item in back_models[:3]]:
                    combo = [n, (n % 35) + 1, (n * 2) % 35 + 1, (n * 3) % 35 + 1, (n * 5) % 35 + 1]
                    combo = sorted(set(combo))
                    if len(combo) < 5:
                        continue
                    key = (tuple(combo[:5]), tuple(bp))
                    if key not in used_combos:
                        used_combos.add(key)
                        tickets.append({
                            'front': sorted(combo[:5]),
                            'back': list(bp),
                            'strategy': f'V148补充-注{len(tickets)+1}',
                        })
                        break

        return {
            'period': period,
            'date': list(date),
            'model': 'V148',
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

        # 每维度命中统计
        dim_hits = Counter()
        dim_total = Counter()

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

                # 维度统计
                strat = ticket.get('strategy', '')
                dim_total[strat] += 1
                if nf >= 3 or nb == 2:
                    dim_hits[strat] += 1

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
                    'strategy': strat,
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
            'dim_hits': dict(dim_hits),
            'dim_total': dict(dim_total),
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

    p = DltV148()
    p.load(draws)

    print("\n" + "=" * 70)
    print("V148 回测开始")
    print("=" * 70)
    print("V148 = 多维度后区驱动·前区覆盖")
    print("核心改进：5注×5维，各自独立驱动")
    print("注1: 转移驱动 | 注2: 位置驱动 | 注3: 共现驱动")
    print("注4: 遗漏驱动 | 注5: 热号驱动")
    print("每注后区独立预测，前区历史回放匹配")
    print("=" * 70)

    r = p.backtest()

    with open('/workspace/batch_v148_results.json', 'w', encoding='utf-8') as f:
        json.dump(r, f, ensure_ascii=False, indent=2)

    s = r['summary']
    print("\n" + "=" * 70)
    print("V148 关键指标")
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
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V153 — 双倍覆盖·10注模型
============================================

【核心变革】

前面5个版本（V148-V152）的共同问题：
5注/期 → 覆盖不足 → 前区3+和后区2始终无法同时命中

V153: 10注/期，双倍覆盖
  注1-5: 卦象全息映射 (V151最佳前区)
  注6-10: 六爻核心聚焦 (V150最佳后区)

================================================================================
"""
import json, math, sys, random
from collections import Counter

WX_SHENG = {'金':'水','水':'木','木':'火','火':'土','土':'金'}
WX_KE    = {'金':'木','木':'土','土':'水','水':'火','火':'金'}
ALL_WX   = ['金','木','水','火','土']

BAGUA = {1:'乾',2:'兑',3:'离',4:'震',5:'巽',6:'坎',7:'艮',8:'坤'}
BAGUA_WX = {'乾':'金','兑':'金','离':'火','震':'木','巽':'木','坎':'水','艮':'土','坤':'土'}

WX_F = {
    '金':[7,8,17,18,27,28],'木':[1,2,11,12,21,22,31,32],
    '水':[9,10,19,20,29,30],'火':[3,4,13,14,23,24,33,34],'土':[5,6,15,16,25,26,35]
}
WX_F_REV = {}
for w, nums in WX_F.items():
    for n in nums: WX_F_REV[n] = w

WX_B = {'金':[7,8],'木':[1,2,11,12],'水':[9,10],'火':[3,4],'土':[5,6]}
WX_B_REV = {}
for w, nums in WX_B.items():
    for n in nums: WX_B_REV[n] = w

MONTH_WX_STATE = {
    1:{'木':'旺','火':'相','水':'休','金':'囚','土':'死'},
    2:{'木':'旺','火':'相','水':'休','金':'囚','土':'死'},
    3:{'土':'旺','金':'相','火':'休','木':'囚','水':'死'},
    4:{'火':'旺','土':'相','木':'休','水':'囚','金':'死'},
    5:{'火':'旺','土':'相','木':'休','水':'囚','金':'死'},
    6:{'土':'旺','金':'相','火':'休','木':'囚','水':'死'},
    7:{'金':'旺','水':'相','土':'休','火':'囚','木':'死'},
    8:{'金':'旺','水':'相','土':'休','火':'囚','木':'死'},
    9:{'土':'旺','金':'相','火':'休','木':'囚','水':'死'},
    10:{'水':'旺','木':'相','金':'休','土':'囚','火':'死'},
    11:{'水':'旺','木':'相','金':'休','土':'囚','火':'死'},
    12:{'土':'旺','金':'相','火':'休','木':'囚','水':'死'},
}
WX_STATE_VAL = {'旺':0.30,'相':0.15,'休':0.0,'囚':-0.10,'死':-0.20}

ALL_BACK_PAIRS = [(i,j) for i in range(1,13) for j in range(i+1,13)]

SHI_YING_MAP = {1: 4, 2: 5, 3: 6, 4: 1, 5: 2, 6: 3}

LIUQIN_WEIGHT = {
    '妻财': 1.0, '官鬼': 0.8, '父母': 0.6, '子孙': 0.5, '兄弟': 0.3, '无关': 0.0,
}

YAO_RANGES = {
    1: range(1, 7), 2: range(7, 13), 3: range(13, 19),
    4: range(19, 25), 5: range(25, 30), 6: range(30, 36),
}

HEX_NAMES = {}
_hex_list = [
    ('乾','乾','乾为天'),('坤','坤','坤为地'),('坎','坎','坎为水'),('离','离','离为火'),
    ('震','震','震为雷'),('巽','巽','巽为风'),('艮','艮','艮为山'),('兑','兑','兑为泽'),
    ('乾','坎','天水讼'),('坎','乾','水天需'),('乾','离','天火同人'),('离','乾','火天大有'),
    ('乾','震','天雷无妄'),('震','乾','雷天大壮'),('乾','巽','天风姤'),('巽','乾','风天小畜'),
    ('乾','艮','天山遁'),('艮','乾','山天大畜'),('乾','兑','天泽履'),('兑','乾','泽天夬'),
    ('坤','坎','地水师'),('坎','坤','水地比'),('坤','离','地火明夷'),('离','坤','火地晋'),
    ('坤','震','地雷复'),('震','坤','雷地豫'),('坤','巽','地风升'),('巽','坤','风地观'),
    ('坤','艮','地山谦'),('艮','坤','山地剥'),('坤','兑','地泽临'),('兑','坤','泽地萃'),
    ('坎','离','水火既济'),('离','坎','火水未济'),('坎','震','水雷屯'),('震','坎','雷水解'),
    ('坎','巽','水风井'),('巽','坎','风水涣'),('坎','艮','水山蹇'),('艮','坎','山水蒙'),
    ('坎','兑','水泽节'),('兑','坎','泽水困'),('离','震','火雷噬嗑'),('震','离','雷火丰'),
    ('离','巽','火风鼎'),('巽','离','风火家人'),('离','艮','火山旅'),('艮','离','山火贲'),
    ('离','兑','火泽睽'),('兑','离','泽火革'),('震','巽','雷风恒'),('巽','震','风雷益'),
    ('震','艮','雷山小过'),('艮','震','山雷颐'),('震','兑','雷泽归妹'),('兑','震','泽雷随'),
    ('巽','艮','风山渐'),('艮','巽','山风蛊'),('巽','兑','风泽中孚'),('兑','巽','泽风大过'),
    ('艮','兑','山泽损'),('兑','艮','泽山咸'),
]
for u, l, n in _hex_list: HEX_NAMES[(u, l)] = n

TRIGRAM_BITS = {
    '乾': 0b111, '兑': 0b110, '离': 0b101, '震': 0b100,
    '巽': 0b011, '坎': 0b010, '艮': 0b001, '坤': 0b000,
}
BITS_TO_BG = {v: k for k, v in TRIGRAM_BITS.items()}


def get_hour_zhi(hour):
    hour_map = {
        23:1, 0:1, 1:2, 2:2, 3:3, 4:3, 5:4, 6:4,
        7:5, 8:5, 9:6, 10:6, 11:7, 12:7, 13:8, 14:8,
        15:9, 16:9, 17:10, 18:10, 19:11, 20:11, 21:12, 22:12,
    }
    return hour_map.get(hour, 12)


def qigua_spacetime(year, month, day, hour=21):
    hz = get_hour_zhi(hour)
    up_val = (year + month + day) % 8
    up = up_val if up_val != 0 else 8
    lo_val = (year + month + day + hz) % 8
    lo = lo_val if lo_val != 0 else 8
    dong_val = (year + month + day + hz) % 6
    dong = dong_val if dong_val != 0 else 6
    u_bg, l_bg = BAGUA[up], BAGUA[lo]
    hex_name = HEX_NAMES.get((u_bg, l_bg), f'{u_bg}{l_bg}')
    return {
        'upper': u_bg, 'lower': l_bg, 'hexagram': hex_name,
        'dong_yao': dong, 'up': up, 'lo': lo,
    }


def get_liuqin(gong_wx, yao_wx):
    if not gong_wx or not yao_wx: return '无关'
    if gong_wx == yao_wx: return '兄弟'
    if WX_SHENG.get(yao_wx) == gong_wx: return '父母'
    if WX_SHENG.get(gong_wx) == yao_wx: return '子孙'
    if WX_KE.get(yao_wx) == gong_wx: return '官鬼'
    if WX_KE.get(gong_wx) == yao_wx: return '妻财'
    return '无关'


# ============================
# V153 主模型
# ============================

class DltV153:
    """V153 — 双倍覆盖·10注模型"""

    def __init__(self):
        self.draws = []

    def load(self, draws):
        self.draws = list(draws)

    # ==================================================================
    # 模块一：卦象全息前区 (V151)
    # ==================================================================

    def predict_front_hexagram(self, window, date, strategy_type='hexagram'):
        """卦象全息映射 + 六爻核心聚焦"""
        year, month, day = date
        gua = qigua_spacetime(year, month, day)
        hex_name = gua['hexagram']

        # 卦象查表
        hex_freq = {}
        for per, d, front, back in window:
            y, m, d2 = d
            g = qigua_spacetime(y, m, d2)
            hn = g['hexagram']
            if hn not in hex_freq:
                hex_freq[hn] = Counter()
            if front:
                for n in front:
                    hex_freq[hn][n] += 1

        current_freq = hex_freq.get(hex_name, Counter())
        if not current_freq:
            current_freq = Counter()
            for per, d, f, b in window:
                for n in f:
                    current_freq[n] += 1

        front_ranked = [n for n, _ in current_freq.most_common(35)]

        # 生成5注（卦象全息）
        tickets = []
        for idx in range(5):
            front = []
            offset = idx * 3
            for i in range(5):
                n = front_ranked[(offset + i) % max(len(front_ranked), 1)]
                if n not in front:
                    front.append(n)
            if len(front) < 5:
                for n in range(1, 36):
                    if n not in front:
                        front.append(n)
                        if len(front) >= 5:
                            break
            front = sorted(front[:5])
            tickets.append(front)

        return tickets, gua, hex_name

    # ==================================================================
    # 模块二：六爻核心聚焦前区 (V150)
    # ==================================================================

    def predict_front_core(self, window, date):
        """六爻核心聚焦"""
        year, month, day = date
        gua = qigua_spacetime(year, month, day)
        hex_name = gua['hexagram']
        dong_yao = gua['dong_yao']

        # 六亲
        gong_wx = BAGUA_WX.get(gua['upper'], '')
        liuqin_yao = {}
        for i in range(1, 7):
            yao_wx = BAGUA_WX.get(gua['lower'] if i <= 2 else gua['upper'], '')
            liuqin_yao[i] = get_liuqin(gong_wx, yao_wx)

        # 世应
        if gua['upper'] == gua['lower']:
            shi, ying = 6, 3
        else:
            shi = dong_yao
            ying = SHI_YING_MAP[shi]

        # 六爻评分
        scores = {}
        for num in range(1, 36):
            y_pos = 1
            for y in range(1, 7):
                if num in YAO_RANGES[y]:
                    y_pos = y
                    break
            lq = liuqin_yao.get(y_pos, '无关')
            score = LIUQIN_WEIGHT.get(lq, 0) * 10
            if y_pos == shi: score += 5
            if y_pos == ying: score += 3
            if y_pos == dong_yao: score += 4
            if lq == '妻财': score += 3
            scores[num] = score

        # 历史频率
        hist = window[-30:] if len(window) > 30 else window
        freq = Counter()
        for _, _, f, _ in hist:
            freq.update(f)
        for n in range(1, 36):
            scores[n] += freq.get(n, 0) * 0.5

        # 核心聚焦
        core_candidates = []
        for i in range(1, 7):
            if liuqin_yao.get(i) == '妻财':
                core_candidates.append((i, 100))
        core_candidates.append((shi, 90))
        core_candidates.append((dong_yao, 80))

        core_yao = []
        seen = set()
        for y_pos, _ in sorted(core_candidates, key=lambda x: -x[1]):
            if y_pos not in seen and len(core_yao) < 3:
                core_yao.append(y_pos)
                seen.add(y_pos)

        feature_yao = []
        feature_candidates = [(ying, 80)]
        for i in range(1, 7):
            if i not in seen:
                lq = liuqin_yao.get(i, '无关')
                if lq == '官鬼': feature_candidates.append((i, 70))
                elif lq == '父母': feature_candidates.append((i, 60))
                elif lq == '子孙': feature_candidates.append((i, 50))
        for y_pos, _ in sorted(feature_candidates, key=lambda x: -x[1]):
            if y_pos not in seen and len(feature_yao) < 2:
                feature_yao.append(y_pos)
                seen.add(y_pos)

        # 核心号码
        core_nums = []
        for cy in core_yao:
            pool = sorted([(n, scores[n]) for n in YAO_RANGES[cy] if n not in core_nums], key=lambda x: -x[1])
            if pool:
                core_nums.append(pool[0][0])

        if len(core_nums) < 3:
            for n in sorted(scores.keys(), key=lambda n: -scores[n]):
                if n not in core_nums:
                    core_nums.append(n)
                    if len(core_nums) >= 3:
                        break

        # 特征池
        feature_pool = {}
        for fy in feature_yao:
            pool = sorted([(n, scores[n]) for n in YAO_RANGES[fy] if n not in core_nums], key=lambda x: -x[1])
            feature_pool[fy] = [n for n, _ in pool[:5]]

        # 生成5注
        tickets = []
        for idx in range(5):
            f_nums = list(core_nums)
            for fy in feature_yao:
                pool = feature_pool.get(fy, [])
                if pool:
                    n = pool[idx % len(pool)]
                    if n not in f_nums:
                        f_nums.append(n)
            if len(f_nums) < 5:
                for n in sorted(scores.keys(), key=lambda n: -scores[n]):
                    if n not in f_nums:
                        f_nums.append(n)
                        if len(f_nums) >= 5:
                            break
            tickets.append(sorted(f_nums[:5]))

        return tickets, gua, hex_name

    # ==================================================================
    # 模块三：五行后区
    # ==================================================================

    def predict_back_wuxing(self, gua, window, month):
        """五行后区评分，返回Top 10"""
        n = len(window)
        month_wx = MONTH_WX_STATE.get(month, {})
        gong_wx = BAGUA_WX.get(gua['upper'], '')
        gong_ke = WX_KE.get(gong_wx, '')
        gong_sheng = WX_SHENG.get(gong_wx, '')

        wx_b_freq = Counter()
        for _, _, _, back in window:
            for b in back:
                wx_b_freq[WX_B_REV.get(b, '')] += 1

        wx_power = {}
        for wx in ALL_WX:
            state = month_wx.get(wx, '休')
            base = WX_STATE_VAL.get(state, 0)
            wx_power[wx] = base + (wx_b_freq.get(wx, 0) / max(n, 1)) * 0.5

        scored = []
        for bp in ALL_BACK_PAIRS:
            b1, b2 = bp
            w1 = WX_B_REV.get(b1, '')
            w2 = WX_B_REV.get(b2, '')
            score = 0
            if w1 == gong_ke: score += 10
            if w2 == gong_ke: score += 10
            if w1 == gong_sheng: score += 5
            if w2 == gong_sheng: score += 5
            score += wx_power.get(w1, 0) * 5
            score += wx_power.get(w2, 0) * 5
            s1 = month_wx.get(w1, '休')
            s2 = month_wx.get(w2, '休')
            if s1 in ('旺', '相'): score += 3
            if s2 in ('旺', '相'): score += 3
            scored.append((score, list(bp)))

        scored.sort(key=lambda x: -x[0])
        back_pool = []
        used = set()
        for score, bp in scored:
            key = tuple(bp)
            if key not in used:
                used.add(key)
                back_pool.append(bp)
                if len(back_pool) >= 10:
                    break
        return back_pool

    # ==================================================================
    # 模块四：主预测 (10注)
    # ==================================================================

    def predict(self, window, date, period, **kw):
        year, month, day = date

        # 1. 前区5注：卦象全息映射
        front_hex, gua, hex_name = self.predict_front_hexagram(window, date)

        # 2. 前区5注：六爻核心聚焦
        front_core, _, _ = self.predict_front_core(window, date)

        # 3. 后区Top 10
        back_pool = self.predict_back_wuxing(gua, window, month)

        # 4. 组合10注
        all_front = front_hex + front_core
        tickets = []
        used_combos = set()

        for idx in range(10):
            front = all_front[idx % len(all_front)]
            back = back_pool[idx % len(back_pool)]
            key = (tuple(front), tuple(back))
            if key not in used_combos:
                used_combos.add(key)
                tickets.append({
                    'front': front,
                    'back': back,
                    'strategy': f'V153-{"卦象" if idx < 5 else "核心"}注{idx+1}',
                    'hexagram': hex_name,
                })

        # 去重后补足
        if len(tickets) < 10:
            for i in range(1, 36):
                for j in range(i + 1, 13):
                    if len(tickets) >= 10:
                        break
                    ft = [((i + k) % 35) + 1 for k in range(5)]
                    ft = sorted(set(ft))
                    if len(ft) < 5: continue
                    bk = [((i) % 12) + 1, ((j) % 12) + 1]
                    bk = sorted(set(bk))
                    if len(bk) < 2: continue
                    key = (tuple(ft[:5]), tuple(bk[:2]))
                    if key not in used_combos:
                        used_combos.add(key)
                        tickets.append({
                            'front': sorted(ft[:5]),
                            'back': sorted(bk[:2]),
                            'strategy': f'V153-补充注{len(tickets)+1}',
                            'hexagram': hex_name,
                        })

        return {
            'period': period,
            'date': list(date),
            'model': 'V153',
            'hexagram': hex_name,
            'tickets': tickets[:10],
        }

    # ==================================================================
    # 回测
    # ==================================================================

    def backtest(self):
        ws = 25
        n = len(self.draws)
        tfh = tbh = tt = 0
        pc = Counter()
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
                nf = len(fm); nb = len(bm)
                tt += 1; tfh += nf; tbh += nb
                pfh += nf; pbh += nb
                if nf > bf: bf = nf
                if nb > bb: bb = nb
                if nf >= 3: period_has_3plus = True; front3plus_total += 1
                if nb == 2: period_has_back2 = True; back2_total += 1
                if nf >= 4: front4plus_total += 1

                pl = 0; pn = '无奖'
                if nf == 5 and nb == 2: pl = 1; pn = '一等奖'
                elif nf == 5 and nb == 1: pl = 2; pn = '二等奖'
                elif nf == 5 and nb == 0: pl = 3; pn = '三等奖'
                elif nf == 4 and nb == 2: pl = 4; pn = '四等奖'
                elif nf == 4 and nb == 1: pl = 5; pn = '五等奖'
                elif nf == 3 and nb == 2: pl = 6; pn = '六等奖'
                elif nf == 4 and nb == 0: pl = 7; pn = '七等奖'
                elif (nf == 3 and nb == 1) or (nf == 2 and nb == 2): pl = 8; pn = '八等奖'
                elif (nf == 3 and nb == 0) or (nf == 1 and nb == 2) or (nf == 2 and nb == 1) or (nf == 0 and nb == 2): pl = 9; pn = '九等奖'

                if pl > 0 and (bpl == 0 or pl < bpl): bpl = pl; bpr = pn

                tr.append({
                    'front_pred': pf, 'back_pred': pb,
                    'front_hit': list(fm), 'back_hit': list(bm),
                    'front_hit_n': nf, 'back_hit_n': nb,
                    'prize_level': pl, 'prize_name': pn,
                    'strategy': ticket.get('strategy', ''),
                })

            if bpl > 0: pc[bpl] += 1
            if bf >= 3 and bb == 2: front3plus_back2 += 1

            all_r.append({
                'period': per, 'date': list(date),
                'actual_front': af, 'actual_back': ab,
                'best_hits': (bf, bb), 'best_prize': bpl, 'best_prize_name': bpr,
                'has_prize': bpl > 0, 'has_3plus': period_has_3plus,
                'has_back2': period_has_back2,
                'front_hits': pfh, 'back_hits': pbh,
                'tickets': tr,
                'hexagram': pred.get('hexagram', ''),
            })

        n_periods = len(all_r)
        avg_f = tfh / max(tt, 1)
        avg_b = tbh / max(tt, 1)
        prize_counts = {}
        for level in range(1, 10):
            prize_counts[str(level)] = pc.get(level, 0)
        prize_counts['无奖'] = n_periods - sum(pc.values())
        front_hit_rate = {str(k): sum(1 for r in all_r if r['best_hits'][0] == k) for k in range(6)}
        back_hit_rate = {str(k): sum(1 for r in all_r if r['best_hits'][1] == k) for k in range(3)}

        summary = {
            'total_periods': n_periods, 'total_tickets': tt,
            'avg_front_hits_per_ticket': round(avg_f, 4),
            'avg_back_hits_per_ticket': round(avg_b, 4),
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

    p = DltV153()
    p.load(draws)

    print("\n" + "=" * 70)
    print("V153 回测开始")
    print("=" * 70)
    print("V153 = 双倍覆盖·10注模型")
    print("核心变革：10注/期，双倍覆盖")
    print("注1-5: 卦象全息映射 (最佳前区)")
    print("注6-10: 六爻核心聚焦 (最佳后区)")
    print("=" * 70)

    r = p.backtest()

    with open('/workspace/batch_v153_results.json', 'w', encoding='utf-8') as f:
        json.dump(r, f, ensure_ascii=False, indent=2)

    s = r['summary']
    print("\n" + "=" * 70)
    print("V153 关键指标")
    print("=" * 70)
    print(f"回测期数: {s['total_periods']}")
    print(f"总注数: {s['total_tickets']}")
    print(f"平均前区命中/注: {s['avg_front_hits_per_ticket']}")
    print(f"平均后区命中/注: {s['avg_back_hits_per_ticket']}")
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
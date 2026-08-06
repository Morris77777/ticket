#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V159 — 六爻动态核心·前后联动·10注密集覆盖
====================================================

【V158的经验】

V158的"3核心共享"：
  ✓ 前区4+命中1次（史上首次突破）
  ✓ 前区3+命中25次（历史最佳）
  ✗ 前区3+后区2同时出现0次（核心太僵化）

V159的"动态核心"：
  2绝对核心（世爻+动爻）→ 共享所有10注，提供稳定性
  1可变核心（每2注从不同能量场轮换）→ 提供多样性
  2辐射号码（每注不同）→ 拓展覆盖

【5组×2注 = 10注】

  组1(注1-2): 可变核心=妻财爻 + 辐射=五行旺相
  组2(注3-4): 可变核心=官鬼爻 + 辐射=应爻
  组3(注5-6): 可变核心=父母爻 + 辐射=热号
  组4(注7-8): 可变核心=子孙爻 + 辐射=五行旺相
  组5(注9-10): 可变核心=世应区 + 辐射=热号

【后区联动】
  前区的五行能量决定后区偏好的五行
  每组使用不同的后区五行偏好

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
    return {'upper': u_bg, 'lower': l_bg, 'hexagram': hex_name, 'dong_yao': dong}


def get_liuqin(gong_wx, yao_wx):
    if not gong_wx or not yao_wx: return '无关'
    if gong_wx == yao_wx: return '兄弟'
    if WX_SHENG.get(yao_wx) == gong_wx: return '父母'
    if WX_SHENG.get(gong_wx) == yao_wx: return '子孙'
    if WX_KE.get(yao_wx) == gong_wx: return '官鬼'
    if WX_KE.get(gong_wx) == yao_wx: return '妻财'
    return '无关'


def get_shi_ying(upper, lower, dong):
    if upper == lower: return 6, 3
    return dong, SHI_YING_MAP[dong]


# ============================
# V159 主模型
# ============================

class DltV159:
    """V159 — 六爻动态核心·前后联动"""

    def __init__(self):
        self.draws = []

    def load(self, draws):
        self.draws = list(draws)

    def analyze_hexagram(self, date):
        year, month, day = date
        gua = qigua_spacetime(year, month, day)
        u_wx = BAGUA_WX[gua['upper']]
        l_wx = BAGUA_WX[gua['lower']]
        gong_wx = BAGUA_WX[gua['upper']]
        
        yao_wxs = {1: l_wx, 2: l_wx, 3: u_wx, 4: u_wx, 5: u_wx, 6: u_wx}
        liuqin_yao = {}
        for i in range(1, 7):
            liuqin_yao[i] = get_liuqin(gong_wx, yao_wxs[i])
        
        shi, ying = get_shi_ying(gua['upper'], gua['lower'], gua['dong_yao'])
        
        liuqin_to_yaos = {}
        for y, lq in liuqin_yao.items():
            if lq not in liuqin_to_yaos:
                liuqin_to_yaos[lq] = []
            liuqin_to_yaos[lq].append(y)
        
        return {
            'gua': gua, 'yao_wxs': yao_wxs, 'liuqin_yao': liuqin_yao,
            'liuqin_to_yaos': liuqin_to_yaos,
            'shi': shi, 'ying': ying, 'hexagram': gua['hexagram'],
        }

    def score_all(self, window, date):
        """六爻评分所有35个前区号码"""
        year, month, day = date
        gua = qigua_spacetime(year, month, day)
        u_wx = BAGUA_WX[gua['upper']]
        l_wx = BAGUA_WX[gua['lower']]
        gong_wx = BAGUA_WX[gua['upper']]
        
        yao_wxs = {1: l_wx, 2: l_wx, 3: u_wx, 4: u_wx, 5: u_wx, 6: u_wx}
        liuqin_yao = {}
        for i in range(1, 7):
            liuqin_yao[i] = get_liuqin(gong_wx, yao_wxs[i])
        shi, ying = get_shi_ying(gua['upper'], gua['lower'], gua['dong_yao'])
        
        lq_weight = {'妻财': 1.0, '官鬼': 0.8, '父母': 0.6, '子孙': 0.5, '兄弟': 0.3, '无关': 0.0}
        month_wx = MONTH_WX_STATE.get(month, {})
        
        yao_ranges = {
            1: range(1, 7), 2: range(7, 13), 3: range(13, 19),
            4: range(19, 25), 5: range(25, 30), 6: range(30, 36),
        }
        
        scored = []
        for n in range(1, 36):
            n_wx = WX_F_REV.get(n, '')
            yao_pos = None
            for y, r in yao_ranges.items():
                if n in r:
                    yao_pos = y
                    break
            if yao_pos is None: continue
            
            y_wx = yao_wxs[yao_pos]
            lq = liuqin_yao[yao_pos]
            
            score = 0.0
            if n_wx == y_wx: score += 3.0
            score += lq_weight.get(lq, 0) * 2.0
            if yao_pos == gua['dong_yao']: score += 3.0
            if yao_pos == shi: score += 2.0
            elif yao_pos == ying: score += 1.5
            state = month_wx.get(n_wx, '休')
            score += WX_STATE_VAL.get(state, 0) * 5.0
            freq = sum(1 for _, _, f, _ in window[-20:] if n in f)
            score += freq * 0.2
            scored.append((score, n, yao_pos, lq, n_wx))
        
        scored.sort(key=lambda x: -x[0])
        return scored, gua, liuqin_yao, shi, ying

    def get_absolute_cores(self, scored, hex_info, count=2):
        """
        获取绝对核心（共享所有注）
        优先：世爻位 + 动爻位
        """
        shi = hex_info['shi']
        dong = hex_info['gua']['dong_yao']
        
        yao_ranges = {
            1: range(1, 7), 2: range(7, 13), 3: range(13, 19),
            4: range(19, 25), 5: range(25, 30), 6: range(30, 36),
        }
        
        yao_best = {}
        for y in range(1, 7):
            for s, n, yp, lq, w in scored:
                if yp == y:
                    yao_best[y] = n
                    break
        
        cores = []
        # 世爻
        if yao_best.get(shi) is not None:
            cores.append(yao_best[shi])
        # 动爻
        if yao_best.get(dong) is not None and yao_best[dong] not in cores:
            cores.append(yao_best[dong])
        
        # 补到2个
        for s, n, yp, lq, w in scored:
            if n not in cores:
                cores.append(n)
                if len(cores) >= count:
                    break
        
        return cores[:count]

    def get_variable_core(self, scored, hex_info, yao_positions, exclude):
        """
        从指定爻位获取可变核心号码
        """
        for s, n, yp, lq, w in scored:
            if yp in yao_positions and n not in exclude:
                return n
        # 补位
        for s, n, yp, lq, w in scored:
            if n not in exclude:
                return n
        return None

    def get_radial_numbers(self, window, date, scored, cores, yao_positions, count=2):
        """
        从指定能量场获取辐射号码
        """
        cores_set = set(cores)
        radials = []
        for s, n, yp, lq, w in scored:
            if yp in yao_positions and n not in cores_set:
                radials.append(n)
                if len(radials) >= 8: break
        
        result = []
        for n in radials:
            if n not in cores_set:
                result.append(n)
                if len(result) >= count: break
        return result

    def get_hot_radials(self, window, cores, count=2):
        """热号辐射"""
        cores_set = set(cores)
        hot = Counter()
        for _, _, f, _ in window[-15:]:
            for n in f:
                hot[n] += 1
        result = []
        for n, _ in hot.most_common(20):
            if n not in cores_set:
                result.append(n)
                if len(result) >= count: break
        return result

    def get_wx_radials(self, scored, cores, month, count=2):
        """五行旺相辐射"""
        cores_set = set(cores)
        month_wx = MONTH_WX_STATE.get(month, {})
        wang_wx = [wx for wx, st in month_wx.items() if st in ('旺', '相')]
        result = []
        for s, n, yp, lq, w in scored:
            if w in wang_wx and n not in cores_set:
                result.append(n)
                if len(result) >= count: break
        return result

    # ==================================================================
    # 后区
    # ==================================================================

    def predict_back(self, window, gua, month, gong_ke_pref=None):
        """
        五行后区评分，如果有gong_ke_pref则优先匹配该五行
        """
        n = len(window)
        month_wx = MONTH_WX_STATE.get(month, {})
        gong_wx = BAGUA_WX.get(gua['upper'], '')
        gong_ke = WX_KE.get(gong_wx, '')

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
            if gong_ke_pref:
                if w1 == gong_ke_pref: score += 8
                if w2 == gong_ke_pref: score += 8
            score += wx_power.get(w1, 0) * 5
            score += wx_power.get(w2, 0) * 5
            if month_wx.get(w1, '休') in ('旺', '相'): score += 3
            if month_wx.get(w2, '休') in ('旺', '相'): score += 3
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
    # 主预测
    # ==================================================================

    def predict(self, window, date, period, **kw):
        year, month, day = date
        hex_info = self.analyze_hexagram(date)
        
        scored, gua, liuqin_yao, shi, ying = self.score_all(window, date)
        
        # 2个绝对核心
        abs_cores = self.get_absolute_cores(scored, hex_info, 2)
        
        # 5组可变核心来源
        lq_to_yaos = hex_info['liuqin_to_yaos']
        var_core_sources = [
            ('妻财', lq_to_yaos.get('妻财', [3])),
            ('官鬼', lq_to_yaos.get('官鬼', [4])),
            ('父母', lq_to_yaos.get('父母', [5])),
            ('子孙', lq_to_yaos.get('子孙', [6])),
            ('世应', [shi, ying]),
        ]
        
        # 辐射源
        rad_sources = ['wx', 'ying', 'hot', 'wx', 'hot']
        
        # 后区池（5组不同偏好）
        back_pools = []
        # 每组有不同的五行偏好
        wx_prefs = [None, '金', '木', '水', '火']
        for pref in wx_prefs:
            bp = self.predict_back(window, gua, month, pref)
            back_pools.append(bp)
        
        tickets = []
        used_combos = set()
        
        for group_idx in range(5):
            source_name, var_yaos = var_core_sources[group_idx]
            rad_type = rad_sources[group_idx]
            
            for sub_idx in range(2):  # 每组2注
                # 第1注用可变核心，第2注跳过可变核心（用额外辐射）
                if sub_idx == 0:
                    var_core = self.get_variable_core(scored, hex_info, var_yaos, set(abs_cores))
                    cores = list(abs_cores)
                    if var_core is not None and var_core not in cores:
                        cores.append(var_core)
                    
                    # 辐射
                    if rad_type == 'wx':
                        rads = self.get_wx_radials(scored, cores, month, 2)
                    elif rad_type == 'ying':
                        rads = self.get_radial_numbers(window, date, scored, cores, [ying], 2)
                    else:  # hot
                        rads = self.get_hot_radials(window, cores, 2)
                else:
                    # 第2注：不用可变核心，用更多辐射
                    cores = list(abs_cores)
                    if rad_type == 'wx':
                        rads = self.get_wx_radials(scored, cores, month, 3)
                    elif rad_type == 'ying':
                        rads = self.get_radial_numbers(window, date, scored, cores, [ying], 3)
                    else:
                        rads = self.get_hot_radials(window, cores, 3)
                
                # 组合
                front = list(cores)
                for n in rads:
                    if n not in front:
                        front.append(n)
                        if len(front) >= 5: break
                
                # 补齐
                if len(front) < 5:
                    for s, n, yp, lq, w in scored:
                        if n not in front:
                            front.append(n)
                            if len(front) >= 5: break
                
                front = sorted(front[:5])
                back_pool = back_pools[group_idx]
                back = back_pool[(group_idx * 2 + sub_idx) % len(back_pool)]
                
                key = (tuple(front), tuple(back))
                if key not in used_combos:
                    used_combos.add(key)
                    tickets.append({
                        'front': front, 'back': back,
                        'strategy': f'V159-{source_name}{sub_idx+1}',
                        'hexagram': hex_info['hexagram'],
                        'cores': cores,
                    })
        
        return {
            'period': period, 'date': list(date), 'model': 'V159',
            'hexagram': hex_info['hexagram'], 'tickets': tickets[:10],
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
        front3plus_total = 0; front4plus_total = 0; back2_total = 0; front3plus_back2 = 0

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
                import traceback; traceback.print_exc()
                continue

            bf = bb = bpl = 0; bpr = '无奖'
            period_has_3plus = False; period_has_back2 = False
            tr = []

            for ticket in pred['tickets']:
                pf = ticket['front']; pb = ticket['back']
                fm = sorted(set(pf) & set(af)); bm = sorted(set(pb) & set(ab))
                nf = len(fm); nb = len(bm)
                tt += 1; tfh += nf; tbh += nb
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
                'front_hits': sum(t['front_hit_n'] for t in tr),
                'back_hits': sum(t['back_hit_n'] for t in tr),
                'tickets': tr,
                'hexagram': pred.get('hexagram', ''),
            })

        n_periods = len(all_r)
        avg_f = tfh / max(tt, 1); avg_b = tbh / max(tt, 1)
        prize_counts = {}
        for level in range(1, 10): prize_counts[str(level)] = pc.get(level, 0)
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

    p = DltV159()
    p.load(draws)

    print("\n" + "=" * 70)
    print("V159 回测开始")
    print("=" * 70)
    print("V159 = 六爻动态核心·前后联动·10注密集覆盖")
    print("2绝对核心(世爻+动爻) + 1可变核心(每2注轮换)")
    print("5组×2注: 妻财/官鬼/父母/子孙/世应")
    print("=" * 70)

    r = p.backtest()

    with open('/workspace/batch_v159_results.json', 'w', encoding='utf-8') as f:
        json.dump(r, f, ensure_ascii=False, indent=2)

    s = r['summary']
    print("\n" + "=" * 70)
    print("V159 关键指标")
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
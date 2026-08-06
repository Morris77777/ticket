#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V158 — 六爻全息·核心辐射·10注密集覆盖模型
====================================================

【核心变革 — 核心辐射】

前区4+需要高度集中的选号策略。

V158的核心辐射：
  所有10注共享3个核心号码（来自卦象最强信号）
  每注加2个辐射号码（来自不同能量场）
  10注合起来形成一个"星形"覆盖：
    核心号码（3个）→ 100%出现在每注中
    辐射号码（2个×10注=20个）→ 覆盖不同能量区域

【三核定位】

  核心1 — 世爻位：代表"我"，是卦象的中心
  核心2 — 动爻位：能量变化的枢纽
  核心3 — 妻财爻位：财富信号

  如果核心有重复（如世爻=动爻），补六爻评分最高的其他号码

【辐射策略（10注）】

  注1-2: 五行旺相辐射（当前月令旺相五行对应的号码）
  注3-4: 应爻辐射（应爻位号码）
  注5-6: 父母爻辐射（保护性号码）
  注7-8: 官鬼爻辐射（机遇性号码）
  注9-10: 热号辐射（最近高频号码）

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
# V158 主模型
# ============================

class DltV158:
    """V158 — 六爻全息·核心辐射·10注密集覆盖"""

    def __init__(self):
        self.draws = []

    def load(self, draws):
        self.draws = list(draws)

    def analyze_hexagram(self, date):
        """分析卦象"""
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
        
        cai_yaos = [i for i, lq in liuqin_yao.items() if lq == '妻财']
        guan_yaos = [i for i, lq in liuqin_yao.items() if lq == '官鬼']
        fu_yaos = [i for i, lq in liuqin_yao.items() if lq == '父母']
        zi_yaos = [i for i, lq in liuqin_yao.items() if lq == '子孙']
        
        return {
            'gua': gua, 'yao_wxs': yao_wxs, 'liuqin_yao': liuqin_yao,
            'shi': shi, 'ying': ying,
            'cai_yaos': cai_yaos, 'guan_yaos': guan_yaos,
            'fu_yaos': fu_yaos, 'zi_yaos': zi_yaos,
            'hexagram': gua['hexagram'],
        }

    # ==================================================================
    # 六爻评分（全35号码）
    # ==================================================================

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
            scored.append((score, n, yao_pos, lq))
        
        scored.sort(key=lambda x: -x[0])
        return scored, gua, liuqin_yao, shi, ying

    # ==================================================================
    # 三核定位
    # ==================================================================

    def get_core_numbers(self, window, date, hex_info):
        """
        确定3个核心号码
        
        核心1: 世爻位（六爻评分最高的号码）
        核心2: 动爻位（六爻评分最高的号码）
        核心3: 妻财爻位（六爻评分最高的号码）
        
        如果重复，用六爻评分最高的其他号码补位
        """
        scored, gua, liuqin_yao, shi, ying = self.score_all(window, date)
        
        yao_ranges = {
            1: range(1, 7), 2: range(7, 13), 3: range(13, 19),
            4: range(19, 25), 5: range(25, 30), 6: range(30, 36),
        }
        
        # 每个爻位找到评分最高的号码
        yao_best = {}
        for y in range(1, 7):
            best = None
            for score, n, yp, lq in scored:
                if yp == y:
                    best = n
                    break
            yao_best[y] = best
        
        cores = []
        
        # 核心1: 世爻位
        if yao_best[shi] is not None:
            cores.append(yao_best[shi])
        
        # 核心2: 动爻位
        dong = gua['dong_yao']
        if yao_best[dong] is not None and yao_best[dong] not in cores:
            cores.append(yao_best[dong])
        
        # 核心3: 妻财爻位
        cai_yaos = hex_info['cai_yaos']
        cai_found = False
        for cy in cai_yaos:
            if yao_best[cy] is not None and yao_best[cy] not in cores:
                cores.append(yao_best[cy])
                cai_found = True
                break
        
        # 补位：用六爻评分最高的号码
        for score, n, yp, lq in scored:
            if n not in cores:
                cores.append(n)
                if len(cores) >= 3:
                    break
        
        return cores[:3], scored, gua

    # ==================================================================
    # 辐射号码生成
    # ==================================================================

    def get_radial_numbers(self, window, date, hex_info, scored, cores, count=2):
        """
        从指定能量场获取辐射号码
        
        策略：
          1. 五行旺相辐射：当前月令旺相五行对应的号码
          2. 应爻辐射：应爻位的号码
          3. 父母爻辐射：父母爻位的号码
          4. 官鬼爻辐射：官鬼爻位的号码
          5. 热号辐射：最近高频号码
        """
        month = date[1]
        month_wx = MONTH_WX_STATE.get(month, {})
        cores_set = set(cores)

        yao_ranges = {
            1: list(range(1, 7)), 2: list(range(7, 13)), 3: list(range(13, 19)),
            4: list(range(19, 25)), 5: list(range(25, 30)), 6: list(range(30, 36)),
        }

        # 策略1: 五行旺相辐射
        wang_wx = [wx for wx, st in month_wx.items() if st in ('旺', '相')]
        wx_radial = []
        for s, n, yp, lq in scored:
            n_wx = WX_F_REV.get(n, '')
            if n_wx in wang_wx and n not in cores_set:
                wx_radial.append(n)
                if len(wx_radial) >= 8: break

        # 策略2: 应爻辐射
        ying = hex_info['ying']
        ying_radial = []
        for s, n, yp, lq in scored:
            if yp == ying and n not in cores_set:
                ying_radial.append(n)
                if len(ying_radial) >= 8: break

        # 策略3: 父母爻辐射
        fu_yaos = hex_info['fu_yaos']
        fu_radial = []
        for s, n, yp, lq in scored:
            if yp in fu_yaos and n not in cores_set:
                fu_radial.append(n)
                if len(fu_radial) >= 8: break

        # 策略4: 官鬼爻辐射
        guan_yaos = hex_info['guan_yaos']
        guan_radial = []
        for s, n, yp, lq in scored:
            if yp in guan_yaos and n not in cores_set:
                guan_radial.append(n)
                if len(guan_radial) >= 8: break

        # 策略5: 热号辐射
        hot = Counter()
        for _, _, f, _ in window[-15:]:
            for n in f:
                hot[n] += 1
        hot_radial = [n for n, _ in hot.most_common(20) if n not in cores_set]

        return {
            'wx': wx_radial,
            'ying': ying_radial,
            'fu': fu_radial,
            'guan': guan_radial,
            'hot': hot_radial,
        }

    # ==================================================================
    # 后区
    # ==================================================================

    def predict_back(self, window, gua, month):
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
        
        # 1. 三核定位
        cores, scored, gua = self.get_core_numbers(window, date, hex_info)
        
        # 2. 辐射号码
        radials = self.get_radial_numbers(window, date, hex_info, scored, cores)
        
        # 3. 后区
        back_pool = self.predict_back(window, gua, month)
        
        # 4. 10注生成
        tickets = []
        used_combos = set()
        
        # 辐射策略元组：(名称, 辐射池)
        rad_strategies = [
            ('五行旺相', radials['wx']),
            ('应爻辐射', radials['ying']),
            ('父母辐射', radials['fu']),
            ('官鬼辐射', radials['guan']),
            ('热号辐射', radials['hot']),
        ]
        
        for idx, (name, rad_pool) in enumerate(rad_strategies):
            for sub_idx in range(2):  # 每个策略2注
                ticket_n = idx * 2 + sub_idx
                
                # 从核心池取3个核心号码
                front = list(cores)
                
                # 从辐射池取2个号码
                if rad_pool:
                    start = sub_idx * 2
                    for i in range(2):
                        pos = (start + i) % len(rad_pool)
                        n = rad_pool[pos]
                        if n not in front:
                            front.append(n)
                
                # 补齐
                if len(front) < 5:
                    for s, n, yp, lq in scored:
                        if n not in front:
                            front.append(n)
                            if len(front) >= 5:
                                break
                
                front = sorted(front[:5])
                back = back_pool[ticket_n % len(back_pool)]
                
                key = (tuple(front), tuple(back))
                if key not in used_combos:
                    used_combos.add(key)
                    tickets.append({
                        'front': front, 'back': back,
                        'strategy': f'V158-{name}{sub_idx+1}',
                        'hexagram': hex_info['hexagram'],
                        'cores': cores,
                    })
        
        # 确保10注
        if len(tickets) < 10:
            for s, n, yp, lq in scored:
                if len(tickets) >= 10: break
                front = list(cores) + [n]
                if len(front) < 5:
                    for s2, n2, yp2, lq2 in scored:
                        if n2 not in front:
                            front.append(n2)
                            if len(front) >= 5: break
                back = back_pool[len(tickets) % len(back_pool)]
                front = sorted(front[:5])
                key = (tuple(front), tuple(back))
                if key not in used_combos:
                    used_combos.add(key)
                    tickets.append({
                        'front': front, 'back': back,
                        'strategy': f'V158-补充{len(tickets)+1}',
                        'hexagram': hex_info['hexagram'],
                        'cores': cores,
                    })
        
        return {
            'period': period, 'date': list(date), 'model': 'V158',
            'hexagram': hex_info['hexagram'], 'tickets': tickets[:10],
            'cores': cores,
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

    p = DltV158()
    p.load(draws)

    print("\n" + "=" * 70)
    print("V158 回测开始")
    print("=" * 70)
    print("V158 = 六爻全息·核心辐射·10注密集覆盖")
    print("3核心号码(世爻+动爻+妻财) × 10注共享")
    print("辐射池: 五行旺相/应爻/父母/官鬼/热号")
    print("=" * 70)

    r = p.backtest()

    with open('/workspace/batch_v158_results.json', 'w', encoding='utf-8') as f:
        json.dump(r, f, ensure_ascii=False, indent=2)

    s = r['summary']
    print("\n" + "=" * 70)
    print("V158 关键指标")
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
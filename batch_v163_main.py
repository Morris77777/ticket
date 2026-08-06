#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V163 — 三核聚气·冲奖模型
============================================

【国学第一性原理】

《滴天髓》云："旺者冲衰衰者拔，衰者冲旺旺者发。"

V162突破：前区4+=2, 前后联动=2, 七等奖1次
但距四等奖(前4+后2)和三等(前5+后0)仍差一步

【V163 三核聚气】

融合V158核心集中 + V161后区耦合 + V162五行聚气:
  1. 3核心共享(世爻+动爻+妻财) → V158最佳
  2. 五行聚气增强 → V162最佳
  3. 后区五行耦合 → V161最佳

【策略A(6注): 3核心 + 3辐射(五行聚气增强)】
  3核心共享(世爻+动爻+妻财)
  3辐射从旺/相五行中选（聚气）
  6注不同偏移

【策略B(6注): 2核心 + 4辐射(五行覆盖+遗漏辅助)】
  2核心共享(世爻+动爻)
  4辐射覆盖五行能量场
  6注不同策略

【12注/期 — 平衡精度与广度】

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
# V163 主模型
# ============================

class DltV163:
    """V163 — 三核聚气·冲奖模型"""

    def __init__(self):
        self.draws = []

    def load(self, draws):
        self.draws = list(draws)

    def analyze_hexagram(self, date):
        gua = qigua_spacetime(*date)
        u_wx = BAGUA_WX[gua['upper']]
        l_wx = BAGUA_WX[gua['lower']]
        gong_wx = BAGUA_WX[gua['upper']]
        yao_wxs = {1: l_wx, 2: l_wx, 3: u_wx, 4: u_wx, 5: u_wx, 6: u_wx}
        liuqin_yao = {}
        for i in range(1, 7):
            liuqin_yao[i] = get_liuqin(gong_wx, yao_wxs[i])
        shi, ying = get_shi_ying(gua['upper'], gua['lower'], gua['dong_yao'])
        cai_yaos = [i for i, lq in liuqin_yao.items() if lq == '妻财']
        gong_wx_val = gong_wx
        return {
            'gua': gua, 'yao_wxs': yao_wxs, 'liuqin_yao': liuqin_yao,
            'shi': shi, 'ying': ying, 'cai_yaos': cai_yaos,
            'hexagram': gua['hexagram'], 'gong_wx': gong_wx_val,
        }

    def score_all(self, window, date):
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
                if n in r: yao_pos = y; break
            if yao_pos is None: continue
            score = 0.0
            if n_wx == yao_wxs[yao_pos]: score += 3.0
            score += lq_weight.get(liuqin_yao[yao_pos], 0) * 2.0
            if yao_pos == gua['dong_yao']: score += 3.0
            if yao_pos == shi: score += 2.0
            elif yao_pos == ying: score += 1.5
            state = month_wx.get(n_wx, '休')
            score += WX_STATE_VAL.get(state, 0) * 5.0
            score += sum(1 for _, _, f, _ in window[-20:] if n in f) * 0.2
            scored.append((score, n, yao_pos, liuqin_yao[yao_pos], n_wx))
        scored.sort(key=lambda x: -x[0])
        return scored, gua, liuqin_yao, shi, ying

    # ==================================================================
    # 五行能量场分析
    # ==================================================================

    def analyze_wx_field(self, month, window):
        month_wx = MONTH_WX_STATE.get(month, {})
        wx_power = {}
        for wx in ALL_WX:
            state = month_wx.get(wx, '休')
            wx_power[wx] = WX_STATE_VAL.get(state, 0)
        wx_freq = Counter()
        for _, _, f, _ in window[-30:]:
            for n in f:
                w = WX_F_REV.get(n, '')
                if w: wx_freq[w] += 1
        total_freq = sum(wx_freq.values()) or 1
        for wx in ALL_WX:
            wx_power[wx] += wx_freq.get(wx, 0) / total_freq * 0.3
        sorted_wx = sorted(ALL_WX, key=lambda w: -wx_power[w])
        strongest_wx = sorted_wx[0]
        back_wx_candidates = [wx for wx in ALL_WX if WX_SHENG.get(wx) == strongest_wx]
        if not back_wx_candidates:
            back_wx_candidates = [strongest_wx]
        back_wx1 = back_wx_candidates[0]
        back_wx2 = sorted_wx[1] if len(sorted_wx) > 1 else back_wx1
        return {
            'wx_power': wx_power, 'sorted_wx': sorted_wx,
            'strongest_wx': strongest_wx,
            'back_wx1': back_wx1, 'back_wx2': back_wx2,
        }

    def pick_from_wx(self, wx, scored, exclude=set(), n_pick=1):
        candidates = [n for s, n, yp, lq, w in scored if w == wx and n not in exclude]
        cand_scores = {}
        for s, n, yp, lq, w in scored:
            if n in candidates: cand_scores[n] = s
        candidates.sort(key=lambda x: -cand_scores.get(x, 0))
        result = []
        for n in candidates:
            if n not in exclude:
                result.append(n)
                exclude.add(n)
                if len(result) >= n_pick: break
        return result

    # ==================================================================
    # 后区预测
    # ==================================================================

    def predict_back_163(self, window, date, wx_field):
        month = date[1]
        month_wx = MONTH_WX_STATE.get(month, {})
        bw1, bw2 = wx_field['back_wx1'], wx_field['back_wx2']
        scored = []
        for bp in ALL_BACK_PAIRS:
            b1, b2 = bp
            w1, w2 = WX_B_REV.get(b1, ''), WX_B_REV.get(b2, '')
            score = 0
            if w1 == bw1: score += 15
            if w2 == bw2: score += 15
            if w1 == bw2: score += 8
            if w2 == bw1: score += 8
            score += WX_STATE_VAL.get(month_wx.get(w1, '休'), 0) * 10
            score += WX_STATE_VAL.get(month_wx.get(w2, '休'), 0) * 10
            freq = sum(1 for _, _, _, back in window[-30:] if b1 in back or b2 in back)
            score += freq * 0.5
            scored.append((score, list(bp)))
        scored.sort(key=lambda x: -x[0])
        back_pool = []
        used = set()
        for score, bp in scored:
            key = tuple(bp)
            if key not in used:
                used.add(key)
                back_pool.append(bp)
                if len(back_pool) >= 12: break
        return back_pool

    # ==================================================================
    # 策略A: 3核心 + 3辐射(6注)
    # ==================================================================

    def strategy_a(self, window, date, hex_info, scored, wx_field, back_pool):
        """3核心(世爻+动爻+妻财) + 3辐射(五行聚气增强) → 6注"""
        shi = hex_info['shi']
        dong = hex_info['gua']['dong_yao']
        cai_yaos = hex_info['cai_yaos']
        
        yao_best = {}
        for y in range(1, 7):
            for s, n, yp, lq, w in scored:
                if yp == y: yao_best[y] = n; break
        
        # 3核心(世爻+动爻+妻财)
        cores = []; exclude = set()
        if yao_best.get(shi) is not None:
            cores.append(yao_best[shi]); exclude.add(yao_best[shi])
        if yao_best.get(dong) is not None and yao_best[dong] not in exclude:
            cores.append(yao_best[dong]); exclude.add(yao_best[dong])
        found_cai = False
        for cy in cai_yaos:
            if yao_best.get(cy) is not None and yao_best[cy] not in exclude:
                cores.append(yao_best[cy]); exclude.add(yao_best[cy])
                found_cai = True; break
        if not found_cai:
            for s, n, yp, lq, w in scored:
                if n not in exclude:
                    cores.append(n); exclude.add(n)
                    if len(cores) >= 3: break
        # 确保3核心
        while len(cores) < 3:
            for s, n, yp, lq, w in scored:
                if n not in exclude:
                    cores.append(n); exclude.add(n)
                    break
        
        sorted_wx = wx_field['sorted_wx']
        focus_wxs = sorted_wx[:3]
        
        # 6注: 3辐射从聚焦五行中选
        rad_offsets = [
            [focus_wxs[0], focus_wxs[1], focus_wxs[2]],
            [focus_wxs[0], focus_wxs[2], focus_wxs[1]],
            [focus_wxs[1], focus_wxs[0], focus_wxs[2]],
            [focus_wxs[0], focus_wxs[0], focus_wxs[1]],
            [focus_wxs[1], focus_wxs[1], focus_wxs[0]],
            [focus_wxs[0], focus_wxs[1], focus_wxs[0]],
        ]
        
        tickets = []; used = set()
        for idx in range(6):
            front = list(cores)
            rad_wxs = rad_offsets[idx]
            rads = []
            for rwx in rad_wxs:
                picked = self.pick_from_wx(rwx, scored, exclude, 1)
                if picked: rads.extend(picked)
            
            temp_front = list(front) + list(rads)
            if len(temp_front) < 5:
                for s, n, yp, lq, w in scored:
                    if n not in temp_front:
                        temp_front.append(n)
                        if len(temp_front) >= 5: break
            
            front = sorted(temp_front[:5])
            back = back_pool[idx % len(back_pool)]
            key = (tuple(front), tuple(back))
            if key not in used:
                used.add(key)
                tickets.append({'front': front, 'back': back, 'strategy': f'V163-A{idx+1}'})
        
        return tickets

    # ==================================================================
    # 策略B: 2核心 + 4辐射(6注)
    # ==================================================================

    def strategy_b(self, window, date, hex_info, scored, wx_field, back_pool):
        """2核心(世爻+动爻) + 4辐射(五行覆盖+遗漏辅助) → 6注"""
        shi = hex_info['shi']
        dong = hex_info['gua']['dong_yao']
        month = date[1]
        
        # 遗漏值
        n = len(window)
        miss = [n] * 35
        for i, (_, _, f, _) in enumerate(reversed(window)):
            for x in f: miss[x-1] = min(miss[x-1], i)
        miss_scored = []
        for i in range(35):
            mv = miss[i]
            ms = 0.5 if mv <= 3 else 1.5 if mv <= 8 else 3.0 if mv <= 15 else 5.0 if mv <= 25 else 7.0
            miss_scored.append((ms, i+1))
        miss_scored.sort(key=lambda x: -x[0])
        
        yao_best = {}
        for y in range(1, 7):
            for s, n, yp, lq, w in scored:
                if yp == y: yao_best[y] = n; break
        
        sorted_wx = wx_field['sorted_wx']
        
        tickets = []; used = set()
        
        for idx in range(6):
            exclude = set()
            
            # 2核心
            cores = []
            if yao_best.get(shi) is not None:
                cores.append(yao_best[shi]); exclude.add(yao_best[shi])
            if yao_best.get(dong) is not None and yao_best[dong] not in exclude:
                cores.append(yao_best[dong]); exclude.add(yao_best[dong])
            if len(cores) < 2:
                for s, n, yp, lq, w in scored:
                    if n not in exclude:
                        cores.append(n); exclude.add(n)
                        if len(cores) >= 2: break
            
            # 4辐射: 五行覆盖 + 遗漏辅助
            if idx == 0:
                rad_wxs = sorted_wx[:4]
            elif idx == 1:
                rad_wxs = [sorted_wx[0], sorted_wx[1], sorted_wx[2], sorted_wx[3]]
            elif idx == 2:
                rad_wxs = [sorted_wx[0], sorted_wx[0], sorted_wx[1], sorted_wx[2]]
            elif idx == 3:
                rad_wxs = [sorted_wx[0], sorted_wx[1], sorted_wx[1], sorted_wx[2]]
            elif idx == 4:
                # 遗漏辅助: 从遗漏大的号码中选，但照顾五行覆盖
                miss_top = [n for _, n in miss_scored[:15]]
                miss_wxs = set()
                for mn in miss_top:
                    w = WX_F_REV.get(mn, '')
                    if w: miss_wxs.add(w)
                rad_wxs = list(miss_wxs)[:4]
                if len(rad_wxs) < 4:
                    rad_wxs = sorted_wx[:4]
            else:
                rad_wxs = [sorted_wx[0], sorted_wx[2], sorted_wx[3], sorted_wx[4] if len(sorted_wx) > 4 else sorted_wx[2]]
            
            rads = []
            for rwx in rad_wxs[:4]:
                picked = self.pick_from_wx(rwx, scored, exclude, 1)
                if picked: rads.extend(picked)
            
            front = list(cores) + list(rads)
            if len(front) < 5:
                for s, n, yp, lq, w in scored:
                    if n not in front:
                        front.append(n)
                        if len(front) >= 5: break
            
            front = sorted(front[:5])
            back = back_pool[(6 + idx) % len(back_pool)]
            key = (tuple(front), tuple(back))
            if key not in used:
                used.add(key)
                tickets.append({'front': front, 'back': back, 'strategy': f'V163-B{idx+1}'})
        
        return tickets

    # ==================================================================
    # 主预测
    # ==================================================================

    def predict(self, window, date, period, **kw):
        hex_info = self.analyze_hexagram(date)
        scored, gua, liuqin_yao, shi, ying = self.score_all(window, date)
        wx_field = self.analyze_wx_field(date[1], window)
        back_pool = self.predict_back_163(window, date, wx_field)
        
        tickets_a = self.strategy_a(window, date, hex_info, scored, wx_field, back_pool)
        tickets_b = self.strategy_b(window, date, hex_info, scored, wx_field, back_pool)
        
        tickets = tickets_a + tickets_b
        
        return {
            'period': period, 'date': list(date), 'model': 'V163',
            'hexagram': hex_info['hexagram'], 'tickets': tickets[:12],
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

    p = DltV163()
    p.load(draws)

    print("\n" + "=" * 70)
    print("V163 回测开始")
    print("=" * 70)
    print("V163 = 三核聚气·冲奖模型")
    print("策略A(6注): 3核心共享 + 3辐射(五行聚气)")
    print("策略B(6注): 2核心共享 + 4辐射(五行覆盖+遗漏)")
    print("=" * 70)

    r = p.backtest()

    with open('/workspace/batch_v163_results.json', 'w', encoding='utf-8') as f:
        json.dump(r, f, ensure_ascii=False, indent=2)

    s = r['summary']
    print("\n" + "=" * 70)
    print("V163 关键指标")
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
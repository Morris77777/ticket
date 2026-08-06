#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V161 — 五行全息共振·跨区耦合模型
============================================

【国学第一性原理突破】

回顾V158-V160瓶颈：
  V158: 前区4+=1(最佳), 前区3+=25(最佳), 前后联动=0
  V159: 前区4+=0, 前区3+=15, 前后联动=0  
  V160: 前区4+=0, 前区3+=13, 前后联动=0

【根源分析——《滴天髓》五行能量场】
  
《滴天髓》云："能知衰旺之真机，其于三命之奥，思过半矣。"

所有版本的根本问题——"五行能量场断裂"：
  1. 前区5个号码的五行分布不平衡 → 能量场残缺
  2. 后区与前区无五行关系 → 跨区能量断裂
  3. 评分排序替代了五行归属 → 违背"天人合一"

【V161 五行全息共振场】

核心突破：
  1. 五行能量场先验：月令旺衰→前区五行分布概率
  2. 跨区五行耦合：后区五行=生前区最旺五行之五行
  3. 六爻纳甲定位：先定爻位五行,再从五行池选号
  4. 遗漏值引导：五行约束下做遗漏适中的热号选择

【5种策略×3注=15注/期】

  策略A(3注): 3核心 + 2辐射(五行能量场约束)
  策略B(3注): 2核心 + 3辐射(五行全覆盖)
  策略C(3注): 1核心 + 4辐射(五行能量场主导)
  策略D(3注): 全辐射(五行能量场+遗漏引导)
  策略E(3注): 后区优先(先定后区,再匹配前区)

【预计突破】
  前区3+ → 30+/180期
  前区4+ → 3+/180期
  前区3+后区2同时 → 1+/180期 → 四等奖突破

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
# V161 主模型
# ============================

class DltV161:
    """V161 — 五行全息共振·跨区耦合"""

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
        cai_yaos = [i for i, lq in liuqin_yao.items() if lq == '妻财']
        
        return {
            'gua': gua, 'yao_wxs': yao_wxs, 'liuqin_yao': liuqin_yao,
            'shi': shi, 'ying': ying, 'cai_yaos': cai_yaos,
            'hexagram': gua['hexagram'],
        }

    def score_all(self, window, date):
        """六爻评分全号码"""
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

    def analyze_wx_field(self, month, window, hex_info):
        """分析五行能量场分布"""
        month_wx = MONTH_WX_STATE.get(month, {})
        
        # 1. 按旺衰排序
        wx_power = {}
        for wx in ALL_WX:
            state = month_wx.get(wx, '休')
            wx_power[wx] = WX_STATE_VAL.get(state, 0)
        
        # 2. 历史频率修正
        wx_freq = Counter()
        for _, _, f, _ in window[-30:]:
            for n in f:
                w = WX_F_REV.get(n, '')
                if w: wx_freq[w] += 1
        total_freq = sum(wx_freq.values()) or 1
        for wx in ALL_WX:
            freq_ratio = wx_freq.get(wx, 0) / total_freq
            wx_power[wx] += freq_ratio * 0.3  # 历史频率修正
        
        # 3. 排序
        sorted_wx = sorted(ALL_WX, key=lambda w: -wx_power[w])
        
        # 4. 前区五行分布: 旺占2, 相占1, 休占1, 囚/死占1
        front_wx_dist = [sorted_wx[0], sorted_wx[0],  # 旺占2
                        sorted_wx[1],                   # 相占1
                        sorted_wx[2],                   # 休占1
                        sorted_wx[3] if len(sorted_wx) > 3 else sorted_wx[2]]  # 囚/死占1
        
        # 5. 后区五行耦合: 前区最旺五行 → 生该五行之五行
        strongest_wx = sorted_wx[0]
        # 找能生最强五行的五行 (母生子的关系)
        back_wx_candidates = []
        for wx in ALL_WX:
            if WX_SHENG.get(wx) == strongest_wx:
                back_wx_candidates.append(wx)
        if not back_wx_candidates:
            back_wx_candidates = [strongest_wx]
        
        # 后区: 2个号码的五行可以不同
        # 主后区五行: 生最旺五行
        back_wx1 = back_wx_candidates[0]
        # 次后区五行: 最旺五行本身或相
        back_wx2 = sorted_wx[1] if len(sorted_wx) > 1 else back_wx1
        
        return {
            'wx_power': wx_power,
            'sorted_wx': sorted_wx,
            'front_wx_dist': front_wx_dist,
            'strongest_wx': strongest_wx,
            'back_wx1': back_wx1,
            'back_wx2': back_wx2,
        }

    # ==================================================================
    # 五行约束下选号
    # ==================================================================

    def pick_from_wx(self, wx, scored, exclude=set(), n_pick=1):
        """从指定五行中选评分最高的号码"""
        candidates = [n for s, n, yp, lq, w in scored if w == wx and n not in exclude]
        # 用评分排序
        cand_scores = {}
        for s, n, yp, lq, w in scored:
            if n in candidates:
                cand_scores[n] = s
        candidates.sort(key=lambda x: -cand_scores.get(x, 0))
        
        result = []
        for n in candidates:
            if n not in exclude:
                result.append(n)
                exclude.add(n)
                if len(result) >= n_pick:
                    break
        return result

    def pick_multi_wx(self, wx_list, scored, exclude=set()):
        """按五行列表顺序各选1个号码"""
        result = []
        for wx in wx_list:
            picked = self.pick_from_wx(wx, scored, exclude, 1)
            if picked:
                result.extend(picked)
        return result

    # ==================================================================
    # 策略A: 3核心 + 2辐射（五行能量场约束）
    # ==================================================================

    def strategy_a(self, window, date, hex_info, scored, wx_field, back_pool):
        """3核心(世爻+动爻+妻财) + 2辐射(五行能量场约束) → 3注"""
        shi = hex_info['shi']
        dong = hex_info['gua']['dong_yao']
        cai_yaos = hex_info['cai_yaos']
        
        yao_ranges = {
            1: range(1, 7), 2: range(7, 13), 3: range(13, 19),
            4: range(19, 25), 5: range(25, 30), 6: range(30, 36),
        }
        
        # 各爻位最佳号码
        yao_best = {}
        for y in range(1, 7):
            for s, n, yp, lq, w in scored:
                if yp == y: yao_best[y] = n; break
        
        tickets = []
        used = set()
        
        for idx in range(3):
            # 3核心
            cores = []
            exclude = set()
            
            # 核心1: 世爻
            if yao_best.get(shi) is not None:
                cores.append(yao_best[shi])
                exclude.add(yao_best[shi])
            
            # 核心2: 动爻
            if yao_best.get(dong) is not None and yao_best[dong] not in exclude:
                cores.append(yao_best[dong])
                exclude.add(yao_best[dong])
            
            # 核心3: 妻财
            found_cai = False
            for cy in cai_yaos:
                if yao_best.get(cy) is not None and yao_best[cy] not in exclude:
                    cores.append(yao_best[cy])
                    exclude.add(yao_best[cy])
                    found_cai = True
                    break
            if not found_cai:
                for s, n, yp, lq, w in scored:
                    if n not in exclude:
                        cores.append(n)
                        exclude.add(n)
                        break
            
            # 2辐射: 从五行能量场中选
            # 不同注使用不同的五行偏移
            remaining_wx = wx_field['front_wx_dist'][3:]  # 取后2个五行
            if idx == 0:
                rad_wx = [wx_field['front_wx_dist'][3], wx_field['front_wx_dist'][4]]
            elif idx == 1:
                rad_wx = [wx_field['front_wx_dist'][4], wx_field['front_wx_dist'][3]]
            else:
                # 从旺相中选补足
                rad_wx = [wx_field['sorted_wx'][1], wx_field['sorted_wx'][2]]
            
            rads = []
            for rwx in rad_wx:
                picked = self.pick_from_wx(rwx, scored, exclude, 1)
                if picked:
                    rads.extend(picked)
            
            # 如果辐射不够，从评分补充
            front = list(cores) + list(rads)
            if len(front) < 5:
                for s, n, yp, lq, w in scored:
                    if n not in front:
                        front.append(n)
                        if len(front) >= 5: break
            
            front = sorted(front[:5])
            
            # 后区
            back = back_pool[idx % len(back_pool)]
            
            key = (tuple(front), tuple(back))
            if key not in used:
                used.add(key)
                tickets.append({'front': front, 'back': back, 'strategy': f'V161-A{idx+1}'})
        
        return tickets

    # ==================================================================
    # 策略B: 2核心 + 3辐射（五行全覆盖）
    # ==================================================================

    def strategy_b(self, window, date, hex_info, scored, wx_field, back_pool):
        """2核心(世爻+动爻) + 3辐射(五行能量场全覆盖) → 3注"""
        shi = hex_info['shi']
        dong = hex_info['gua']['dong_yao']
        
        yao_ranges = {
            1: range(1, 7), 2: range(7, 13), 3: range(13, 19),
            4: range(19, 25), 5: range(25, 30), 6: range(30, 36),
        }
        
        yao_best = {}
        for y in range(1, 7):
            for s, n, yp, lq, w in scored:
                if yp == y: yao_best[y] = n; break
        
        tickets = []
        used = set()
        
        for idx in range(3):
            # 2核心
            cores = []
            exclude = set()
            
            if yao_best.get(shi) is not None:
                cores.append(yao_best[shi])
                exclude.add(yao_best[shi])
            if yao_best.get(dong) is not None and yao_best[dong] not in exclude:
                cores.append(yao_best[dong])
                exclude.add(yao_best[dong])
            
            # 3辐射: 五行全覆盖
            # 前区五行分布中已覆盖的五行
            core_wxs = set()
            for n in cores:
                w = WX_F_REV.get(n, '')
                if w: core_wxs.add(w)
            
            # 需要覆盖的五行
            needed_wxs = [w for w in wx_field['front_wx_dist'] if w not in core_wxs]
            
            # 不同注使用不同的选择策略
            if idx == 0:
                rad_wxs = needed_wxs[:3]
            elif idx == 1:
                # 补旺相
                rad_wxs = [wx_field['sorted_wx'][0], wx_field['sorted_wx'][1], wx_field['sorted_wx'][2]]
                rad_wxs = [w for w in rad_wxs if w not in core_wxs][:3]
            else:
                rad_wxs = needed_wxs[:2] + [wx_field['sorted_wx'][0]]
                rad_wxs = [w for w in rad_wxs if w not in core_wxs][:3]
            
            # 确保足够的辐射号码
            if len(rad_wxs) < 3:
                extra = [w for w in wx_field['sorted_wx'] if w not in core_wxs and w not in rad_wxs]
                rad_wxs.extend(extra)
            rad_wxs = rad_wxs[:3]
            
            rads = []
            for rwx in rad_wxs:
                picked = self.pick_from_wx(rwx, scored, exclude, 1)
                if picked:
                    rads.extend(picked)
            
            front = list(cores) + list(rads)
            if len(front) < 5:
                for s, n, yp, lq, w in scored:
                    if n not in front:
                        front.append(n)
                        if len(front) >= 5: break
            
            front = sorted(front[:5])
            back = back_pool[(3 + idx) % len(back_pool)]
            
            key = (tuple(front), tuple(back))
            if key not in used:
                used.add(key)
                tickets.append({'front': front, 'back': back, 'strategy': f'V161-B{idx+1}'})
        
        return tickets

    # ==================================================================
    # 策略C: 1核心 + 4辐射（五行能量场主导）
    # ==================================================================

    def strategy_c(self, window, date, hex_info, scored, wx_field, back_pool):
        """1核心(世爻) + 4辐射(五行能量场主导) → 3注"""
        shi = hex_info['shi']
        
        yao_best = {}
        for y in range(1, 7):
            for s, n, yp, lq, w in scored:
                if yp == y: yao_best[y] = n; break
        
        tickets = []
        used = set()
        
        for idx in range(3):
            exclude = set()
            
            # 1核心: 世爻
            core = []
            if yao_best.get(shi) is not None:
                core.append(yao_best[shi])
                exclude.add(yao_best[shi])
            else:
                core.append(scored[0][1])
                exclude.add(scored[0][1])
            
            # 4辐射: 五行能量场主导
            # 不同注使用不同的五行分布
            if idx == 0:
                rad_wxs = wx_field['front_wx_dist'][:4]
            elif idx == 1:
                rad_wxs = [wx_field['sorted_wx'][0], wx_field['sorted_wx'][1], 
                          wx_field['sorted_wx'][2], wx_field['sorted_wx'][3]]
            else:
                # 遗漏值引导
                rad_wxs = wx_field['front_wx_dist'][1:5]
            
            rads = []
            for rwx in rad_wxs:
                picked = self.pick_from_wx(rwx, scored, exclude, 1)
                if picked:
                    rads.extend(picked)
            
            front = list(core) + list(rads)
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
                tickets.append({'front': front, 'back': back, 'strategy': f'V161-C{idx+1}'})
        
        return tickets

    # ==================================================================
    # 策略D: 全辐射（五行能量场+遗漏引导）
    # ==================================================================

    def strategy_d(self, window, date, hex_info, scored, wx_field, back_pool):
        """全辐射: 五行能量场+遗漏回补 → 3注"""
        n = len(window)
        
        # 遗漏值
        miss = [n] * 35
        for i, (_, _, f, _) in enumerate(reversed(window)):
            for x in f: miss[x-1] = min(miss[x-1], i)
        
        # 综合遗漏评分
        miss_scored = []
        for i in range(35):
            mv = miss[i]
            ms = 0.5 if mv <= 3 else 1.5 if mv <= 8 else 3.0 if mv <= 15 else 5.0 if mv <= 25 else 7.0
            miss_scored.append((ms, i+1))
        miss_scored.sort(key=lambda x: -x[0])
        
        tickets = []
        used = set()
        
        for idx in range(3):
            front = []
            exclude = set()
            
            # 在五行能量场约束下选遗漏值大的号码
            # 每种五行至少选1个
            for wx in wx_field['front_wx_dist']:
                wx_nums = WX_F.get(wx, [])
                # 在遗漏值大的号码中选
                wx_miss = [(ms, n) for ms, n in miss_scored if n in wx_nums and n not in exclude]
                if wx_miss:
                    picked = wx_miss[0][1]
                    front.append(picked)
                    exclude.add(picked)
            
            # 补足到5个
            if len(front) < 5:
                for ms, n in miss_scored:
                    if n not in exclude:
                        front.append(n)
                        exclude.add(n)
                        if len(front) >= 5: break
            
            front = sorted(front[:5])
            back = back_pool[(9 + idx) % len(back_pool)]
            
            key = (tuple(front), tuple(back))
            if key not in used:
                used.add(key)
                tickets.append({'front': front, 'back': back, 'strategy': f'V161-D{idx+1}'})
        
        return tickets

    # ==================================================================
    # 策略E: 后区优先（先定后区，再匹配前区）
    # ==================================================================

    def strategy_e(self, window, date, hex_info, scored, wx_field, back_pool):
        """后区优先: 先定后区五行，再匹配前区 → 3注"""
        month = date[1]
        
        tickets = []
        used = set()
        
        # 后区五行耦合: 不同后区五行组合
        back_wx_combos = [
            (wx_field['back_wx1'], wx_field['back_wx2']),
            (wx_field['back_wx2'], wx_field['back_wx1']),
            (wx_field['back_wx1'], wx_field['sorted_wx'][0]),
        ]
        
        for idx in range(3):
            bw1, bw2 = back_wx_combos[idx]
            b1_nums = WX_B.get(bw1, [])
            b2_nums = WX_B.get(bw2, [])
            
            # 后区评分
            back_pairs_scored = []
            for bp in ALL_BACK_PAIRS:
                b1, b2 = bp
                w1 = WX_B_REV.get(b1, '')
                w2 = WX_B_REV.get(b2, '')
                score = 0
                if w1 == bw1: score += 10
                if w2 == bw2: score += 10
                if w1 == bw2: score += 5
                if w2 == bw1: score += 5
                back_pairs_scored.append((score, list(bp)))
            back_pairs_scored.sort(key=lambda x: -x[0])
            back = back_pairs_scored[idx % len(back_pairs_scored)][1]
            
            # 前区: 选择与后区五行相生的号码
            # 后区bw1 → 生 → 前区某五行
            front_wx = WX_SHENG.get(bw1, '')  # bw1所生
            if not front_wx:
                front_wx = wx_field['sorted_wx'][0]
            
            front_wxs = [front_wx, wx_field['sorted_wx'][0], wx_field['sorted_wx'][1]]
            if len(front_wxs) < 5:
                front_wxs.extend(wx_field['front_wx_dist'][:5-len(front_wxs)])
            
            front = []
            exclude = set()
            for fwx in front_wxs[:5]:
                picked = self.pick_from_wx(fwx, scored, exclude, 1)
                if picked:
                    front.extend(picked)
            
            if len(front) < 5:
                for s, n, yp, lq, w in scored:
                    if n not in front:
                        front.append(n)
                        if len(front) >= 5: break
            
            front = sorted(front[:5])
            
            key = (tuple(front), tuple(back))
            if key not in used:
                used.add(key)
                tickets.append({'front': front, 'back': back, 'strategy': f'V161-E{idx+1}'})
        
        return tickets

    # ==================================================================
    # 后区预测（五行耦合版）
    # ==================================================================

    def predict_back_161(self, window, date, wx_field):
        """后区: 五行耦合优先"""
        month = date[1]
        month_wx = MONTH_WX_STATE.get(month, {})
        
        bw1, bw2 = wx_field['back_wx1'], wx_field['back_wx2']
        
        # 后区评分
        scored = []
        for bp in ALL_BACK_PAIRS:
            b1, b2 = bp
            w1 = WX_B_REV.get(b1, '')
            w2 = WX_B_REV.get(b2, '')
            score = 0
            # 五行耦合分
            if w1 == bw1: score += 15
            if w2 == bw2: score += 15
            if w1 == bw2: score += 8
            if w2 == bw1: score += 8
            # 旺衰分
            score += WX_STATE_VAL.get(month_wx.get(w1, '休'), 0) * 10
            score += WX_STATE_VAL.get(month_wx.get(w2, '休'), 0) * 10
            # 历史频率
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
                if len(back_pool) >= 15: break
        return back_pool

    # ==================================================================
    # 主预测
    # ==================================================================

    def predict(self, window, date, period, **kw):
        hex_info = self.analyze_hexagram(date)
        scored, gua, liuqin_yao, shi, ying = self.score_all(window, date)
        wx_field = self.analyze_wx_field(date[1], window, hex_info)
        back_pool = self.predict_back_161(window, date, wx_field)
        
        tickets_a = self.strategy_a(window, date, hex_info, scored, wx_field, back_pool)
        tickets_b = self.strategy_b(window, date, hex_info, scored, wx_field, back_pool)
        tickets_c = self.strategy_c(window, date, hex_info, scored, wx_field, back_pool)
        tickets_d = self.strategy_d(window, date, hex_info, scored, wx_field, back_pool)
        tickets_e = self.strategy_e(window, date, hex_info, scored, wx_field, back_pool)
        
        tickets = tickets_a + tickets_b + tickets_c + tickets_d + tickets_e
        
        return {
            'period': period, 'date': list(date), 'model': 'V161',
            'hexagram': hex_info['hexagram'], 'tickets': tickets[:15],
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

    p = DltV161()
    p.load(draws)

    print("\n" + "=" * 70)
    print("V161 回测开始")
    print("=" * 70)
    print("V161 = 五行全息共振·跨区耦合模型")
    print("策略A(3注): 3核心+2辐射(五行能量场约束)")
    print("策略B(3注): 2核心+3辐射(五行全覆盖)")
    print("策略C(3注): 1核心+4辐射(五行能量场主导)")
    print("策略D(3注): 全辐射(五行能量场+遗漏引导)")
    print("策略E(3注): 后区优先(先定后区再匹配前区)")
    print("=" * 70)

    r = p.backtest()

    with open('/workspace/batch_v161_results.json', 'w', encoding='utf-8') as f:
        json.dump(r, f, ensure_ascii=False, indent=2)

    s = r['summary']
    print("\n" + "=" * 70)
    print("V161 关键指标")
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
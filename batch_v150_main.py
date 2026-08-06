#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V150 — 国学六爻·核心聚焦模型
==========================================

【核心变革 — 从"分散"到"聚焦"】

V149问题：5个爻位各出1个号码 → 号码分散1-35，与开奖实际不符
真实开奖分析：前区5个号码往往集中在2-3个区域

V150核心变革：2-3个核心爻位贡献5个号码
  妻财爻+世爻 → 核心池（3个号码，5注共享）
  应爻/动爻/官鬼 → 特征池（2个号码，每注轮换）
  后区 → V133五行评分（已验证最佳方案）

================================================================================
【五注共享核心 + 特征轮换】
================================================================================

注1: 核心3 + 特征1 + 特征2
注2: 核心3 + 特征1' + 特征2'
注3: 核心3 + 特征1'' + 特征2''
注4: 核心3 + 特征1''' + 特征2'''
注5: 核心3 + 特征1'''' + 特征2''''

核心3个来自妻财爻+世爻（五行能量最强的号码）
特征2个来自应爻/动爻/官鬼爻范围内轮换
后区5注使用V133五行评分（5个不同组合）

================================================================================
"""
import json, math, sys, random
from collections import Counter

# ============================
# 常量定义
# ============================

WX_SHENG = {'金':'水','水':'木','木':'火','火':'土','土':'金'}
WX_KE    = {'金':'木','木':'土','土':'水','水':'火','火':'金'}
ALL_WX   = ['金','木','水','火','土']

BAGUA = {1:'乾',2:'兑',3:'离',4:'震',5:'巽',6:'坎',7:'艮',8:'坤'}
BAGUA_WX = {'乾':'金','兑':'金','离':'火','震':'木','巽':'木','坎':'水','艮':'土','坤':'土'}

# 前区五行分组
WX_F = {
    '金':[7,8,17,18,27,28],'木':[1,2,11,12,21,22,31,32],
    '水':[9,10,19,20,29,30],'火':[3,4,13,14,23,24,33,34],'土':[5,6,15,16,25,26,35]
}
WX_F_REV = {}
for w, nums in WX_F.items():
    for n in nums: WX_F_REV[n] = w

# 后区五行分组
WX_B = {'金':[7,8],'木':[1,2,11,12],'水':[9,10],'火':[3,4],'土':[5,6]}
WX_B_REV = {}
for w, nums in WX_B.items():
    for n in nums: WX_B_REV[n] = w

# 月令旺衰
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

# 六爻直接映射
YAO_RANGES = {
    1: range(1, 7),    # 初爻: 1-6
    2: range(7, 13),   # 二爻: 7-12
    3: range(13, 19),  # 三爻: 13-18
    4: range(19, 25),  # 四爻: 19-24
    5: range(25, 30),  # 五爻: 25-30
    6: range(30, 36),  # 上爻: 31-35
}

SHI_YING_MAP = {1: 4, 2: 5, 3: 6, 4: 1, 5: 2, 6: 3}

# 六亲权重 (用于后区评分)
LIUQIN_WEIGHT = {
    '妻财': 1.0, '官鬼': 0.8, '父母': 0.6, '子孙': 0.5, '兄弟': 0.3, '无关': 0.0,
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


# ============================
# 工具函数
# ============================

def wx_of(n, back=False):
    return WX_B_REV.get(n) if back else WX_F_REV.get(n)


def get_liuqin(gong_wx, yao_wx):
    if not gong_wx or not yao_wx: return '无关'
    if gong_wx == yao_wx: return '兄弟'
    if WX_SHENG.get(yao_wx) == gong_wx: return '父母'
    if WX_SHENG.get(gong_wx) == yao_wx: return '子孙'
    if WX_KE.get(yao_wx) == gong_wx: return '官鬼'
    if WX_KE.get(gong_wx) == yao_wx: return '妻财'
    return '无关'


def get_hour_zhi(hour):
    hour_map = {
        23:1, 0:1, 1:2, 2:2, 3:3, 4:3, 5:4, 6:4,
        7:5, 8:5, 9:6, 10:6, 11:7, 12:7, 13:8, 14:8,
        15:9, 16:9, 17:10, 18:10, 19:11, 20:11, 21:12, 22:12,
    }
    return hour_map.get(hour, 12)


# ============================
# V150 主模型
# ============================

class DltV150:
    """V150 — 国学六爻·核心聚焦模型"""

    def __init__(self):
        self.draws = []

    def load(self, draws):
        self.draws = list(draws)

    # ==================================================================
    # 模块一：时空起卦
    # ==================================================================

    def qigua_spacetime(self, year, month, day, hour=21):
        hz = get_hour_zhi(hour)
        up_val = (year + month + day) % 8
        up = up_val if up_val != 0 else 8
        lo_val = (year + month + day + hz) % 8
        lo = lo_val if lo_val != 0 else 8
        dong_val = (year + month + day + hz) % 6
        dong = dong_val if dong_val != 0 else 6

        u_bg, l_bg = BAGUA[up], BAGUA[lo]
        hex_name = HEX_NAMES.get((u_bg, l_bg), f'{u_bg}{l_bg}')

        ti, yong = (u_bg, l_bg) if dong <= 3 else (l_bg, u_bg)
        ti_wx = BAGUA_WX[ti]
        yong_wx = BAGUA_WX[yong]

        rel = '比和'
        if ti_wx == yong_wx:
            rel = '比和'
        elif WX_SHENG.get(ti_wx) == yong_wx:
            rel = '体生用(泄气)'
        elif WX_SHENG.get(yong_wx) == ti_wx:
            rel = '用生体(得益)'
        elif WX_KE.get(ti_wx) == yong_wx:
            rel = '体克用(劳力)'
        elif WX_KE.get(yong_wx) == ti_wx:
            rel = '用克体(受制)'

        gong_wx = BAGUA_WX[u_bg]

        yao_wxs = {
            1: BAGUA_WX[l_bg], 2: BAGUA_WX[l_bg],
            3: BAGUA_WX[u_bg], 4: BAGUA_WX[u_bg],
            5: BAGUA_WX[u_bg], 6: BAGUA_WX[u_bg],
        }

        liuqin_yao = {}
        for i in range(1, 7):
            liuqin_yao[i] = get_liuqin(gong_wx, yao_wxs[i])

        return {
            'upper': u_bg, 'lower': l_bg, 'hexagram': hex_name,
            'dong_yao': dong,
            'ti': ti, 'yong': yong, 'ti_wx': ti_wx, 'yong_wx': yong_wx,
            'gong': u_bg, 'gong_wx': gong_wx, 'relation': rel,
            'liuqin_yao': liuqin_yao, 'yao_wxs': yao_wxs,
            '_hour_zhi': hz, '_up_val': up, '_lo_val': lo, '_dong_val': dong,
        }

    # ==================================================================
    # 模块二：世应定位
    # ==================================================================

    def get_shi_ying(self, upper_bg, lower_bg, dong_yao):
        if upper_bg == lower_bg:
            shi = 6; ying = 3
        else:
            shi = dong_yao; ying = SHI_YING_MAP[shi]
        return shi, ying

    # ==================================================================
    # 模块三：变卦生成
    # ==================================================================

    def get_changed_hexagram(self, upper_bg, lower_bg, dong_yao):
        up_bits = TRIGRAM_BITS[upper_bg]
        lo_bits = TRIGRAM_BITS[lower_bg]

        if dong_yao <= 3:
            bit_pos = 3 - dong_yao
            new_lo = lo_bits ^ (1 << bit_pos)
            new_upper = upper_bg
            new_lower = BITS_TO_BG[new_lo]
            ti = new_upper; yong = new_lower
        else:
            bit_pos = 6 - dong_yao
            new_up = up_bits ^ (1 << bit_pos)
            new_upper = BITS_TO_BG[new_up]
            new_lower = lower_bg
            ti = new_lower; yong = new_upper

        changed_hex = HEX_NAMES.get((new_upper, new_lower), f'{new_upper}{new_lower}')

        return {
            'changed_upper': new_upper,
            'changed_lower': new_lower,
            'changed_hexagram': changed_hex,
            'ti': ti, 'yong': yong,
            'ti_wx': BAGUA_WX[ti],
            'yong_wx': BAGUA_WX[yong],
        }

    # ==================================================================
    # 模块四：六爻评分（V150核心）
    # ==================================================================
    # 使用 V140 的六爻权重评分体系
    # ==================================================================

    def score_front_by_yao(self, gua, shi, ying, window, month):
        """六爻权重评分所有35个前区号码"""
        n = len(window)
        dong_yao = gua['dong_yao']

        # 易学评分：每爻综合权重
        yao_composite = {}
        for y_pos in range(1, 7):
            lq = gua['liuqin_yao'].get(y_pos, '无关')
            base = LIUQIN_WEIGHT.get(lq, 0.0)
            if y_pos == shi: base += 0.5  # 世爻核心加成
            if y_pos == ying: base += 0.3  # 应爻呼应加成
            if y_pos == dong_yao: base += 0.4  # 动爻变化加成
            if lq == '妻财': base += 0.3  # 妻财额外加成
            yao_composite[y_pos] = base

        # 历史统计
        hist = window[-30:] if len(window) > 30 else window
        freq = Counter()
        for _, _, f, _ in hist:
            freq.update(f)

        # 热号趋势
        hot = [0.0] * 35
        for i, (_, _, f, _) in enumerate(window):
            w = 0.5 + 0.5 * (i + 1) / n
            for x in f:
                hot[x - 1] += w
        hot_max = max(hot) or 1

        # 遗漏
        miss = [n] * 35
        for i, (_, _, f, _) in enumerate(reversed(window)):
            for x in f:
                miss[x - 1] = min(miss[x - 1], i)

        # 月令五行旺衰
        month_wx_state = MONTH_WX_STATE.get(month, {})
        wx_state = {k: WX_STATE_VAL.get(v, 0) for k, v in month_wx_state.items()}

        # 上期号码
        last_front = window[-1][2]

        # 综合评分
        scores = {}
        for num in range(1, 36):
            # 所属爻位
            y_pos = 1
            for y in range(1, 7):
                if num in YAO_RANGES[y]:
                    y_pos = y
                    break

            # 易学评分 (0-2.0)
            yi = yao_composite.get(y_pos, 0.0)

            # 妻财爻内额外加分
            if gua['liuqin_yao'].get(y_pos) == '妻财':
                yi += 0.2

            # 上期邻号
            for ln in last_front:
                if abs(num - ln) == 1:
                    yi += 0.1
                    break

            # 上期重号
            if num in last_front:
                yi += 0.15

            # 历史频率
            hist_score = freq.get(num, 0) / max(len(hist), 1) * 5

            # 热号趋势
            hot_score = hot[num - 1] / hot_max * 2

            # 遗漏回补 (遗漏越大越可能出)
            miss_val = miss[num - 1]
            if miss_val <= 3:
                miss_score = 0.5
            elif miss_val <= 8:
                miss_score = 1.0
            elif miss_val <= 15:
                miss_score = 2.0
            elif miss_val <= 25:
                miss_score = 3.0
            else:
                miss_score = 1.5

            # 五行旺衰
            n_wx = wx_of(num)
            wx_bonus = wx_state.get(n_wx, 0) * 10

            total = yi * 10 + hist_score + hot_score + miss_score + wx_bonus
            scores[num] = total

        return scores

    # ==================================================================
    # 模块五：V133五行后区评分
    # ==================================================================

    def score_back_wuxing(self, gua, window, month):
        """五行后区评分"""
        n = len(window)
        month_wx = MONTH_WX_STATE.get(month, {})
        gong_wx = gua['gong_wx']

        # 每个后区号码的五行频率
        wx_b_freq = Counter()
        for _, _, _, back in window:
            for b in back:
                wx_b_freq[wx_of(b, back=True)] += 1

        # 五行旺衰
        wx_power = {}
        for wx in ALL_WX:
            state = month_wx.get(wx, '休')
            base = WX_STATE_VAL.get(state, 0)
            freq_bonus = wx_b_freq.get(wx, 0) / max(n, 1)
            wx_power[wx] = base + freq_bonus * 0.5

        # 宫卦五行生克关系
        gong_ke = WX_KE.get(gong_wx, '')  # 宫所克 = 妻财
        gong_sheng = WX_SHENG.get(gong_wx, '')  # 宫所生 = 子孙

        # 评分所有后区组合
        scored = []
        for bp in ALL_BACK_PAIRS:
            b1, b2 = bp
            w1 = wx_of(b1, back=True)
            w2 = wx_of(b2, back=True)

            score = 0
            # 妻财五行加分 (宫克)
            if w1 == gong_ke: score += 10
            if w2 == gong_ke: score += 10
            # 子孙五行加分 (宫生)
            if w1 == gong_sheng: score += 5
            if w2 == gong_sheng: score += 5
            # 五行旺衰
            score += wx_power.get(w1, 0) * 5
            score += wx_power.get(w2, 0) * 5
            # 月令中旺相优先
            s1 = month_wx.get(w1, '休')
            s2 = month_wx.get(w2, '休')
            if s1 in ('旺', '相'): score += 3
            if s2 in ('旺', '相'): score += 3

            scored.append((score, list(bp)))

        scored.sort(key=lambda x: -x[0])
        return scored

    # ==================================================================
    # 模块六：核心聚焦（V150核心）
    # ==================================================================

    def get_core_focus(self, gua, shi, ying, window, month):
        """
        核心聚焦：从六爻中识别核心爻位和特征爻位
        
        核心爻位（贡献3个核心号码）：
          1. 妻财爻（如果有）：财富聚集，最高优先级
          2. 世爻位：自身核心
          3. 动爻位：变化核心
        
        特征爻位（贡献2个特色号码）：
          1. 应爻位：对方呼应
          2. 官鬼爻：机遇显现
          3. 父母爻：保护支持
          4. 子孙爻：产出收益
        """
        dong_yao = gua['dong_yao']
        liuqin_yao = gua['liuqin_yao']

        # 核心爻位：妻财爻 > 世爻 > 动爻
        core_candidates = []
        # 妻财爻优先
        for i in range(1, 7):
            if liuqin_yao.get(i) == '妻财':
                core_candidates.append((i, 100))
        # 世爻
        core_candidates.append((shi, 90))
        # 动爻
        core_candidates.append((dong_yao, 80))

        # 去重取前3
        core_yao = []
        seen = set()
        for y_pos, _ in sorted(core_candidates, key=lambda x: -x[1]):
            if y_pos not in seen and len(core_yao) < 3:
                core_yao.append(y_pos)
                seen.add(y_pos)

        # 特征爻位：应爻 + 官鬼/父母/子孙
        feature_candidates = []
        feature_candidates.append((ying, 80))
        for i in range(1, 7):
            if i not in seen:
                lq = liuqin_yao.get(i, '无关')
                if lq == '官鬼':
                    feature_candidates.append((i, 70))
                elif lq == '父母':
                    feature_candidates.append((i, 60))
                elif lq == '子孙':
                    feature_candidates.append((i, 50))

        # 取前2
        feature_yao = []
        for y_pos, _ in sorted(feature_candidates, key=lambda x: -x[1]):
            if y_pos not in seen and len(feature_yao) < 2:
                feature_yao.append(y_pos)
                seen.add(y_pos)

        return core_yao, feature_yao

    # ==================================================================
    # 模块七：号码选择
    # ==================================================================

    def pick_numbers_from_yao(self, yao_pos, count, scores, exclude=None):
        """
        从指定爻位范围选count个号码
        
        在爻位范围内，按评分排序取前N个
        """
        if exclude is None:
            exclude = set()
        yao_range = list(YAO_RANGES[yao_pos])
        candidates = [(n, scores.get(n, 0)) for n in yao_range if n not in exclude]
        candidates.sort(key=lambda x: -x[1])
        return [n for n, _ in candidates[:count]]

    # ==================================================================
    # 模块八：主预测
    # ==================================================================

    def predict(self, window, date, period, **kw):
        """V150 主预测：核心聚焦"""
        year, month, day = date

        # 1. 时空起卦
        gua = self.qigua_spacetime(year, month, day)
        shi, ying = self.get_shi_ying(gua['upper'], gua['lower'], gua['dong_yao'])
        changed = self.get_changed_hexagram(gua['upper'], gua['lower'], gua['dong_yao'])

        # 2. 六爻评分
        scores = self.score_front_by_yao(gua, shi, ying, window, month)

        # 3. 核心聚焦
        core_yao, feature_yao = self.get_core_focus(gua, shi, ying, window, month)

        # 4. 后区评分
        back_scored = self.score_back_wuxing(gua, window, month)

        # 5. 核心号码 (3个)
        core_nums = []
        for cy in core_yao:
            picked = self.pick_numbers_from_yao(cy, 1, scores, set(core_nums))
            for n in picked:
                if n not in core_nums:
                    core_nums.append(n)
            if len(core_nums) >= 3:
                break

        # 确保3个核心
        if len(core_nums) < 3:
            all_ranked = sorted(scores.keys(), key=lambda n: -scores[n])
            for n in all_ranked:
                if n not in core_nums:
                    core_nums.append(n)
                    if len(core_nums) >= 3:
                        break

        # 6. 特征号码池 (每个特征爻位提供多个候选)
        feature_pool = {}
        for fy in feature_yao:
            feature_pool[fy] = self.pick_numbers_from_yao(fy, 5, scores, set(core_nums))

        # 7. 后区池 (Top 5不同组合)
        back_pool = []
        used_back = set()
        for score, bp in back_scored:
            key = tuple(bp)
            if key not in used_back:
                used_back.add(key)
                back_pool.append(bp)
                if len(back_pool) >= 5:
                    break

        # 8. 生成5注
        tickets = []
        used_combos = set()

        for idx in range(5):
            ticket_core = list(core_nums)

            # 特征号码：从特征爻位池中轮换
            ticket_features = []
            for fy in feature_yao:
                pool = feature_pool.get(fy, [])
                if pool:
                    n = pool[idx % len(pool)]
                    if n not in ticket_core and n not in ticket_features:
                        ticket_features.append(n)

            # 补足特征
            if len(ticket_features) < 2:
                all_ranked = sorted(scores.keys(), key=lambda n: -scores[n])
                for n in all_ranked:
                    if n not in ticket_core and n not in ticket_features:
                        ticket_features.append(n)
                        if len(ticket_features) >= 2:
                            break

            # 组合
            front = sorted(ticket_core + ticket_features[:2])
            front = sorted(set(front))[:5]

            if len(front) < 5:
                all_ranked = sorted(scores.keys(), key=lambda n: -scores[n])
                for n in all_ranked:
                    if n not in front:
                        front.append(n)
                        if len(front) >= 5:
                            break
                front = sorted(front[:5])

            # 后区
            back = back_pool[idx % len(back_pool)] if back_pool else [1, 2]

            # 去重
            key = (tuple(front), tuple(back))
            if key not in used_combos:
                used_combos.add(key)
                tickets.append({
                    'front': front,
                    'back': back,
                    'strategy': f'V150-核心注{idx+1}',
                    'hexagram': gua['hexagram'],
                    'changed_hexagram': changed['changed_hexagram'],
                    'relation': gua['relation'],
                    'core_yao': core_yao,
                    'feature_yao': feature_yao,
                    'core_nums': core_nums,
                    'ti_wx': gua['ti_wx'],
                    'yong_wx': gua['yong_wx'],
                })

        # 补足到5注
        if len(tickets) < 5:
            for i in range(1, 36):
                for j in range(i + 1, 13):
                    if len(tickets) >= 5:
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
                            'strategy': f'V150-补充注{len(tickets)+1}',
                            'hexagram': gua['hexagram'],
                            'changed_hexagram': changed['changed_hexagram'],
                            'relation': gua['relation'],
                            'core_yao': core_yao,
                            'feature_yao': feature_yao,
                            'core_nums': core_nums,
                            'ti_wx': gua['ti_wx'],
                            'yong_wx': gua['yong_wx'],
                        })

        return {
            'period': period,
            'date': list(date),
            'model': 'V150',
            'gua': gua['hexagram'],
            'changed_gua': changed['changed_hexagram'],
            'relation': gua['relation'],
            'core_yao': core_yao,
            'feature_yao': feature_yao,
            'core_nums': core_nums,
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

        strat_hits = Counter()
        strat_total = Counter()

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
                if nf > bf: bf = nf
                if nb > bb: bb = nb
                if nf >= 3:
                    period_has_3plus = True
                    front3plus_total += 1
                if nb == 2:
                    period_has_back2 = True
                    back2_total += 1
                if nf >= 4:
                    front4plus_total += 1

                strat = ticket.get('strategy', '')
                strat_total[strat] += 1
                if nf >= 3 or nb == 2:
                    strat_hits[strat] += 1

                pl = 0
                pn = '无奖'
                if nf == 5 and nb == 2: pl = 1; pn = '一等奖'
                elif nf == 5 and nb == 1: pl = 2; pn = '二等奖'
                elif nf == 5 and nb == 0: pl = 3; pn = '三等奖'
                elif nf == 4 and nb == 2: pl = 4; pn = '四等奖'
                elif nf == 4 and nb == 1: pl = 5; pn = '五等奖'
                elif nf == 3 and nb == 2: pl = 6; pn = '六等奖'
                elif nf == 4 and nb == 0: pl = 7; pn = '七等奖'
                elif (nf == 3 and nb == 1) or (nf == 2 and nb == 2): pl = 8; pn = '八等奖'
                elif (nf == 3 and nb == 0) or (nf == 1 and nb == 2) or (nf == 2 and nb == 1) or (nf == 0 and nb == 2): pl = 9; pn = '九等奖'

                if pl > 0 and (bpl == 0 or pl < bpl):
                    bpl = pl
                    bpr = pn

                tr.append({
                    'front_pred': pf, 'back_pred': pb,
                    'front_hit': list(fm), 'back_hit': list(bm),
                    'front_hit_n': nf, 'back_hit_n': nb,
                    'prize_level': pl, 'prize_name': pn,
                    'strategy': strat,
                    'core_nums': ticket.get('core_nums', []),
                    'hexagram': ticket.get('hexagram', ''),
                    'changed_hexagram': ticket.get('changed_hexagram', ''),
                    'relation': ticket.get('relation', ''),
                })

            if bpl > 0:
                pc[bpl] += 1
            if bf >= 3 and bb == 2:
                front3plus_back2 += 1

            all_r.append({
                'period': per, 'date': list(date),
                'actual_front': af, 'actual_back': ab,
                'best_hits': (bf, bb), 'best_prize': bpl, 'best_prize_name': bpr,
                'has_prize': bpl > 0, 'has_3plus': period_has_3plus,
                'has_back2': period_has_back2,
                'front_hits': pfh, 'back_hits': pbh,
                'tickets': tr,
                'hexagram': pred.get('gua', ''),
                'changed_hexagram': pred.get('changed_gua', ''),
                'relation': pred.get('relation', ''),
                'core_nums': pred.get('core_nums', []),
                'core_yao': pred.get('core_yao', []),
                'feature_yao': pred.get('feature_yao', []),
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
            'strat_hits': dict(strat_hits),
            'strat_total': dict(strat_total),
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

    p = DltV150()
    p.load(draws)

    print("\n" + "=" * 70)
    print("V150 回测开始")
    print("=" * 70)
    print("V150 = 国学六爻·核心聚焦模型")
    print("核心变革：核心3个(妻财+世爻+动爻) + 特征2个(应爻+官鬼)")
    print("5注共享3核心 + 2特征轮换")
    print("后区：V133五行评分（已验证最佳方案）")
    print("=" * 70)

    r = p.backtest()

    with open('/workspace/batch_v150_results.json', 'w', encoding='utf-8') as f:
        json.dump(r, f, ensure_ascii=False, indent=2)

    s = r['summary']
    print("\n" + "=" * 70)
    print("V150 关键指标")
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
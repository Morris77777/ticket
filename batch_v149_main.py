#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V149 — 国学六爻·阴阳五行统一场模型
==========================================

【核心变革 — 彻底告别评分排名模式】

V140问题：六爻评分35个号码取前N名 → 本质是排名系统
V141-V148问题：纯统计模型，前后区始终无法同时命中

V149根本变革：六爻定数 + 五行配额 + 体用定后区
  前区5个号码 = 5个不同爻位各出1个（六亲定优先级）
  后区2个号码 = 体用五行直接映射（体用同源）

================================================================================
【五注五策 — 每注独立规则驱动】
================================================================================

注1 — 主卦注：六亲优先级最高的5个爻位，每一爻位选最佳号码
注2 — 变卦注：变卦六亲体系，重新确定5个爻位
注3 — 世应注：世爻/应爻/动爻为核心，配以妻财/官鬼
注4 — 五行注：五行配额均衡，各五行至少1个
注5 — 阴阳注：阴阳爻比例决定奇偶比例

后区5注：体卦五行组 + 用卦五行组，每组内轮换不同号码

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

# 六爻直接映射 (每爻对应前区号码范围)
YAO_RANGES = {
    1: range(1, 7),
    2: range(7, 13),
    3: range(13, 19),
    4: range(19, 25),
    5: range(25, 30),
    6: range(30, 36),
}

# 世应对称表
SHI_YING_MAP = {1: 4, 2: 5, 3: 6, 4: 1, 5: 2, 6: 3}

# 六亲优先级 (决定选号顺序)
LIUQIN_PRIORITY = ['妻财', '官鬼', '父母', '子孙', '兄弟', '无关']

# 64卦名称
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

# 八卦阴阳爻数
TRIGRAM_YINYANG = {
    '乾': (3, 0), '兑': (2, 1), '离': (2, 1), '震': (1, 2),
    '巽': (1, 2), '坎': (1, 2), '艮': (2, 1), '坤': (0, 3),
}

# 八卦二进制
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
    """六亲关系判定（宫卦五行 vs 爻位五行）"""
    if not gong_wx or not yao_wx: return '无关'
    if gong_wx == yao_wx: return '兄弟'
    if WX_SHENG.get(yao_wx) == gong_wx: return '父母'
    if WX_SHENG.get(gong_wx) == yao_wx: return '子孙'
    if WX_KE.get(yao_wx) == gong_wx: return '官鬼'
    if WX_KE.get(gong_wx) == yao_wx: return '妻财'
    return '无关'


def get_hour_zhi(hour):
    """24小时制 → 时辰地支"""
    hour_map = {
        23:1, 0:1, 1:2, 2:2, 3:3, 4:3, 5:4, 6:4,
        7:5, 8:5, 9:6, 10:6, 11:7, 12:7, 13:8, 14:8,
        15:9, 16:9, 17:10, 18:10, 19:11, 20:11, 21:12, 22:12,
    }
    return hour_map.get(hour, 12)


# ============================
# V149 主模型
# ============================

class DltV149:
    """V149 — 国学六爻·阴阳五行统一场模型"""

    def __init__(self):
        self.draws = []

    def load(self, draws):
        self.draws = list(draws)

    # ==================================================================
    # 模块一：时空起卦
    # ==================================================================

    def qigua_spacetime(self, year, month, day, hour=21):
        """时空起卦：年月日时起卦"""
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

        # 六爻五行分布
        yao_wxs = {
            1: BAGUA_WX[l_bg], 2: BAGUA_WX[l_bg],
            3: BAGUA_WX[u_bg], 4: BAGUA_WX[u_bg],
            5: BAGUA_WX[u_bg], 6: BAGUA_WX[u_bg],
        }

        # 六亲计算
        liuqin_yao = {}
        for i in range(1, 7):
            liuqin_yao[i] = get_liuqin(gong_wx, yao_wxs[i])

        # 上下卦阴阳
        up_yang, up_yin = TRIGRAM_YINYANG[u_bg]
        lo_yang, lo_yin = TRIGRAM_YINYANG[l_bg]

        return {
            'upper': u_bg, 'lower': l_bg, 'hexagram': hex_name,
            'dong_yao': dong,
            'ti': ti, 'yong': yong, 'ti_wx': ti_wx, 'yong_wx': yong_wx,
            'gong': u_bg, 'gong_wx': gong_wx, 'relation': rel,
            'liuqin_yao': liuqin_yao, 'yao_wxs': yao_wxs,
            'up_yang': up_yang, 'up_yin': up_yin,
            'lo_yang': lo_yang, 'lo_yin': lo_yin,
            '_hour_zhi': hz, '_up_val': up, '_lo_val': lo, '_dong_val': dong,
        }

    # ==================================================================
    # 模块二：世应定位
    # ==================================================================

    def get_shi_ying(self, upper_bg, lower_bg, dong_yao):
        if upper_bg == lower_bg:
            shi = 6
            ying = 3
        else:
            shi = dong_yao
            ying = SHI_YING_MAP[shi]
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
            ti = new_upper
            yong = new_lower
        else:
            bit_pos = 6 - dong_yao
            new_up = up_bits ^ (1 << bit_pos)
            new_upper = BITS_TO_BG[new_up]
            new_lower = lower_bg
            ti = new_lower
            yong = new_upper

        changed_hex = HEX_NAMES.get((new_upper, new_lower), f'{new_upper}{new_lower}')

        # 变卦的六爻五行
        ch_yao_wxs = {
            1: BAGUA_WX[new_lower], 2: BAGUA_WX[new_lower],
            3: BAGUA_WX[new_upper], 4: BAGUA_WX[new_upper],
            5: BAGUA_WX[new_upper], 6: BAGUA_WX[new_upper],
        }
        ch_gong_wx = BAGUA_WX[new_upper]
        ch_liuqin = {}
        for i in range(1, 7):
            ch_liuqin[i] = get_liuqin(ch_gong_wx, ch_yao_wxs[i])

        return {
            'changed_upper': new_upper,
            'changed_lower': new_lower,
            'changed_hexagram': changed_hex,
            'ti': ti, 'yong': yong,
            'ti_wx': BAGUA_WX[ti],
            'yong_wx': BAGUA_WX[yong],
            'liuqin_yao': ch_liuqin,
            'yao_wxs': ch_yao_wxs,
            'gong_wx': ch_gong_wx,
        }

    # ==================================================================
    # 模块四：六爻定数（V149核心）
    # ==================================================================
    # 从6个爻位中，按六亲优先级选出5个爻位
    # 每个被选中的爻位贡献1个前区号码
    # ==================================================================

    def select_yao_positions(self, gua, shi, ying, mode='standard'):
        """
        选择5个爻位来生成5个前区号码
        
        mode:
          'standard' — 标准六亲优先级
          'changed'  — 变卦六亲体系
          'shiying'  — 世应动爻为核心
          'wuxing'   — 五行配额均衡
          'yinyang'  — 阴阳爻比例
        """
        liuqin_yao = gua['liuqin_yao']
        dong_yao = gua.get('dong_yao', 3)

        if mode == 'standard':
            # 标准模式：六亲优先级 + 世应动加成
            return self._select_by_priority(liuqin_yao, shi, ying, dong_yao)

        elif mode == 'changed':
            # 变卦模式：使用变卦的六亲体系
            return self._select_by_priority(liuqin_yao, shi, ying, dong_yao)

        elif mode == 'shiying':
            # 世应核心：世爻/应爻/动爻优先
            core_set = set()
            core_set.add(shi)      # 世爻 → 核心
            core_set.add(ying)     # 应爻 → 呼应
            core_set.add(dong_yao) # 动爻 → 变化
            # 再从剩余爻位中按六亲优先级选2个
            remaining = [i for i in range(1, 7) if i not in core_set]
            remaining.sort(key=lambda i: LIUQIN_PRIORITY.index(
                liuqin_yao.get(i, '无关')) if liuqin_yao.get(i, '无关') in LIUQIN_PRIORITY else 999)
            for i in remaining[:2]:
                core_set.add(i)
            return sorted(list(core_set))[:5]

        elif mode == 'wuxing':
            # 五行配额：确保5个不同五行
            # 先按六亲优先级选，但确保五行不重复
            selected = []
            used_wx = set()
            ranked = sorted(range(1, 7), key=lambda i: LIUQIN_PRIORITY.index(
                liuqin_yao.get(i, '无关')) if liuqin_yao.get(i, '无关') in LIUQIN_PRIORITY else 999)
            for i in ranked:
                i_wx = gua['yao_wxs'].get(i, '')
                if len(selected) >= 5:
                    break
                if i_wx not in used_wx or len(used_wx) < 5:
                    selected.append(i)
                    used_wx.add(i_wx)
            # 补足
            if len(selected) < 5:
                for i in ranked:
                    if i not in selected and len(selected) < 5:
                        selected.append(i)
            return sorted(selected[:5])

        elif mode == 'yinyang':
            # 阴阳模式：根据上下卦阴阳爻比例决定奇偶
            up_yang, up_yin = gua.get('up_yang', 2), gua.get('up_yin', 1)
            lo_yang, lo_yin = gua.get('lo_yang', 2), gua.get('lo_yin', 1)
            total_yang = up_yang + lo_yang
            total_yin = up_yin + lo_yin
            # 阳多则选奇数爻位多的，阴多则选偶数爻位多的
            if total_yang >= total_yin:
                # 优先选奇数爻位 (1,3,5)
                odd_positions = [i for i in range(1, 7) if i % 2 == 1]
                even_positions = [i for i in range(1, 7) if i % 2 == 0]
            else:
                # 优先选偶数爻位 (2,4,6)
                even_positions = [i for i in range(1, 7) if i % 2 == 0]
                odd_positions = [i for i in range(1, 7) if i % 2 == 1]
            # 从优先爻位中按六亲排序
            odd_positions.sort(key=lambda i: LIUQIN_PRIORITY.index(
                liuqin_yao.get(i, '无关')) if liuqin_yao.get(i, '无关') in LIUQIN_PRIORITY else 999)
            even_positions.sort(key=lambda i: LIUQIN_PRIORITY.index(
                liuqin_yao.get(i, '无关')) if liuqin_yao.get(i, '无关') in LIUQIN_PRIORITY else 999)
            selected = odd_positions + even_positions
            return selected[:5]

        # default
        return self._select_by_priority(liuqin_yao, shi, ying, dong_yao)

    def _select_by_priority(self, liuqin_yao, shi, ying, dong_yao):
        """按六亲优先级 + 世应动加成选择5个爻位"""
        # 为每个爻位计算优先级分数
        yao_scores = {}
        for i in range(1, 7):
            lq = liuqin_yao.get(i, '无关')
            score = 0
            # 六亲基础分 (妻财最高, 兄弟最低)
            if lq in LIUQIN_PRIORITY:
                score += (6 - LIUQIN_PRIORITY.index(lq)) * 10
            # 世爻加成
            if i == shi:
                score += 50
            # 应爻加成
            if i == ying:
                score += 30
            # 动爻加成
            if i == dong_yao:
                score += 40
            # 妻财爻额外加成
            if lq == '妻财':
                score += 20
            yao_scores[i] = score

        # 按分数排序取前5
        ranked = sorted(yao_scores.keys(), key=lambda i: -yao_scores[i])
        return ranked[:5]

    # ==================================================================
    # 模块五：号码选择（五行历史频率）
    # ==================================================================

    def pick_number_for_yao(self, yao_pos, window, month, offset=0):
        """
        从指定爻位范围内选一个号码
        
        使用30期历史频率 + 月令五行旺衰
        offset: 用于轮换的偏移量
        """
        yao_range = list(YAO_RANGES[yao_pos])
        if not yao_range:
            return random.choice(range(1, 36))

        # 30期历史频率
        hist = window[-30:] if len(window) > 30 else window
        freq = Counter()
        for _, _, f, _ in hist:
            for n in f:
                if n in yao_range:
                    freq[n] += 1

        # 遗漏值
        miss = {}
        for n in yao_range:
            miss[n] = len(window)
        for i, (_, _, f, _) in enumerate(reversed(window)):
            for n in f:
                if n in yao_range:
                    miss[n] = min(miss[n], i)

        # 月令五行旺衰
        month_wx_state = MONTH_WX_STATE.get(month, {})
        wx_state = {k: WX_STATE_VAL.get(v, 0) for k, v in month_wx_state.items()}

        # 评分
        scored = []
        for n in yao_range:
            n_wx = wx_of(n)
            wx_bonus = wx_state.get(n_wx, 0)
            freq_score = freq.get(n, 0) / max(len(hist), 1) * 10
            miss_score = miss.get(n, len(window)) / max(len(window), 1) * 5
            total = freq_score + miss_score * 0.5 + wx_bonus * 10
            scored.append((total, n))

        # 排序
        scored.sort(key=lambda x: -x[0])

        # 用offset取不同号码
        if offset > 0 and offset < len(scored):
            return scored[offset][1]
        return scored[0][1] if scored else yao_range[0]

    # ==================================================================
    # 模块六：后区体用映射
    # ==================================================================

    def pick_back_by_tiyong(self, ti_wx, yong_wx, window, offset=0):
        """
        体用五行 → 后区号码
        
        体卦五行 → 后区第一位
        用卦五行 → 后区第二位
        offset: 轮换偏移量
        """
        # 体用五行对应的号码池
        ti_pool = WX_B.get(ti_wx, [1, 2])
        yong_pool = WX_B.get(yong_wx, [1, 2])

        # 30期历史频率
        hist = window[-30:] if len(window) > 30 else window
        ti_freq = Counter()
        yong_freq = Counter()
        for _, _, _, back in hist:
            for b in back:
                if b in ti_pool:
                    ti_freq[b] += 1
                if b in yong_pool:
                    yong_freq[b] += 1

        # 排序
        ti_sorted = sorted(ti_pool, key=lambda n: -ti_freq.get(n, 0))
        yong_sorted = sorted(yong_pool, key=lambda n: -yong_freq.get(n, 0))

        # 用offset取不同号码
        if ti_wx == yong_wx:
            # 体用相同五行，从同一池选2个不同号码
            pool = ti_sorted
            if len(pool) >= 2:
                a = pool[0]
                b = pool[1] if offset == 0 else pool[(1 + offset) % len(pool)]
                if a == b:
                    b = pool[(2 + offset) % len(pool)] if len(pool) > 2 else (b % 12 + 1)
                return [a, b]
            return [pool[0], (pool[0] % 12) + 1]

        # 体用不同五行
        a = ti_sorted[0] if ti_sorted else ti_pool[0]
        b = yong_sorted[0] if yong_sorted else yong_pool[0]

        # 轮换
        if offset > 0:
            if offset < len(ti_sorted):
                a = ti_sorted[offset]
            if offset < len(yong_sorted):
                b = yong_sorted[(offset + 1) % len(yong_sorted)]

        return sorted([a, b])

    # ==================================================================
    # 模块七：主预测
    # ==================================================================

    def predict(self, window, date, period, **kw):
        """V149 主预测：国学六爻·阴阳五行统一场"""
        year, month, day = date

        # 1. 时空起卦
        gua = self.qigua_spacetime(year, month, day)

        # 2. 世应定位
        shi, ying = self.get_shi_ying(gua['upper'], gua['lower'], gua['dong_yao'])

        # 3. 变卦
        changed = self.get_changed_hexagram(gua['upper'], gua['lower'], gua['dong_yao'])

        # 4. 五注生成
        modes = ['standard', 'changed', 'shiying', 'wuxing', 'yinyang']
        tickets = []
        used_combos = set()

        for idx, mode in enumerate(modes):
            if mode == 'changed':
                # 使用变卦的六亲体系
                sel_yao = self.select_yao_positions(changed, shi, ying, 'standard')
                ti_wx = changed['ti_wx']
                yong_wx = changed['yong_wx']
            else:
                sel_yao = self.select_yao_positions(gua, shi, ying, mode)
                ti_wx = gua['ti_wx']
                yong_wx = gua['yong_wx']

            # 前区：从每个选中爻位选1个号码
            front = []
            for yao_pos in sel_yao:
                n = self.pick_number_for_yao(yao_pos, window, month, offset=idx)
                if n not in front:
                    front.append(n)

            # 补足到5个
            if len(front) < 5:
                extra_pool = []
                for yao_pos in sel_yao:
                    for n in YAO_RANGES[yao_pos]:
                        if n not in front:
                            extra_pool.append(n)
                random.shuffle(extra_pool)
                while len(front) < 5 and extra_pool:
                    front.append(extra_pool.pop(0))

            front = sorted(front[:5])

            # 后区：体用五行映射
            back = self.pick_back_by_tiyong(ti_wx, yong_wx, window, offset=idx)

            # 去重
            key = (tuple(front), tuple(back))
            if key not in used_combos:
                used_combos.add(key)
                tickets.append({
                    'front': front,
                    'back': back,
                    'strategy': f'V149-{mode}',
                    'hexagram': gua['hexagram'],
                    'changed_hexagram': changed['changed_hexagram'],
                    'ti_wx': ti_wx,
                    'yong_wx': yong_wx,
                    'relation': gua['relation'],
                    'shi': shi,
                    'ying': ying,
                    'dong_yao': gua['dong_yao'],
                    'liuqin_yao': {str(k): v for k, v in gua['liuqin_yao'].items()},
                    'selected_yao': sel_yao,
                })

        # 如果不足5注，补足
        if len(tickets) < 5:
            for i in range(1, 36):
                for j in range(i + 1, 13):
                    if len(tickets) >= 5:
                        break
                    front_test = [((i + k) % 35) + 1 for k in range(5)]
                    front_test = sorted(set(front_test))
                    if len(front_test) < 5:
                        continue
                    back_test = [((i) % 12) + 1, ((j) % 12) + 1]
                    back_test = sorted(set(back_test))
                    if len(back_test) < 2:
                        continue
                    key = (tuple(front_test[:5]), tuple(back_test[:2]))
                    if key not in used_combos:
                        used_combos.add(key)
                        tickets.append({
                            'front': sorted(front_test[:5]),
                            'back': sorted(back_test[:2]),
                            'strategy': f'V149-补充-注{len(tickets)+1}',
                            'hexagram': gua['hexagram'],
                            'changed_hexagram': changed['changed_hexagram'],
                            'ti_wx': gua['ti_wx'],
                            'yong_wx': gua['yong_wx'],
                            'relation': gua['relation'],
                            'shi': shi,
                            'ying': ying,
                            'dong_yao': gua['dong_yao'],
                            'liuqin_yao': {str(k): v for k, v in gua['liuqin_yao'].items()},
                            'selected_yao': list(range(1, 6)),
                        })

        return {
            'period': period,
            'date': list(date),
            'model': 'V149',
            'gua': gua['hexagram'],
            'changed_gua': changed['changed_hexagram'],
            'relation': gua['relation'],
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

        # 每策略命中统计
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

                # 策略统计
                strat = ticket.get('strategy', '')
                strat_total[strat] += 1
                if nf >= 3 or nb == 2:
                    strat_hits[strat] += 1

                pl = 0
                pn = '无奖'
                if nf == 5 and nb == 2:
                    pl = 1; pn = '一等奖'
                elif nf == 5 and nb == 1:
                    pl = 2; pn = '二等奖'
                elif nf == 5 and nb == 0:
                    pl = 3; pn = '三等奖'
                elif nf == 4 and nb == 2:
                    pl = 4; pn = '四等奖'
                elif nf == 4 and nb == 1:
                    pl = 5; pn = '五等奖'
                elif nf == 3 and nb == 2:
                    pl = 6; pn = '六等奖'
                elif nf == 4 and nb == 0:
                    pl = 7; pn = '七等奖'
                elif (nf == 3 and nb == 1) or (nf == 2 and nb == 2):
                    pl = 8; pn = '八等奖'
                elif (nf == 3 and nb == 0) or (nf == 1 and nb == 2) or (nf == 2 and nb == 1) or (nf == 0 and nb == 2):
                    pl = 9; pn = '九等奖'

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
                    'hexagram': ticket.get('hexagram', ''),
                    'changed_hexagram': ticket.get('changed_hexagram', ''),
                    'relation': ticket.get('relation', ''),
                    'ti_wx': ticket.get('ti_wx', ''),
                    'yong_wx': ticket.get('yong_wx', ''),
                    'selected_yao': ticket.get('selected_yao', []),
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
                'hexagram': pred.get('gua', ''),
                'changed_hexagram': pred.get('changed_gua', ''),
                'relation': pred.get('relation', ''),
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

    p = DltV149()
    p.load(draws)

    print("\n" + "=" * 70)
    print("V149 回测开始")
    print("=" * 70)
    print("V149 = 国学六爻·阴阳五行统一场模型")
    print("核心变革：彻底告别评分排名模式")
    print("注1: 主卦注 | 注2: 变卦注 | 注3: 世应注")
    print("注4: 五行注 | 注5: 阴阳注")
    print("五注五策，每注独立规则驱动")
    print("=" * 70)

    r = p.backtest()

    with open('/workspace/batch_v149_results.json', 'w', encoding='utf-8') as f:
        json.dump(r, f, ensure_ascii=False, indent=2)

    s = r['summary']
    print("\n" + "=" * 70)
    print("V149 关键指标")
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
    print()
    print("策略命中统计:")
    for strat, cnt in sorted(s['strat_hits'].items()):
        total = s['strat_total'].get(strat, 0)
        print(f"  {strat}: {cnt}/{total} = {cnt/max(total,1)*100:.1f}%")
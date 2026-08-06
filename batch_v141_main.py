#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V141 — 爻位定数·历史推演模型
=====================================

V141核心变革：六爻的六亲关系直接决定从哪些号码范围选号，以及选几个。
这不再是排名系统，而是真正的六爻预测——六亲定数，爻位定号。

================================================================================
【核心变革 - 六亲定数（相对于V140/V139的评分排名模式）】
================================================================================

V140的问题：用六爻给35个号码评分，然后取前N名。这本质是排名系统，不是真正的六爻预测。

V141的根本改变：六爻的六亲关系直接决定从哪些号码范围选号，以及选几个。

### 六亲定数规则（每爻的六亲决定选号数量）

| 六亲 | 选号数量 | 含义 |
|------|---------|------|
| 妻财 | 2 | 财富聚集地 |
| 官鬼 | 1 | 机遇显现 |
| 父母 | 1 | 保护支持 |
| 子孙 | 1 | 产出收益 |
| 兄弟 | 0 | 竞争消耗 |
| 无关 | 0 | 无关 |

### 加成规则
- 动爻位：额外+1（变化核心）
- 世爻位：额外+1（自身核心）
- 应爻位：额外+1（对方呼应）

### 历史数据辅助（30期）
- 在选定的爻位范围内，使用最近30期历史数据
- 统计每个号码在范围内的出现频率
- 评分 = 六亲定数分 + 历史频率分 + 五行能量分

### 5注生成
- 先确定从哪些爻位选号（六亲决定）
- 从每个选定爻位选N个号码（六亲决定数量）
- 这N个号码中，按历史评分排序
- 5注通过轮换不同组合来覆盖

### 后区
- 变卦体用五行决定后区范围
- 体用五行相同时，取该五行下历史频率最高的2个号码
- 体用五行不同时，各取1个
- 5注使用5个不同的后区配对（通过轮换体用五行内的其他号码）

================================================================================
【完整预测流程】
================================================================================

开奖日期(y,m,d) → 时空起卦 → 本卦(六爻+六亲+世应)
                              ↓
                         动爻变化 → 变卦(体用五行)
                              ↓
                    ┌─── 六亲定数 ──────────────┐
                    │   妻财爻→选2个,官鬼爻→选1个   │
                    │   父母爻→选1个,子孙爻→选1个   │
                    │   兄弟爻→选0个                │
                    │   世爻/应爻/动爻各+1加成       │
                    ├─── 历史推演 ──────────────┤
                    │   30期历史频率 + 热号趋势     │
                    │   + 遗漏反弹                 │
                    ├─── 5注轮换 ──────────────┤
                    │   世爻核心共享 + 滑动窗口轮换  │
                    │   变卦体用五行 → 后区         │
                    └─── 5注完整预测 ──────────────┘

================================================================================
"""

import json, math, sys, random
from collections import Counter

# ============================
# 常量定义 (与V140共享)
# ============================

WX_SHENG = {'金':'水','水':'木','木':'火','火':'土','土':'金'}
WX_KE    = {'金':'木','木':'土','土':'水','水':'火','火':'金'}
ALL_WX   = ['金','木','水','火','土']

BAGUA = {1:'乾',2:'兑',3:'离',4:'震',5:'巽',6:'坎',7:'艮',8:'坤'}
BAGUA_WX = {'乾':'金','兑':'金','离':'火','震':'木','巽':'木','坎':'水','艮':'土','坤':'土'}

# 前区五行分组 (保留用于回测兼容)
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

# 月令旺衰 (保留用于兼容)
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

# ============================
# V141 核心常量：六亲定数
# ============================
# 每爻的六亲决定从该爻范围选多少个号码
# 妻财最多(2个)，兄弟最少(0个)

LIUQIN_PICK_COUNT = {
    '妻财': 2,   # 财富聚集地：选2个
    '官鬼': 1,   # 机遇显现：选1个
    '父母': 1,   # 保护支持：选1个
    '子孙': 1,   # 产出收益：选1个
    '兄弟': 0,   # 竞争消耗：选0个
    '无关': 0,   # 无关：选0个
}

# 六亲权重 (用于评分中的六亲基础分)
LIUQIN_WEIGHT = {
    '妻财': 1.0,   # 财富 → 最高
    '官鬼': 0.8,   # 机遇
    '父母': 0.6,   # 保护
    '子孙': 0.5,   # 产出
    '兄弟': 0.3,   # 竞争 → 最低
    '无关': 0.0,
}

# 六爻直接映射 (每爻对应前区号码范围)
YAO_RANGES = {
    1: range(1, 7),    # 初爻: 1-6   (6个号码)
    2: range(7, 13),   # 二爻: 7-12  (6个号码)
    3: range(13, 19),  # 三爻: 13-18 (6个号码)
    4: range(19, 25),  # 四爻: 19-24 (6个号码)
    5: range(25, 30),  # 五爻: 25-30 (6个号码)
    6: range(30, 36),  # 上爻: 31-35 (5个号码)
}

# 世应对称表
SHI_YING_MAP = {1: 4, 2: 5, 3: 6, 4: 1, 5: 2, 6: 3}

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


# ============================
# 工具函数 (与V140共享)
# ============================

def wx_of(n, back=False):
    """号码转五行"""
    return WX_B_REV.get(n) if back else WX_F_REV.get(n)


def get_liuqin(gong_wx, yao_wx):
    """
    六亲关系判定（宫卦五行 vs 爻位五行）

    生我者为父母
    我生者为子孙
    克我者为官鬼
    我克者为妻财
    同我者为兄弟
    """
    if not gong_wx or not yao_wx: return '无关'
    if gong_wx == yao_wx: return '兄弟'
    if WX_SHENG.get(yao_wx) == gong_wx: return '父母'  # 爻生宫
    if WX_SHENG.get(gong_wx) == yao_wx: return '子孙'  # 宫生爻
    if WX_KE.get(yao_wx) == gong_wx: return '官鬼'     # 爻克宫
    if WX_KE.get(gong_wx) == yao_wx: return '妻财'     # 宫克爻
    return '无关'


def get_hour_zhi(hour):
    """24小时制 → 时辰地支"""
    hour_map = {
        23:1, 0:1, 1:2, 2:2, 3:3, 4:3, 5:4, 6:4,
        7:5, 8:5, 9:6, 10:6, 11:7, 12:7, 13:8, 14:8,
        15:9, 16:9, 17:10, 18:10, 19:11, 20:11, 21:12, 22:12,
    }
    return hour_map.get(hour, 12)


# 八卦二进制表示 (用于变卦计算)
TRIGRAM_BITS = {
    '乾': 0b111, '兑': 0b110, '离': 0b101, '震': 0b100,
    '巽': 0b011, '坎': 0b010, '艮': 0b001, '坤': 0b000,
}
BITS_TO_BG = {v: k for k, v in TRIGRAM_BITS.items()}


# ============================
# V141 主模型类
# ============================

class DltV141:
    """
    V141 — 爻位定数·历史推演模型

    核心变革（相对于V140/V139的评分排名模式）：
    - 六亲定数：每爻的六亲直接决定选号数量和选号范围
    - 历史推演：30期历史数据辅助评分排序
    - 5注轮换：世爻核心共享 + 滑动窗口轮换

    六亲定数规则：
      妻财(2) 官鬼(1) 父母(1) 子孙(1) 兄弟(0) 无关(0)
      加成：动爻+1, 世爻+1, 应爻+1
    """

    def __init__(self, ws=25):
        self.ws = ws
        self.draws = []
        self._debug = False

    def load(self, draws):
        """加载历史开奖数据"""
        self.draws = list(draws)

    # ==================================================================
    # 模块一：时空起卦 (与V140相同)
    # ==================================================================

    def qigua_spacetime(self, year, month, day, hour=21):
        """
        时空起卦：用年月日时起卦

        上卦 = (年 + 月 + 日) mod 8，余0取8
        下卦 = (年 + 月 + 日 + 时支) mod 8，余0取8
        动爻 = (年 + 月 + 日 + 时支) mod 6，余0取6
        """
        hz = get_hour_zhi(hour)

        up_val = (year + month + day) % 8
        up = up_val if up_val != 0 else 8

        lo_val = (year + month + day + hz) % 8
        lo = lo_val if lo_val != 0 else 8

        dong_val = (year + month + day + hz) % 6
        dong = dong_val if dong_val != 0 else 6

        u_bg, l_bg = BAGUA[up], BAGUA[lo]
        hex_name = HEX_NAMES.get((u_bg, l_bg), f'{u_bg}{l_bg}')

        # 体用判定
        ti, yong = (u_bg, l_bg) if dong <= 3 else (l_bg, u_bg)
        ti_wx = BAGUA_WX[ti]
        yong_wx = BAGUA_WX[yong]

        # 体用关系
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

        # 宫卦五行
        gong_wx = BAGUA_WX[u_bg]

        # 六爻的五行分布
        yao_wxs = {
            1: BAGUA_WX[l_bg], 2: BAGUA_WX[l_bg],
            3: BAGUA_WX[u_bg], 4: BAGUA_WX[u_bg],
            5: BAGUA_WX[u_bg], 6: BAGUA_WX[u_bg],
        }

        # 六亲计算
        liuqin_yao = {}
        for i in range(1, 7):
            liuqin_yao[i] = get_liuqin(gong_wx, yao_wxs[i])

        cai_yao = [i for i, lq in liuqin_yao.items() if lq == '妻财']
        cai_wx = WX_KE.get(gong_wx, '')

        return {
            'upper': u_bg, 'lower': l_bg, 'hexagram': hex_name,
            'dong_yao': dong,
            'ti': ti, 'yong': yong, 'ti_wx': ti_wx, 'yong_wx': yong_wx,
            'gong': u_bg, 'gong_wx': gong_wx, 'relation': rel,
            'liuqin_yao': liuqin_yao, 'cai_yao': cai_yao, 'cai_wx': cai_wx,
            'yao_wxs': yao_wxs,
            '_hour_zhi': hz, '_up_val': up, '_lo_val': lo, '_dong_val': dong,
        }

    # ==================================================================
    # 模块二：世应定位 (与V140相同)
    # ==================================================================

    def get_shi_ying(self, upper_bg, lower_bg, dong_yao):
        """
        确定世爻和应爻位置

        八纯卦：世在六爻，应在三爻
        其他卦：世在动爻位，应对称位
        """
        if upper_bg == lower_bg:
            shi = 6
            ying = 3
        else:
            shi = dong_yao
            ying = SHI_YING_MAP[shi]
        return shi, ying

    # ==================================================================
    # 模块三：变卦生成 (与V140相同)
    # ==================================================================

    def get_changed_hexagram(self, upper_bg, lower_bg, dong_yao):
        """
        动爻变化生成变卦

        动爻位置阴阳互换，重新组合上下卦
        """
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

        return {
            'changed_upper': new_upper,
            'changed_lower': new_lower,
            'changed_hexagram': changed_hex,
            'ti': ti,
            'yong': yong,
            'ti_wx': BAGUA_WX[ti],
            'yong_wx': BAGUA_WX[yong],
        }

    # ==================================================================
    # 模块四：六亲定数评分 (V141核心)
    # ==================================================================
    # 取代V140的score_by_yao_weights
    # 核心变化：
    #   1. 六亲决定选号数量（妻财2, 官鬼1, 父母1, 子孙1, 兄弟0）
    #   2. 世爻/应爻/动爻额外+1
    #   3. 30期历史数据辅助评分排序
    # ==================================================================

    def score_by_liuqin_position(self, gua, shi, ying, gz, window):
        """
        V141核心：六亲定数 - 每个爻位的六亲决定选号数量和评分

        参数：
          gua: 本卦信息
          shi: 世爻位置
          ying: 应爻位置
          gz: 干支信息
          window: 历史窗口数据

        返回：
          yao_picks: dict, {爻位: {
              'count': 要选的数量,
              'candidates': [(score, num), ...] 评分排序列表,
              'liuqin': 六亲名称,
          }}
        """
        # 1. 从window获取最近30期历史数据
        hist_window = window[-30:] if len(window) > 30 else window

        # 2. 统计每个号码的历史出现频率
        freq = Counter()
        for _, _, f, _ in hist_window:
            freq.update(f)

        # 3. 统计遗漏值（距离上次出现经过了多少期）
        miss = [len(window)] * 35
        for i, (_, _, f, _) in enumerate(reversed(window)):
            for x in f:
                miss[x - 1] = min(miss[x - 1], i)

        # 4. 热号趋势（最近10期，每期权重递减）
        hot_trend = Counter()
        n_recent = min(10, len(window))
        for i, (_, _, f, _) in enumerate(reversed(window[-n_recent:])):
            w = 1.0 - i * 0.1  # 最近期权重最高，递减
            for x in f:
                hot_trend[x] += w

        # 5. 对每个爻位，根据六亲决定选号数量和评分
        yao_picks = {}
        for yao in range(1, 7):
            liuqin = gua['liuqin_yao'].get(yao, '无关')
            yao_range = list(YAO_RANGES[yao])

            # 六亲决定选号数量
            pick_count = LIUQIN_PICK_COUNT.get(liuqin, 0)

            # 加成规则
            if yao == shi:
                pick_count += 1  # 世爻加成：自身核心
            if yao == ying:
                pick_count += 1  # 应爻加成：对方呼应
            if yao == gua['dong_yao']:
                pick_count += 1  # 动爻加成：变化核心

            if pick_count <= 0:
                yao_picks[yao] = {'count': 0, 'candidates': [], 'liuqin': liuqin}
                continue

            # 对范围内的号码评分
            candidates = []
            for num in yao_range:
                # 六亲基础分 (占50%)
                base = LIUQIN_WEIGHT.get(liuqin, 0)
                base_score = base * 0.5

                # 历史频率分 (占25%)
                max_freq = max(freq.values()) or 1
                freq_score = freq.get(num, 0) / max_freq * 0.25

                # 热号趋势分 (占15%)
                max_trend = max(hot_trend.values()) or 1
                trend_score = hot_trend.get(num, 0) / max_trend * 0.15

                # 遗漏反弹分 (占10%) — 遗漏越大越可能反弹
                miss_val = miss[num - 1]
                miss_score = min(miss_val / 20, 1.0) * 0.10

                # 总评分
                score = base_score + freq_score + trend_score + miss_score
                candidates.append((score, num))

            candidates.sort(key=lambda x: -x[0])
            yao_picks[yao] = {
                'count': min(pick_count, len(candidates)),
                'candidates': candidates,
                'liuqin': liuqin,
            }

        return yao_picks

    # ==================================================================
    # 模块五：用神分析 (与V140相同)
    # ==================================================================

    def analyze_yongshen(self, gua, gz):
        """
        分析用神（妻财）旺衰，用于后区五行评分
        """
        cai_wx = gua['cai_wx']
        if not cai_wx:
            return {'cai_wx': '', 'wang_shuai': 0.0, 'level': '平'}
        mon = gz['lm'] % 12 or 12
        wx_state = MONTH_WX_STATE.get(mon, {}).get(cai_wx, '休')
        yue_v = WX_STATE_VAL.get(wx_state, 0.0)
        dg = gz['dg']
        dg_wx = {1:'木',2:'木',3:'火',4:'火',5:'土',6:'土',7:'金',8:'金',9:'水',10:'水'}.get(dg, '')
        ri_v = 0.0
        if dg_wx:
            if WX_SHENG.get(dg_wx) == cai_wx:
                ri_v = 0.15
            elif WX_KE.get(dg_wx) == cai_wx:
                ri_v = -0.10
            elif WX_KE.get(cai_wx) == dg_wx:
                ri_v = 0.08
        yg = gz['yg']
        yg_wx = {1:'木',2:'木',3:'火',4:'火',5:'土',6:'土',7:'金',8:'金',9:'水',10:'水'}.get(yg, '')
        nian_v = 0.0
        if yg_wx:
            if WX_SHENG.get(yg_wx) == cai_wx:
                nian_v = 0.10
            elif WX_KE.get(yg_wx) == cai_wx:
                nian_v = -0.08
        dong_v = 0.0
        dong_lq = gua['liuqin_yao'].get(gua['dong_yao'], '')
        if dong_lq == '妻财':
            dong_v = 0.20
        elif dong_lq == '子孙':
            dong_v = 0.15
        elif dong_lq == '兄弟':
            dong_v = -0.15
        elif dong_lq == '官鬼':
            dong_v = -0.10
        last_all = gua.get('last_front', []) + gua.get('last_back', [])
        last_wx_count = Counter()
        for n in last_all:
            w = wx_of(n, back=(n > 35))
            if w:
                last_wx_count[w] += 1
        cai_ratio = last_wx_count.get(cai_wx, 0) / len(last_all) if last_all else 0
        energy_v = cai_ratio * 0.3
        total = yue_v + ri_v + nian_v + dong_v + energy_v
        if total >= 0.30:
            level = '极旺'
        elif total >= 0.15:
            level = '旺'
        elif total >= 0.0:
            level = '平'
        elif total >= -0.15:
            level = '衰'
        else:
            level = '极衰'
        return {'cai_wx': cai_wx, 'wang_shuai': round(total, 3), 'level': level}

    # ==================================================================
    # 模块六：5注生成 (V141全新)
    # ==================================================================
    # 取代V140的gen_tickets
    # 核心变化：
    #   1. 从六亲定数选定的爻位中收集号码
    #   2. 每个爻位取pick_count个号码
    #   3. 5注通过滑动窗口轮换
    # ==================================================================

    def gen_v141_tickets(self, yao_picks, gua, shi, ying, changed, window, ys, gz):
        """
        V141 5注生成：从六亲选定的爻位中，按评分轮换

        策略：
          1. 从所有选定爻位中收集号码
          2. 每个爻位取pick_count个号码
          3. 5注通过"滑动窗口"轮换

        参数：
          yao_picks: score_by_liuqin_position的返回结果
          gua: 本卦信息
          shi: 世爻位置
          ying: 应爻位置
          changed: 变卦信息
          window: 历史窗口数据
          ys: 用神分析结果
          gz: 干支信息

        返回：
          (tickets, core_pool)
        """
        # 1. 收集所有需要选号的爻位及其候选号码
        all_picks = {}  # yao -> [scored_nums] 评分排序的号码列表
        for yao in range(1, 7):
            info = yao_picks.get(yao, {'count': 0, 'candidates': []})
            if info['count'] <= 0:
                continue
            # 取评分最高的count个号码
            top_nums = [n for _, n in info['candidates'][:info['count']]]
            all_picks[yao] = top_nums

        # 2. 收集核心号码（世爻范围）
        shi_pick = all_picks.get(shi, [])
        core_nums = shi_pick[:3]  # 取世爻前3个作为核心号码

        # 3. 收集所有其他号码（非世爻来源）
        other_nums = []
        for yao, nums in all_picks.items():
            if yao != shi:
                for n in nums:
                    if n not in core_nums:
                        other_nums.append(n)

        # 4. 生成5注
        tickets = []
        dong_yao = gua['dong_yao']
        for i in range(5):
            combo = list(core_nums)  # 核心号码共享

            # 从其他号码中取需要的数量
            need = 5 - len(combo)
            if need > 0:
                features = []
                if other_nums:
                    # 滑动窗口：每注偏移i个位置
                    used = set(core_nums)
                    for j in range(need):
                        idx = (i + j * 2) % len(other_nums)
                        n = other_nums[idx]
                        if n not in used:
                            features.append(n)
                            used.add(n)
                            combo.append(n)

                # 如果不够，从所有picks中补充
                while len(combo) < 5:
                    from itertools import chain
                    all_available = list(chain.from_iterable(all_picks.values()))
                    for n in all_available:
                        if n not in combo:
                            combo.append(n)
                            break
                    else:
                        # 实在不够，从整个池子补
                        for n in range(1, 36):
                            if n not in combo:
                                combo.append(n)
                                break

            combo = sorted(combo[:5])

            # 后区：使用V133的五行评分（5个不同配对）
            back_pairs = self._select_5_back_pairs(core_nums, gua, ys, gz, window)
            back_pair = back_pairs[i % len(back_pairs)]

            tickets.append({
                'front': combo,
                'back': back_pair,
                'strategy': f'V141爻位定数-注{i+1}',
                'core_nums': list(core_nums),
                'feature_nums': [n for n in combo if n not in core_nums],
            })

        return tickets, list(core_nums)

    # ==================================================================
    # 模块七：后区号码选择 (与V140相同)
    # ==================================================================

    def _get_back_from_changed(self, changed, gua, window):
        """变卦体用五行 → 后区号码"""
        ti_wx = changed['ti_wx']
        yong_wx = changed['yong_wx']

        ti_nums = WX_B.get(ti_wx, [])
        yong_nums = WX_B.get(yong_wx, [])

        bfreq = Counter()
        for _, _, _, b in window:
            bfreq.update(b)

        def pick_best(nums, freq):
            if not nums:
                return 1
            return max(nums, key=lambda x: freq.get(x, 0))

        def pick_second_best(nums, freq, exclude):
            available = [n for n in nums if n != exclude]
            if not available:
                return exclude % 12 + 1
            return max(available, key=lambda x: freq.get(x, 0))

        b1 = pick_best(ti_nums, bfreq)

        if ti_wx != yong_wx:
            b2 = pick_best(yong_nums, bfreq)
        else:
            b2 = pick_second_best(ti_nums, bfreq, b1)

        if b1 > b2:
            b1, b2 = b2, b1

        if b1 == b2:
            b2 = b2 % 12 + 1
            if b1 > b2:
                b1, b2 = b2, b1

        return [b1, b2]

    def _select_5_back_pairs(self, front_core, gua, ys, gz, window):
        """
        选择5个不同的后区配对（覆盖10个不同号码）

        评分维度：
          1. 用神五行（妻财）评分
          2. 前区缺少的五行加分
          3. 体卦五行加分
          4. 历史频率+热度+遗漏
          5. 配对五行相生加分
        """
        n = len(window)
        cai_wx = ys['cai_wx']
        ti_wx = gua['ti_wx']
        level = ys['level']

        front_wxs = [wx_of(n) for n in front_core if wx_of(n)]
        front_wx_count = Counter(front_wxs)
        missing_wxs = [w for w in ALL_WX if front_wx_count.get(w, 0) == 0]

        bfreq = Counter()
        for _, _, _, b in window:
            bfreq.update(b)
        brec = [0.0] * 12
        for i, (_, _, _, b) in enumerate(window):
            w = 0.5 + 0.5 * (i + 1) / n
            for x in b:
                brec[x - 1] += w
        brm = max(brec) or 1
        bmiss = [n] * 12
        for i, (_, _, _, b) in enumerate(reversed(window)):
            for x in b:
                bmiss[x - 1] = min(bmiss[x - 1], i)

        b_scores = [0.0] * 12
        for num in range(1, 13):
            nw = wx_of(num, back=True)
            if not nw:
                continue
            score = 0.0
            if cai_wx and nw == cai_wx:
                if level == '极旺':
                    score += 0.40
                elif level == '旺':
                    score += 0.30
                else:
                    score += 0.20
            if nw in missing_wxs:
                score += 0.20
            if nw == ti_wx:
                score += 0.10
            mf = max(bfreq.values()) or 1
            score += 0.03 * (bfreq.get(num, 0) / mf) + 0.02 * (brec[num - 1] / brm) + 0.01 * math.exp(-bmiss[num - 1] / 10)
            b_scores[num - 1] = score

        pair_scores = []
        for pair in ALL_BACK_PAIRS:
            b1, b2 = pair
            w1 = wx_of(b1, back=True)
            w2 = wx_of(b2, back=True)
            sc = b_scores[b1 - 1] + b_scores[b2 - 1]
            if w1 and w2 and w1 != w2:
                sc += 0.10
                if WX_SHENG.get(w1) == w2 or WX_SHENG.get(w2) == w1:
                    sc += 0.05
            for b in [b1, b2]:
                if wx_of(b, back=True) in missing_wxs:
                    sc += 0.12
            pair_scores.append((sc, pair))

        pair_scores.sort(key=lambda x: -x[0])

        selected = []
        used_nums = set()

        for sc, pair in pair_scores:
            if len(selected) >= 5:
                break
            b1, b2 = pair
            if b1 not in used_nums or b2 not in used_nums or len(selected) < 2:
                selected.append((sc, list(pair)))
                used_nums.add(b1)
                used_nums.add(b2)

        if len(selected) < 5:
            for sc, pair in pair_scores:
                if len(selected) >= 5:
                    break
                if list(pair) not in [s[1] for s in selected]:
                    selected.append((sc, list(pair)))

        return [s[1] for s in selected[:5]]

    # ==================================================================
    # 辅助：干支计算 (与V140相同)
    # ==================================================================

    def _get_gz(self, y, m, d):
        """获取年月日干支"""
        import sxtwl
        lunar = sxtwl.fromSolar(y, m, d)
        ygz = lunar.getYearGZ()
        mgz = lunar.getMonthGZ()
        dgz = lunar.getDayGZ()
        return {
            'yg': ygz.tg + 1, 'yz': ygz.dz + 1,
            'mg': mgz.tg + 1, 'mz': mgz.dz + 1,
            'dg': dgz.tg + 1, 'dz': dgz.dz + 1,
            'lm': lunar.getLunarMonth(),
            'ld': lunar.getLunarDay(),
            'h': 12,
        }

    # ==================================================================
    # 主预测方法 (V141版本)
    # ==================================================================

    def predict(self, window, date, period, hour=21):
        """
        V141 主预测

        流程：
          1. 时空起卦 (年月日时 → 本卦)
          2. 世应定位 (本卦 → 世爻/应爻)
          3. 变卦生成 (动爻 → 变卦)
          4. 六亲定数评分 (V141核心：六亲决定选号数量和范围)
          5. 用神分析 (妻财旺衰 → 后区评分)
          6. 5注生成 (六亲定数轮换)
        """
        year, month, day = date

        # 1. 时空起卦
        gua = self.qigua_spacetime(year, month, day, hour)

        # 2. 世应定位
        shi, ying = self.get_shi_ying(gua['upper'], gua['lower'], gua['dong_yao'])

        # 3. 变卦生成
        changed = self.get_changed_hexagram(gua['upper'], gua['lower'], gua['dong_yao'])

        # 4. V141核心：六亲定数评分
        gz = self._get_gz(year, month, day)
        yao_picks = self.score_by_liuqin_position(gua, shi, ying, gz, window)

        # 5. 用神分析（用于后区五行评分）
        last_period = window[-1]
        gua['last_front'] = last_period[2]
        gua['last_back'] = last_period[3]
        ys = self.analyze_yongshen(gua, gz)

        # 6. 5注生成（V141六亲定数轮换）
        tickets, core_pool = self.gen_v141_tickets(
            yao_picks, gua, shi, ying, changed, window, ys, gz
        )

        return {
            'period': period,
            'date': list(date),
            # 本卦信息
            'hexagram': gua['hexagram'],
            'upper': gua['upper'],
            'lower': gua['lower'],
            'dong_yao': gua['dong_yao'],
            'gong_wx': gua['gong_wx'],
            'relation': gua['relation'],
            # 六亲信息
            'liuqin_yao': gua['liuqin_yao'],
            'cai_yao': gua['cai_yao'],
            'cai_wx': gua['cai_wx'],
            # 世应信息
            'shi_yao': shi,
            'ying_yao': ying,
            'shi_liuqin': gua['liuqin_yao'].get(shi, ''),
            'ying_liuqin': gua['liuqin_yao'].get(ying, ''),
            # 变卦信息
            'changed_hexagram': changed['changed_hexagram'],
            'changed_upper': changed['changed_upper'],
            'changed_lower': changed['changed_lower'],
            'changed_ti_wx': changed['ti_wx'],
            'changed_yong_wx': changed['yong_wx'],
            # 用神信息
            'yongshen_level': ys['level'],
            'yongshen_wangshuai': ys['wang_shuai'],
            'yongshen_cai_wx': ys['cai_wx'],
            # V141新字段：六亲定数详细信息
            'yao_picks': yao_picks,
            # 预测结果
            'core_pool': core_pool,
            'tickets': tickets,
        }

    # ==================================================================
    # 回测框架 (继承V140的回测逻辑，增加yao_picks)
    # ==================================================================

    def backtest(self):
        """
        V141 回测

        与V140回测框架兼容，但预测逻辑完全基于V141的六亲定数模型。
        新增：
          - yao_picks字段：每爻的选号信息
          - 每个爻位的六亲统计
        """
        ws = self.ws
        n = len(self.draws)

        tfh = 0
        tbh = 0
        tt = 0
        pc = Counter()
        tpc = Counter()
        fhd = Counter()
        bhd = Counter()
        all_r = []

        prize_n = {
            1: '一等奖', 2: '二等奖', 3: '三等奖', 4: '四等奖',
            5: '五等奖', 6: '六等奖', 7: '七等奖', 8: '八等奖', 9: '九等奖',
        }

        front3plus_back2 = 0
        front3plus_total = 0
        front4plus_total = 0

        # 六亲统计
        shi_liuqin_stats = Counter()
        ying_liuqin_stats = Counter()
        # V141新增：每个爻位的六亲分布统计
        yao_liuqin_stats = {i: Counter() for i in range(1, 7)}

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

            # 统计六亲
            shi_liuqin_stats[pred['shi_liuqin']] += 1
            ying_liuqin_stats[pred['ying_liuqin']] += 1

            # V141新增：统计每个爻位的六亲
            if 'yao_picks' in pred:
                for yao in range(1, 7):
                    yp = pred['yao_picks'].get(yao, {})
                    lq = yp.get('liuqin', '无关')
                    yao_liuqin_stats[yao][lq] += 1

            # 评估每注
            bf = 0
            bb = 0
            bpl = 0
            bpr = '无奖'
            pfh = 0
            pbh = 0
            period_has_3plus = False
            period_has_back2 = False
            tr = []

            for ti_idx, ticket in enumerate(pred['tickets']):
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
                if nf >= 4:
                    front4plus_total += 1

                # 奖项判定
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
                elif (nf == 3 and nb == 0) or (nf == 1 and nb == 2) or \
                     (nf == 2 and nb == 1) or (nf == 0 and nb == 2):
                    pl = 9
                    pn = '九等奖'

                if pl > 0:
                    pc[pl] += 1
                    tpc[pl] += 1
                if pl < bpl or bpl == 0:
                    bpl = pl
                    bpr = pn

                tr.append({
                    'ticket_idx': ti_idx + 1,
                    'front_pred': pf,
                    'back_pred': pb,
                    'front_match': fm,
                    'back_match': bm,
                    'front_hits': nf,
                    'back_hits': nb,
                    'prize': pn,
                    'prize_level': pl,
                    'strategy': ticket['strategy'],
                    'core_nums': ticket.get('core_nums', []),
                    'feature_nums': ticket.get('feature_nums', []),
                })

            if period_has_3plus and period_has_back2:
                front3plus_back2 += 1

            all_r.append({
                'period': per,
                'date': list(date),
                'hexagram': pred['hexagram'],
                'dong_yao': pred['dong_yao'],
                'gong_wx': pred['gong_wx'],
                'relation': pred['relation'],
                'shi_yao': pred['shi_yao'],
                'ying_yao': pred['ying_yao'],
                'shi_liuqin': pred['shi_liuqin'],
                'ying_liuqin': pred['ying_liuqin'],
                'changed_hexagram': pred['changed_hexagram'],
                'changed_ti_wx': pred['changed_ti_wx'],
                'changed_yong_wx': pred['changed_yong_wx'],
                # V141新增：六亲爻位信息
                'liuqin_yao': pred['liuqin_yao'],
                'yao_picks': pred.get('yao_picks', {}),
                'yongshen_level': pred['yongshen_level'],
                'yongshen_wangshuai': pred['yongshen_wangshuai'],
                'yongshen_cai_wx': pred['yongshen_cai_wx'],
                'core_pool': pred['core_pool'],
                'actual_front': af,
                'actual_back': ab,
                'tickets': tr,
                'period_front_hits': pfh,
                'period_back_hits': pbh,
                'best_front': bf,
                'best_back': bb,
                'best_prize': bpr,
                'best_prize_level': bpl,
            })

            print(f"前区={pfh}/25 最佳前区={bf} 最佳后区={bb} "
                  f"最佳奖项={bpr} 卦={pred['hexagram']}→{pred['changed_hexagram']} "
                  f"世={pred['shi_liuqin']} 应={pred['ying_liuqin']} "
                  f"用神={pred['yongshen_level']}")

        np_ = len(all_r)
        best_periods = [r for r in all_r if r['best_prize_level'] > 0]
        best_name = '无'
        best_per = ''
        if best_periods:
            best = max(best_periods, key=lambda x: -x['best_prize_level'])
            best_name = best['best_prize']
            best_per = best['period']

        # 汇总
        sm = {
            'total_periods': np_,
            'total_tickets': tt,
            'total_hits': tfh + tbh,
            'avg_hits_per_period': round((tfh + tbh) / np_, 2),
            'avg_front_hits_per_period': round(tfh / np_, 2),
            'avg_back_hits_per_period': round(tbh / np_, 2),
            'hit_rate': round((tfh + tbh) / (tt * 7) * 100, 2),
            'prize_counts': {str(k): v for k, v in sorted(pc.items())},
            'prize_rate': round(
                len([r for r in all_r if r['best_prize_level'] > 0]) / np_ * 100, 2
            ),
            'no_prize_periods': len([r for r in all_r if r['best_prize_level'] == 0]),
            'no_prize_rate': round(
                len([r for r in all_r if r['best_prize_level'] == 0]) / np_ * 100, 2
            ),
            'total_prize_tickets': sum(tpc.values()),
            'ticket_prize_distribution': {str(k): v for k, v in sorted(tpc.items())},
            'front_hit_distribution': {str(k): v for k, v in sorted(fhd.items())},
            'back_hit_distribution': {str(k): v for k, v in sorted(bhd.items())},
            'front3plus_tickets': front3plus_total,
            'front4plus_tickets': front4plus_total,
            'back2_tickets': bhd.get(2, 0),
            'front3plus_back2_periods': front3plus_back2,
            # 六亲统计
            'shi_liuqin_stats': dict(shi_liuqin_stats),
            'ying_liuqin_stats': dict(ying_liuqin_stats),
            # V141新增：每个爻位的六亲分布
            'yao_liuqin_stats': {str(k): dict(v) for k, v in yao_liuqin_stats.items()},
        }

        print("\n" + "=" * 70)
        print("V141 回测结果汇总 — 爻位定数·历史推演模型")
        print("=" * 70)
        print(f"总期数: {np_}")
        print(f"平均前区命中/期: {sm['avg_front_hits_per_period']}")
        print(f"平均后区命中/期: {sm['avg_back_hits_per_period']}")
        print(f"前区3+命中注数: {sm['front3plus_tickets']}")
        print(f"前区4+命中注数: {sm['front4plus_tickets']}")
        print(f"后区2命中注数: {sm['back2_tickets']}")
        print(f"前区3+后区2同时出现: {front3plus_back2}期")
        print("奖项分布:")
        for lv in sorted(pc.keys()):
            print(f"  {prize_n.get(lv, f'{lv}等奖')}: {pc[lv]}次")
        if pc.get(3) or pc.get(4):
            print(f"★★★ 三四等奖及以上: {pc.get(3, 0) + pc.get(4, 0)}次 ★★★")
        print(f"最佳期: {best_per} - {best_name}")
        print(f"无奖率: {sm['no_prize_rate']}%")
        print("\n六亲分布统计:")
        print(f"  世爻: {dict(shi_liuqin_stats)}")
        print(f"  应爻: {dict(ying_liuqin_stats)}")
        print("\n各爻位六亲分布:")
        for yao in range(1, 7):
            print(f"  爻{yao}: {dict(yao_liuqin_stats[yao])}")

        return {'summary': sm, 'results': all_r}


# ============================
# 入口
# ============================

if __name__ == '__main__':
    import sxtwl

    with open('/workspace/all_draws_extracted.json') as f:
        data = json.load(f)

    draws = [(d['period'], tuple(d['date']), d['front'], d['back']) for d in data]
    print(f"加载 {len(draws)} 期数据")

    p = DltV141(ws=25)
    p.load(draws)

    print("\n=== V141 回测开始 ===")
    print("V141 = 爻位定数·历史推演模型")
    print("核心：六亲定数（妻财2/官鬼1/父母1/子孙1/兄弟0）+ 世应动加成 + 30期历史推演")
    print("=" * 70)

    r = p.backtest()

    with open('/workspace/batch_v141_results.json', 'w', encoding='utf-8') as f:
        json.dump(r, f, ensure_ascii=False, indent=2)

    s = r['summary']
    print("\n" + "=" * 70)
    print("V141 关键指标")
    print("=" * 70)
    print(f"平均前区命中/期: {s['avg_front_hits_per_period']}")
    print(f"平均后区命中/期: {s['avg_back_hits_per_period']}")
    print(f"前区3+命中注数: {s['front3plus_tickets']}")
    print(f"前区4+命中注数: {s['front4plus_tickets']}")
    print(f"后区2命中注数: {s['back2_tickets']}")
    print(f"前区3+后区2同时出现期数: {s['front3plus_back2_periods']}")
    print(f"三四等奖及以上: {sum(v for k, v in s['prize_counts'].items() if int(k) <= 4)}次")
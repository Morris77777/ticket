#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V140 — 时空起卦+六爻映射前区 + 五行后区评分
=====================================================

V140 = V139的时空起卦+六爻映射前区 + V133的五行后区评分

================================================================================
【核心变革 - 五大突破】
================================================================================

1. 时空起卦（取代上期号码起卦）
   ──────────────────────────────
   V132/V133 用上期号码起卦，本质是"用结果推结果"，无法跳出历史数据。
   V139 用开奖日期（年、月、日、时）起卦，根植于开奖时刻的时空能量场。
   
   起卦公式：
     上卦 = (年 + 月 + 日) mod 8，余0取8
     下卦 = (年 + 月 + 日 + 时支) mod 8，余0取8
     动爻 = (年 + 月 + 日 + 时支) mod 6，余0取6
   
   时支转换：21:00（大乐透开奖时间）→ 亥时(12)
   这是六爻预测学的正宗起卦法（梅花易数年月日时法）。

2. 六爻直接映射（取代五行分组）
   ──────────────────────────────
   V133 用五行分组（金木水火土）来划分号码，但五行与六爻是两套体系。
   V139 让六爻的每一爻直接对应前区号码范围，实现"爻即是号"：
   
     初爻（1爻）→ 1-6    （地之始）
     二爻（2爻）→ 7-12   （地上）
     三爻（3爻）→ 13-18  （人位）
     四爻（4爻）→ 19-24  （人上）
     五爻（5爻）→ 25-30  （天上）
     上爻（6爻）→ 31-35  （天之极）
   
   每爻6个号码（上爻5个），均匀分布，符合"六爻分六段"的易理。

3. 六亲权重（取代用神旺衰调制）
   ──────────────────────────────
   V133 用"用神旺衰"单一维度调制，过于依赖妻财五行。
   V139 用"六亲权重"全方位评估每爻的价值：
   
     妻财（财富）→ 权重 1.0  ← 最高
     官鬼（机遇）→ 权重 0.8
     父母（保护）→ 权重 0.6
     子孙（产出）→ 权重 0.5
     兄弟（竞争）→ 权重 0.3  ← 最低
   
   每爻的六亲关系由宫卦五行与爻位五行的生克决定。

4. 世应核心（取代核心重叠策略）
   ──────────────────────────────
   V133 的"核心重叠"是纯统计方法（选评分最高的号码作为核心）。
   V139 的"世应核心"是易学方法：
   
     世爻（Shi Yao）→ 核心池 ← 代表"我"，是卦象的中心
     应爻（Ying Yao）→ 特征池 ← 代表"对方"，是卦象的呼应
   
   世应定位规则：
     八纯卦（上下相同）：世在六爻，应在三爻
     其他卦：世在动爻位，应对称位（1↔4, 2↔5, 3↔6）
   
   5注共享世爻核心号码，通过应爻特征轮换增加覆盖。

5. 变卦统一（取代独立后区模型）
   ──────────────────────────────
   V133 的前后区相对独立（后区靠五行配对评分）。
   V139 的前后区来自同一个卦象分析：
   
     本卦（原始卦）→ 六爻分析 → 前区号码
     动爻变化 → 变卦（新卦）→ 变卦体用五行 → 后区号码
   
   变卦生成：
     动爻位置阴阳互换（阴变阳、阳变阴）
     重新组合上下卦
   
   后区映射：
     变卦体卦五行 → 后区第一位
     变卦用卦五行 → 后区第二位
   
   这实现了"体用同源"——前后区同源、本变卦同源。

================================================================================
【完整预测流程】
================================================================================

开奖日期(y,m,d) → 时空起卦 → 本卦(六爻+六亲+世应)
                              ↓
                         动爻变化 → 变卦(体用五行)
                              ↓
                    ┌─── 世爻核心池(前区3个) ──┐
                    │   应爻特征池(前区2个×5注) │
                    │   变卦体用五行(后区)      │
                    └─── 5注完整预测 ──────────┘

================================================================================
"""

import json, math, sys, random
from collections import Counter

# ============================
# 常量定义 (与V133共享)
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
# V139 核心：六爻直接映射
# ============================
# 每一爻直接对应前区号码范围
# 初爻(1) → 1-6, 二爻(2) → 7-12, 三爻(3) → 13-18,
# 四爻(4) → 19-24, 五爻(5) → 25-30, 上爻(6) → 31-35

YAO_RANGES = {
    1: range(1, 7),    # 初爻: 1-6   (6个号码)
    2: range(7, 13),   # 二爻: 7-12  (6个号码)
    3: range(13, 19),  # 三爻: 13-18 (6个号码)
    4: range(19, 25),  # 四爻: 19-24 (6个号码)
    5: range(25, 30),  # 五爻: 25-30 (6个号码)
    6: range(30, 36),  # 上爻: 31-35 (5个号码)
}

# 六亲权重 (妻财最高)
LIUQIN_WEIGHT = {
    '妻财': 1.0,   # 财富 → 最高
    '官鬼': 0.8,   # 机遇
    '父母': 0.6,   # 保护
    '子孙': 0.5,   # 产出
    '兄弟': 0.3,   # 竞争 → 最低
    '无关': 0.0,
}

# 世应对称表 (世爻 → 应爻)
SHI_YING_MAP = {1: 4, 2: 5, 3: 6, 4: 1, 5: 2, 6: 3}

# 64卦名称 (同V133)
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
# 工具函数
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
    
    规则：
      - 宫卦五行 == 爻位五行 → 兄弟
      - 爻位五行生宫卦五行 → 父母 (爻位是父母, 生宫)
      - 宫卦五行生爻位五行 → 子孙 (宫是父母, 生爻)
      - 爻位五行克宫卦五行 → 官鬼 (爻位是官, 克宫)
      - 宫卦五行克爻位五行 → 妻财 (宫是官, 克爻)
    """
    if not gong_wx or not yao_wx: return '无关'
    if gong_wx == yao_wx: return '兄弟'
    if WX_SHENG.get(yao_wx) == gong_wx: return '父母'  # 爻生宫
    if WX_SHENG.get(gong_wx) == yao_wx: return '子孙'  # 宫生爻
    if WX_KE.get(yao_wx) == gong_wx: return '官鬼'     # 爻克宫
    if WX_KE.get(gong_wx) == yao_wx: return '妻财'     # 宫克爻
    return '无关'


def get_hour_zhi(hour):
    """
    24小时制 → 时辰地支 (用于时空起卦)
    
    子时: 23:00-00:59 → 1
    丑时: 01:00-02:59 → 2
    寅时: 03:00-04:59 → 3
    卯时: 05:00-06:59 → 4
    辰时: 07:00-08:59 → 5
    巳时: 09:00-10:59 → 6
    午时: 11:00-12:59 → 7
    未时: 13:00-14:59 → 8
    申时: 15:00-16:59 → 9
    酉时: 17:00-18:59 → 10
    戌时: 19:00-20:59 → 11
    亥时: 21:00-22:59 → 12
    """
    hour_map = {
        23:1, 0:1,       # 子
        1:2, 2:2,        # 丑
        3:3, 4:3,        # 寅
        5:4, 6:4,        # 卯
        7:5, 8:5,        # 辰
        9:6, 10:6,       # 巳
        11:7, 12:7,      # 午
        13:8, 14:8,      # 未
        15:9, 16:9,      # 申
        17:10, 18:10,    # 酉
        19:11, 20:11,    # 戌
        21:12, 22:12,    # 亥
    }
    return hour_map.get(hour, 12)  # 默认亥时


# 八卦二进制表示 (用于变卦计算)
# 乾111 兑110 离101 震100 巽011 坎010 艮001 坤000
TRIGRAM_BITS = {
    '乾': 0b111, '兑': 0b110, '离': 0b101, '震': 0b100,
    '巽': 0b011, '坎': 0b010, '艮': 0b001, '坤': 0b000,
}
BITS_TO_BG = {v: k for k, v in TRIGRAM_BITS.items()}


# ============================
# V139 主模型类
# ============================

class DltV140:
    """
    V140 — 时空起卦+六爻映射前区 + 五行后区评分
    
    V140 = V139的时空起卦+六爻映射前区 + V133的五行后区评分
    
    关键变化：
    1. 前区：V139的六爻映射（不变）
    2. 后区：V133的五行评分，5注使用5个不同后区配对
    3. 添加用神（yongshen）分析，用于后区评分
    """
    
    def __init__(self, ws=25):
        self.ws = ws          # 回测窗口大小
        self.draws = []       # 历史数据
        self._debug = False   # 调试输出
    
    def load(self, draws):
        """加载历史开奖数据"""
        self.draws = list(draws)
    
    # ==================================================================
    # 模块一：时空起卦 (取代V133的qigua方法)
    # ==================================================================
    # 核心变化：用开奖日期(年、月、日、时)起卦，不再用上期号码
    # 这是"六爻统一"的根基——前后区来自同一时空能量场
    # ==================================================================
    
    def qigua_spacetime(self, year, month, day, hour=21):
        """
        时空起卦：用年月日时起卦
        
        参数：
          year, month, day : 开奖日期
          hour             : 开奖时间（默认21:00，大乐透开奖时间）
        
        起卦规则：
          上卦 = (年 + 月 + 日) mod 8，余0取8
          下卦 = (年 + 月 + 日 + 时支) mod 8，余0取8
          动爻 = (年 + 月 + 日 + 时支) mod 6，余0取6
        
        返回：
          {
            'upper': 上卦名, 'lower': 下卦名, 'hexagram': 卦名,
            'dong_yao': 动爻位置(1-6),
            'ti': 体卦, 'yong': 用卦, 'ti_wx': 体卦五行, 'yong_wx': 用卦五行,
            'gong': 宫卦, 'gong_wx': 宫卦五行, 'relation': 体用关系,
            'liuqin_yao': {爻位: 六亲}, 'cai_yao': 妻财爻列表, 'cai_wx': 妻财五行,
          }
        """
        hz = get_hour_zhi(hour)
        
        # 上卦 = (年 + 月 + 日) % 8
        up_val = (year + month + day) % 8
        up = up_val if up_val != 0 else 8
        
        # 下卦 = (年 + 月 + 日 + 时支) % 8
        lo_val = (year + month + day + hz) % 8
        lo = lo_val if lo_val != 0 else 8
        
        # 动爻 = (年 + 月 + 日 + 时支) % 6
        dong_val = (year + month + day + hz) % 6
        dong = dong_val if dong_val != 0 else 6
        
        u_bg, l_bg = BAGUA[up], BAGUA[lo]
        hex_name = HEX_NAMES.get((u_bg, l_bg), f'{u_bg}{l_bg}')
        
        # 体用判定：动爻在下卦(1-3)则用卦为下卦，动爻在上卦(4-6)则用卦为上卦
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
        
        # 宫卦五行 (上卦为宫)
        gong_wx = BAGUA_WX[u_bg]
        
        # 六爻的五行分布 (简化: 初、二爻=下卦, 三、四、五、上爻=上卦)
        yao_wxs = {
            1: BAGUA_WX[l_bg],    # 初爻
            2: BAGUA_WX[l_bg],    # 二爻
            3: BAGUA_WX[u_bg],    # 三爻
            4: BAGUA_WX[u_bg],    # 四爻
            5: BAGUA_WX[u_bg],    # 五爻
            6: BAGUA_WX[u_bg],    # 上爻
        }
        
        # 六亲计算
        liuqin_yao = {}
        for i in range(1, 7):
            liuqin_yao[i] = get_liuqin(gong_wx, yao_wxs[i])
        
        # 妻财爻 (哪几爻是妻财)
        cai_yao = [i for i, lq in liuqin_yao.items() if lq == '妻财']
        # 妻财五行 (宫卦所克)
        cai_wx = WX_KE.get(gong_wx, '')
        
        return {
            'upper': u_bg, 'lower': l_bg, 'hexagram': hex_name,
            'dong_yao': dong,
            'ti': ti, 'yong': yong, 'ti_wx': ti_wx, 'yong_wx': yong_wx,
            'gong': u_bg, 'gong_wx': gong_wx, 'relation': rel,
            'liuqin_yao': liuqin_yao, 'cai_yao': cai_yao, 'cai_wx': cai_wx,
            'yao_wxs': yao_wxs,  # 每爻五行
            '_hour_zhi': hz, '_up_val': up, '_lo_val': lo, '_dong_val': dong,
        }
    
    # ==================================================================
    # 模块二：世应定位 (V139核心新增)
    # ==================================================================
    # 世爻 = 卦象的"我"，决定核心池
    # 应爻 = 卦象的"对方"，决定特征池
    # 这是"六爻统一"的核心——5注共享世爻核心
    # ==================================================================
    
    def get_shi_ying(self, upper_bg, lower_bg, dong_yao):
        """
        确定世爻和应爻位置
        
        规则：
          八纯卦（上下相同）：世在六爻，应在三爻
          其他卦：世在动爻位，应对称位（1↔4, 2↔5, 3↔6）
        
        返回：
          (shi, ying) 世爻位置, 应爻位置 (1-6)
        """
        if upper_bg == lower_bg:
            # 八纯卦：世在六爻，应在三爻
            shi = 6
            ying = 3
        else:
            # 其他卦：世在动爻位
            shi = dong_yao
            ying = SHI_YING_MAP[shi]
        
        return shi, ying
    
    # ==================================================================
    # 模块三：变卦生成 (V139核心新增)
    # ==================================================================
    # 动爻变化 → 变卦 → 变卦体用五行 → 后区号码
    # 实现了"体用同源"——前后区来自同一卦象体系
    # ==================================================================
    
    def get_changed_hexagram(self, upper_bg, lower_bg, dong_yao):
        """
        动爻变化生成变卦
        
        原理：
          动爻位置阴阳互换（阴爻变阳爻，阳爻变阴爻）
          重新组合上下卦
        
        八卦二进制：
          乾111 兑110 离101 震100 巽011 坎010 艮001 坤000
        
        爻位对应：
          下卦：初爻(bit 2), 二爻(bit 1), 三爻(bit 0)
          上卦：四爻(bit 2), 五爻(bit 1), 上爻(bit 0)
        
        返回：
          {
            'changed_upper': 变卦上卦,
            'changed_lower': 变卦下卦,
            'changed_hexagram': 变卦名,
            'ti': 体卦, 'yong': 用卦,
            'ti_wx': 体卦五行, 'yong_wx': 用卦五行,
          }
        """
        up_bits = TRIGRAM_BITS[upper_bg]
        lo_bits = TRIGRAM_BITS[lower_bg]
        
        if dong_yao <= 3:
            # 动爻在下卦 → 下卦变化，上卦不变
            # 初爻=bit 2, 二爻=bit 1, 三爻=bit 0
            bit_pos = 3 - dong_yao
            new_lo = lo_bits ^ (1 << bit_pos)
            new_upper = upper_bg
            new_lower = BITS_TO_BG[new_lo]
            # 动在下卦：体(不变)=上卦, 用(变)=下卦
            ti = new_upper
            yong = new_lower
        else:
            # 动爻在上卦 → 上卦变化，下卦不变
            # 四爻=bit 2, 五爻=bit 1, 上爻=bit 0
            bit_pos = 6 - dong_yao
            new_up = up_bits ^ (1 << bit_pos)
            new_upper = BITS_TO_BG[new_up]
            new_lower = lower_bg
            # 动在上卦：体(不变)=下卦, 用(变)=上卦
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
    # 模块四：六爻权重评分 (取代V133的score_numbers)
    # ==================================================================
    # 核心变化：
    #   1. 每爻的六亲关系决定基础权重
    #   2. 世爻额外加成 (核心定位)
    #   3. 应爻额外加成 (特征定位)
    #   4. 妻财爻最高权重
    # ==================================================================
    
    def score_by_yao_weights(self, gua, shi, ying, gz, window):
        """
        基于六爻权重评分前区号码
        
        评分维度：
          1. 六亲权重：妻财>官鬼>父母>子孙>兄弟
          2. 世爻加成：世爻范围额外+0.3
          3. 应爻加成：应爻范围额外+0.15
          4. 妻财爻加成：妻财爻范围额外+0.5
          5. 动爻加成：动爻范围额外+0.2
          6. 历史统计：频率+遗漏+热度 (0.05封顶)
        
        返回：
          [归一化评分列表], 长度35
        """
        n = len(window)
        dong_yao = gua['dong_yao']
        
        # ---- 维度1-5：易学评分 ----
        yao_composite_scores = {}
        for y_pos in range(1, 7):
            lq = gua['liuqin_yao'].get(y_pos, '无关')
            # 基础六亲权重
            base = LIUQIN_WEIGHT.get(lq, 0.0)
            # 世爻加成
            if y_pos == shi:
                base += 0.3
            # 应爻加成
            if y_pos == ying:
                base += 0.15
            # 妻财爻额外加成
            if lq == '妻财':
                base += 0.5
            # 动爻加成
            if y_pos == dong_yao:
                base += 0.2
            yao_composite_scores[y_pos] = base
        
        # ---- 维度6：历史统计 ----
        # 频率统计
        freq = Counter()
        for _, _, f, _ in window:
            freq.update(f)
        
        # 加权热度
        rec = [0.0] * 35
        for i, (_, _, f, _) in enumerate(window):
            w = 0.5 + 0.5 * (i + 1) / n
            for x in f:
                rec[x - 1] += w
        rm = max(rec) or 1
        
        # 遗漏值
        miss = [n] * 35
        for i, (_, _, f, _) in enumerate(reversed(window)):
            for x in f:
                miss[x - 1] = min(miss[x - 1], i)
        
        # 上期号码
        last_front = window[-1][2]
        last_all_35 = set(last_front)
        
        # ---- 综合评分 ----
        f_scores = [0.0] * 35
        
        for num in range(1, 36):
            # 找到号码所属的爻位
            y_pos = 1
            for y in range(1, 7):
                if num in YAO_RANGES[y]:
                    y_pos = y
                    break
            
            # 易学评分 (0-2.0+)
            yi_score = yao_composite_scores.get(y_pos, 0.0)
            
            # 六亲关系细化：同一爻位内，妻财爻的号码额外加分
            lq = gua['liuqin_yao'].get(y_pos, '')
            if lq == '妻财':
                yi_score += 0.3
            
            # 上期邻号加分
            for ln in last_all_35:
                if abs(num - ln) == 1:
                    yi_score += 0.05
                    break
            
            # 上期重号加分
            if num in last_all_35:
                yi_score += 0.08
            
            # 统计评分 (0-0.05)
            mf = max(freq.values()) or 1
            stat_score = 0.02 * (freq.get(num, 0) / mf) + \
                         0.02 * (rec[num - 1] / rm) + \
                         0.01 * math.exp(-miss[num - 1] / 15)
            stat_score = min(stat_score, 0.05)
            
            f_scores[num - 1] = yi_score + stat_score
        
        # 归一化
        fm = max(f_scores) or 1
        return [s / fm for s in f_scores]
    
    # ==================================================================
    # 模块五：用神分析 (从V133复制)
    # ==================================================================
    
    def analyze_yongshen(self, gua, gz):
        """
        分析用神（妻财）旺衰，用于后区五行评分
        
        评分维度：
          1. 月令旺衰：月建对妻财五行的生克状态
          2. 日辰效应：日干对妻财五行的生克
          3. 年干效应：年干对妻财五行的生克
          4. 动爻效应：动爻六亲对妻财的影响
          5. 上期能量：上期号码中妻财五行出现的频率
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
        # 动爻效应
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
        # 上期能量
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
    # 模块六：5注生成 (V139前区 + V133后区)
    # ==================================================================
    # 核心变化：
    #   1. 世爻核心池：从世爻范围选号码（所有注共享）
    #   2. 应爻特征池：从应爻范围选号码（每注轮换）
    #   3. 后区由变卦体用五行直接决定（所有注相同）
    # ==================================================================
    
    def gen_tickets(self, gua, shi, ying, changed, f_scores, window, ys, gz):
        """
        生成5注：V139前区（世爻核心+应爻特征轮换）+ V133后区（五行评分）
        
        策略：
          1. 核心池 = 世爻范围 (评分排序，取3个)
          2. 特征池 = 应爻范围 (评分排序，轮换取2个×5注)
          3. 后区 = V133五行评分，5注使用5个不同后区配对
        
        参数：
          gua: 本卦信息
          shi: 世爻位置
          ying: 应爻位置
          changed: 变卦信息
          f_scores: 前区评分列表
          window: 历史窗口数据
          ys: 用神分析结果
          gz: 干支信息
        
        返回：
          (tickets, core_pool)
        """
        # ---- 1. 世爻核心池 ----
        shi_range = list(YAO_RANGES[shi])
        shi_ranked = sorted(shi_range, key=lambda x: -f_scores[x - 1])
        
        # 核心号码：取世爻范围评分最高的3个
        core_nums = shi_ranked[:3]
        core_set = set(core_nums)
        
        # ---- 2. 应爻特征池 ----
        ying_range = list(YAO_RANGES[ying])
        ying_ranked = sorted(ying_range, key=lambda x: -f_scores[x - 1])
        
        # 从应爻范围选5组不同的2号码组合
        # 策略：确保覆盖应爻范围内不同号码
        def gen_feature_combos(pool, n_combos, combo_size=2, exclude=None):
            """从pool中生成n_combos组不同的combo_size组合"""
            if exclude is None:
                exclude = set()
            available = [x for x in pool if x not in exclude]
            
            combos = []
            used_pairs = set()
            
            # 策略1：按评分交叉配对
            for offset in range(n_combos * 2):
                if len(combos) >= n_combos:
                    break
                for i in range(len(available)):
                    if len(combos) >= n_combos:
                        break
                    j = (i + offset + 1) % len(available)
                    if i == j:
                        continue
                    a, b = available[i], available[j]
                    pair = (min(a, b), max(a, b))
                    if pair not in used_pairs:
                        combos.append(list(pair))
                        used_pairs.add(pair)
            
            # 补足
            while len(combos) < n_combos:
                for i in range(len(available) - 1):
                    if len(combos) >= n_combos:
                        break
                    a, b = available[i], available[i + 1]
                    pair = (min(a, b), max(a, b))
                    if pair not in used_pairs:
                        combos.append(list(pair))
                        used_pairs.add(pair)
            
            return combos[:n_combos]
        
        # 生成5组特征组合
        feature_combos = gen_feature_combos(ying_ranked, 5, 2, core_set)
        
        # ---- 3. 后区：V133五行评分，生成5个不同配对 ----
        back_pairs = self._select_5_back_pairs(core_nums, gua, ys, gz, window)
        
        # ---- 4. 生成5注 ----
        tickets = []
        dong_yao = gua['dong_yao']
        
        for i, features in enumerate(feature_combos[:5]):
            combo = sorted(list(core_nums) + features)
            back_pair = back_pairs[i % len(back_pairs)]
            tickets.append({
                'front': combo,
                'back': back_pair,
                'strategy': f'世爻{shi}({gua["liuqin_yao"][shi]})+应爻{ying}({gua["liuqin_yao"][ying]})特征{i+1}',
                'core_nums': list(core_nums),
                'feature_nums': features,
                'shi_yao': shi,
                'ying_yao': ying,
                'shi_liuqin': gua['liuqin_yao'].get(shi, ''),
                'ying_liuqin': gua['liuqin_yao'].get(ying, ''),
                'back_pair_idx': i,
            })
        
        return tickets, list(core_nums)
    
    def _get_back_from_changed(self, changed, gua, window):
        """
        变卦体用五行 → 后区号码
        
        决定规则：
          后区第一位 = 变卦体卦五行对应的最佳号码
          后区第二位 = 变卦用卦五行对应的最佳号码
        
        如果体用五行相同，选该五行下评分最高的两个不同号码。
        """
        ti_wx = changed['ti_wx']
        yong_wx = changed['yong_wx']
        
        ti_nums = WX_B.get(ti_wx, [])
        yong_nums = WX_B.get(yong_wx, [])
        
        # 统计后区热号，用于同五行内选号
        bfreq = Counter()
        for _, _, _, b in window:
            bfreq.update(b)
        
        def pick_best(nums, freq):
            """从号码列表中选频率最高的"""
            if not nums:
                return 1
            return max(nums, key=lambda x: freq.get(x, 0))
        
        def pick_second_best(nums, freq, exclude):
            """从号码列表中选频率第二高的（排除exclude）"""
            available = [n for n in nums if n != exclude]
            if not available:
                return exclude % 12 + 1  # fallback
            return max(available, key=lambda x: freq.get(x, 0))
        
        b1 = pick_best(ti_nums, bfreq)
        
        if ti_wx != yong_wx:
            # 体用五行不同：各自选最佳
            b2 = pick_best(yong_nums, bfreq)
        else:
            # 体用五行相同：选该五行下两个不同号码
            b2 = pick_second_best(ti_nums, bfreq, b1)
        
        # 确保 b1 < b2 (后区规范)
        if b1 > b2:
            b1, b2 = b2, b1
        
        # 去重保障
        if b1 == b2:
            b2 = b2 % 12 + 1
            if b1 > b2:
                b1, b2 = b2, b1
        
        return [b1, b2]
    
    # ==================================================================
    # 模块七：V133后区五行评分选号
    # ==================================================================
    
    def _select_5_back_pairs(self, front_core, gua, ys, gz, window):
        """
        选择5个不同的后区配对（覆盖10个不同号码）
        
        评分维度：
          1. 用神五行（妻财）评分
          2. 前区缺少的五行加分
          3. 体卦五行加分
          4. 历史频率+热度+遗漏
          5. 配对五行相生加分
        
        返回：
          5个后区配对列表，每个配对为 [b1, b2]
        """
        n = len(window)
        cai_wx = ys['cai_wx']
        ti_wx = gua['ti_wx']
        level = ys['level']
        
        # 前区核心号码的五行分布
        front_wxs = [wx_of(n) for n in front_core if wx_of(n)]
        front_wx_count = Counter(front_wxs)
        missing_wxs = [w for w in ALL_WX if front_wx_count.get(w, 0) == 0]
        
        # 后区统计
        bfreq = Counter()
        for _,_,_,b in window:
            bfreq.update(b)
        brec = [0.0]*12
        for i,(_,_,_,b) in enumerate(window):
            w = 0.5 + 0.5*(i+1)/n
            for x in b:
                brec[x-1] += w
        brm = max(brec) or 1
        bmiss = [n]*12
        for i,(_,_,_,b) in enumerate(reversed(window)):
            for x in b:
                bmiss[x-1] = min(bmiss[x-1], i)
        
        # 单号码评分
        b_scores = [0.0]*12
        for num in range(1, 13):
            nw = wx_of(num, back=True)
            if not nw: continue
            score = 0.0
            # 用神五行评分
            if cai_wx and nw == cai_wx:
                if level == '极旺':
                    score += 0.40
                elif level == '旺':
                    score += 0.30
                else:
                    score += 0.20
            # 前区缺少的五行加分
            if nw in missing_wxs:
                score += 0.20
            # 体卦五行加分
            if nw == ti_wx:
                score += 0.10
            # 历史统计
            mf = max(bfreq.values()) or 1
            score += 0.03*(bfreq.get(num,0)/mf) + 0.02*(brec[num-1]/brm) + 0.01*math.exp(-bmiss[num-1]/10)
            b_scores[num-1] = score
        
        # 评分所有配对
        pair_scores = []
        for pair in ALL_BACK_PAIRS:
            b1, b2 = pair
            w1 = wx_of(b1, back=True)
            w2 = wx_of(b2, back=True)
            sc = b_scores[b1-1] + b_scores[b2-1]
            # 不同五行加分
            if w1 and w2 and w1 != w2:
                sc += 0.10
                if WX_SHENG.get(w1) == w2 or WX_SHENG.get(w2) == w1:
                    sc += 0.05
            # 前区缺少五行加分
            for b in [b1, b2]:
                if wx_of(b, back=True) in missing_wxs:
                    sc += 0.12
            pair_scores.append((sc, pair))
        
        pair_scores.sort(key=lambda x: -x[0])
        
        # 选5个不同配对（尽量覆盖不同号码）
        selected = []
        used_nums = set()
        
        for sc, pair in pair_scores:
            if len(selected) >= 5:
                break
            b1, b2 = pair
            # 尽量选不同号码
            if b1 not in used_nums or b2 not in used_nums or len(selected) < 2:
                selected.append((sc, list(pair)))
                used_nums.add(b1)
                used_nums.add(b2)
        
        # 补充
        if len(selected) < 5:
            for sc, pair in pair_scores:
                if len(selected) >= 5:
                    break
                if list(pair) not in [s[1] for s in selected]:
                    selected.append((sc, list(pair)))
        
        return [s[1] for s in selected[:5]]
    
    # ==================================================================
    # 辅助：干支计算 (同V133)
    # ==================================================================
    
    def _get_gz(self, y, m, d):
        """获取年月日干支 (用于分析兼容)"""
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
    # 主预测方法
    # ==================================================================
    
    def predict(self, window, date, period, hour=21):
        """
        V140 主预测
        
        流程：
          1. 时空起卦 (年月日时 → 本卦)
          2. 世应定位 (本卦 → 世爻/应爻)
          3. 变卦生成 (动爻 → 变卦)
          4. 六爻权重评分 (六亲+世应 → 评分)
          5. 用神分析 (妻财旺衰 → 后区评分)
          6. 5注生成 (世爻核心+应爻特征+V133后区五行配对)
        """
        year, month, day = date
        
        # 1. 时空起卦
        gua = self.qigua_spacetime(year, month, day, hour)
        
        # 2. 世应定位
        shi, ying = self.get_shi_ying(gua['upper'], gua['lower'], gua['dong_yao'])
        
        # 3. 变卦生成
        changed = self.get_changed_hexagram(gua['upper'], gua['lower'], gua['dong_yao'])
        
        # 4. 六爻权重评分
        gz = self._get_gz(year, month, day)
        f_scores = self.score_by_yao_weights(gua, shi, ying, gz, window)
        
        # 5. 用神分析（用于后区五行评分）
        # 从window获取上期数据，添加到卦象中
        last_period = window[-1]
        gua['last_front'] = last_period[2]
        gua['last_back'] = last_period[3]
        ys = self.analyze_yongshen(gua, gz)
        
        # 6. 5注生成（V139前区 + V133后区）
        tickets, core_pool = self.gen_tickets(gua, shi, ying, changed, f_scores, window, ys, gz)
        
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
            # 预测结果
            'core_pool': core_pool,
            'tickets': tickets,
            'top_front': [x + 1 for x in sorted(range(35), key=lambda x: -f_scores[x])[:15]],
        }
    
    # ==================================================================
    # 回测框架 (继承V133的回测逻辑)
    # ==================================================================
    
    def backtest(self):
        """
        V139 回测
        
        与V133回测框架兼容，但预测逻辑完全基于V139的新模型。
        """
        ws = self.ws
        n = len(self.draws)
        
        tfh = 0          # 总前区命中
        tbh = 0          # 总后区命中
        tt = 0           # 总注数
        pc = Counter()   # 奖项计数
        tpc = Counter()  # 奖项注数
        fhd = Counter()  # 前区命中分布
        bhd = Counter()  # 后区命中分布
        all_r = []       # 所有结果
        
        prize_n = {
            1: '一等奖', 2: '二等奖', 3: '三等奖', 4: '四等奖',
            5: '五等奖', 6: '六等奖', 7: '七等奖', 8: '八等奖', 9: '九等奖',
        }
        
        front3plus_back2 = 0
        front3plus_total = 0
        front4plus_total = 0
        
        # 统计各六亲的世应分布
        shi_liuqin_stats = Counter()
        ying_liuqin_stats = Counter()
        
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
                
                # 奖项判定 (同V133)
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
                elif (nf == 3 and nb == 0) or (nf == 1 and nb == 2) or \
                     (nf == 2 and nb == 1) or (nf == 0 and nb == 2):
                    pl = 9; pn = '九等奖'
                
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
                    'shi_yao': ticket.get('shi_yao'),
                    'ying_yao': ticket.get('ying_yao'),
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
                'liuqin_yao': pred['liuqin_yao'],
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
                'top_front': pred['top_front'],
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
            # 用神统计
            'shi_liuqin_stats': dict(shi_liuqin_stats),
            'ying_liuqin_stats': dict(ying_liuqin_stats),
        }
        
        print("\n" + "=" * 70)
        print("V140 回测结果汇总 — 时空起卦+六爻映射前区 + 五行后区评分")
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
    
    p = DltV140(ws=25)
    p.load(draws)
    
    print("\n=== V140 回测开始 ===")
    print("V140 = V139时空起卦+六爻映射前区 + V133五行后区评分")
    print("=" * 70)
    
    r = p.backtest()
    
    with open('/workspace/batch_v140_results.json', 'w', encoding='utf-8') as f:
        json.dump(r, f, ensure_ascii=False, indent=2)
    
    s = r['summary']
    print("\n" + "=" * 70)
    print("V140 关键指标")
    print("=" * 70)
    print(f"平均前区命中/期: {s['avg_front_hits_per_period']}")
    print(f"平均后区命中/期: {s['avg_back_hits_per_period']}")
    print(f"前区3+命中注数: {s['front3plus_tickets']}")
    print(f"前区4+命中注数: {s['front4plus_tickets']}")
    print(f"后区2命中注数: {s['back2_tickets']}")
    print(f"前区3+后区2同时出现期数: {s['front3plus_back2_periods']}")
    print(f"三四等奖及以上: {sum(v for k, v in s['prize_counts'].items() if int(k) <= 4)}次")
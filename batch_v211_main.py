#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V211 — 紫薇命宫定胆·星曜聚能·四化暴击·五宫五注
=====================================================

【V211 核心创新 — 紫薇斗数核心驱动选号】
《紫微斗数全书》:"星曜布列，宫垣分野，命身所主，四化流转。"

V210: 紫薇 = 调制因子 (25%权重, 辅助角色)
V211: 紫薇 = 核心引擎 (100%驱动, 主导角色)

V211 核心变革:
1. 命宫定胆: 命宫地支+五行局 → 确定核心胆码(硬性约束)
2. 星曜聚能: 26颗星曜管辖号码 → 星曜能量排序候选池
3. 四化暴击: 禄权科忌四级池 → 直接决定号码方向
4. 纯紫薇后区: 12宫位能量 → 纯紫薇后区评分(无数据干扰)
5. 五宫五注: 命宫/财帛/官禄/迁移/福德 → 5个不同视角生成5注

策略1-5(5注): 命宫视角 / 财帛视角 / 官禄视角 / 迁移视角 / 福德视角
5注/期 — 命宫定胆! 星曜聚能! 四化暴击! 五宫五注!
================================================================================
"""
import json,math,sys,random,itertools
from collections import Counter

# ==================== 五行系统 ====================
WX_SHENG={'金':'水','水':'木','木':'火','火':'土','土':'金'}
WX_KE={'金':'木','木':'土','土':'水','水':'火','火':'金'}
ALL_WX=['金','木','水','火','土']
BAGUA={1:'乾',2:'兑',3:'离',4:'震',5:'巽',6:'坎',7:'艮',8:'坤'}
BAGUA_WX={'乾':'金','兑':'金','离':'火','震':'木','巽':'木','坎':'水','艮':'土','坤':'土'}
WX_F={'金':[7,8,17,18,27,28],'木':[1,2,11,12,21,22,31,32],'水':[9,10,19,20,29,30],'火':[3,4,13,14,23,24,33,34],'土':[5,6,15,16,25,26,35]}
WX_F_REV={}
for w,nums in WX_F.items():
    for n in nums: WX_F_REV[n]=w
WX_B={'金':[7,8],'木':[1,2,11,12],'水':[9,10],'火':[3,4],'土':[5,6]}
WX_B_REV={}
for w,nums in WX_B.items():
    for n in nums: WX_B_REV[n]=w
MONTH_WX_STATE={1:{'木':'旺','火':'相','水':'休','金':'囚','土':'死'},2:{'木':'旺','火':'相','水':'休','金':'囚','土':'死'},3:{'土':'旺','金':'相','火':'休','木':'囚','水':'死'},4:{'火':'旺','土':'相','木':'休','水':'囚','金':'死'},5:{'火':'旺','土':'相','木':'休','水':'囚','金':'死'},6:{'土':'旺','金':'相','火':'休','木':'囚','水':'死'},7:{'金':'旺','水':'相','土':'休','火':'囚','木':'死'},8:{'金':'旺','水':'相','土':'休','火':'囚','木':'死'},9:{'土':'旺','金':'相','火':'休','木':'囚','水':'死'},10:{'水':'旺','木':'相','金':'休','土':'囚','火':'死'},11:{'水':'旺','木':'相','金':'休','土':'囚','火':'死'},12:{'土':'旺','金':'相','火':'休','木':'囚','水':'死'}}
WX_STATE_VAL={'旺':0.30,'相':0.15,'休':0.0,'囚':-0.10,'死':-0.20}
ALL_BACK_PAIRS=[(i,j) for i in range(1,13) for j in range(i+1,13)]
SHI_YING_MAP={1:4,2:5,3:6,4:1,5:2,6:3}
HEX_NAMES={}
for u,l,n in [('乾','乾','乾为天'),('坤','坤','坤为地'),('坎','坎','坎为水'),('离','离','离为火'),('震','震','震为雷'),('巽','巽','巽为风'),('艮','艮','艮为山'),('兑','兑','兑为泽'),('乾','坎','天水讼'),('坎','乾','水天需'),('乾','离','天火同人'),('离','乾','火天大有'),('乾','震','天雷无妄'),('震','乾','雷天大壮'),('乾','巽','天风姤'),('巽','乾','风天小畜'),('乾','艮','天山遁'),('艮','乾','山天大畜'),('乾','兑','天泽履'),('兑','乾','泽天夬'),('坤','坎','地水师'),('坎','坤','水地比'),('坤','离','地火明夷'),('离','坤','火地晋'),('坤','震','地雷复'),('震','坤','雷地豫'),('坤','巽','地风升'),('巽','坤','风地观'),('坤','艮','地山谦'),('艮','坤','山地剥'),('坤','兑','地泽临'),('兑','坤','泽地萃'),('坎','离','水火既济'),('离','坎','火水未济'),('坎','震','水雷屯'),('震','坎','雷水解'),('坎','巽','水风井'),('巽','坎','风水涣'),('坎','艮','水山蹇'),('艮','坎','山水蒙'),('坎','兑','水泽节'),('兑','坎','泽水困'),('离','震','火雷噬嗑'),('震','离','雷火丰'),('离','巽','火风鼎'),('巽','离','风火家人'),('离','艮','火山旅'),('艮','离','山火贲'),('离','兑','火泽睽'),('兑','离','泽火革'),('震','巽','雷风恒'),('巽','震','风雷益'),('震','艮','雷山小过'),('艮','震','山雷颐'),('震','兑','雷泽归妹'),('兑','震','泽雷随'),('巽','艮','风山渐'),('艮','巽','山风蛊'),('巽','兑','风泽中孚'),('兑','巽','泽风大过'),('艮','兑','山泽损'),('兑','艮','泽山咸')]: HEX_NAMES[(u,l)]=n

# ==================== 五运六气 ====================
WUYUN = {0:'金运太过',1:'金运不及',2:'水运太过',3:'水运不及',4:'木运太过',5:'木运不及',6:'火运太过',7:'火运不及',8:'土运太过',9:'土运不及'}
LIUQI = {0:'厥阴风木',1:'少阴君火',2:'少阳相火',3:'太阴湿土',4:'阳明燥金',5:'太阳寒水'}


# ==================== 深度紫薇斗数引擎(V200完整版) ====================
TIAN_GAN = ['甲','乙','丙','丁','戊','己','庚','辛','壬','癸']
DI_ZHI = ['子','丑','寅','卯','辰','巳','午','未','申','酉','戌','亥']
DIZHI_NUM = {z:i+1 for i,z in enumerate(DI_ZHI)}

SI_HUA = {
    '甲': {'禄':'廉贞','权':'破军','科':'武曲','忌':'太阳'},
    '乙': {'禄':'天机','权':'天梁','科':'紫微','忌':'太阴'},
    '丙': {'禄':'天同','权':'天机','科':'文昌','忌':'廉贞'},
    '丁': {'禄':'太阴','权':'天同','科':'天机','忌':'巨门'},
    '戊': {'禄':'贪狼','权':'太阴','科':'右弼','忌':'天机'},
    '己': {'禄':'武曲','权':'贪狼','科':'天梁','忌':'文曲'},
    '庚': {'禄':'太阳','权':'武曲','科':'太阴','忌':'天同'},
    '辛': {'禄':'巨门','权':'太阳','科':'文曲','忌':'文昌'},
    '壬': {'禄':'天梁','权':'紫微','科':'左辅','忌':'武曲'},
    '癸': {'禄':'破军','权':'巨门','科':'太阴','忌':'贪狼'},
}

YIN_SHOU = {'甲':'丙','乙':'戊','丙':'庚','丁':'壬','戊':'甲','己':'丙','庚':'戊','辛':'庚','壬':'壬','癸':'甲'}

STAR_WX = {
    '紫微':'土','天机':'木','太阳':'火','武曲':'金','天同':'水',
    '廉贞':'火','天府':'土','太阴':'水','贪狼':'木','巨门':'水',
    '天相':'水','天梁':'土','七杀':'金','破军':'金',
    '文昌':'金','文曲':'水','左辅':'土','右弼':'水',
    '禄存':'土','擎羊':'金','陀罗':'金','火星':'火','铃星':'火','天马':'火',
}

STAR_LUCK = {
    '紫微':2,'天机':1,'太阳':2,'武曲':1,'天同':2,
    '廉贞':0,'天府':2,'太阴':2,'贪狼':1,'巨门':0,
    '天相':2,'天梁':2,'七杀':-1,'破军':0,
    '文昌':2,'文曲':1,'左辅':2,'右弼':2,
    '禄存':3,'擎羊':-2,'陀罗':-2,'火星':-1,'铃星':-1,'天马':1,
}

STAR_COMBOS = {
    ('紫微','天府'): 3.0, ('紫微','天相'): 2.5, ('紫微','破军'): -1.0,
    ('紫微','七杀'): -1.5, ('天机','天梁'): 1.5, ('太阳','太阴'): 2.0,
    ('武曲','天府'): 2.0, ('武曲','天相'): 1.5, ('武曲','破军'): -1.0,
    ('天同','太阴'): 2.0, ('天同','天梁'): 1.5, ('廉贞','七杀'): -1.5,
    ('廉贞','破军'): -1.0, ('贪狼','廉贞'): 0.5, ('贪狼','火星'): 2.0,
    ('贪狼','铃星'): 2.0, ('文昌','文曲'): 2.5, ('左辅','右弼'): 2.5,
    ('禄存','天马'): 1.5, ('擎羊','陀罗'): -2.0, ('火星','铃星'): -1.5,
    ('紫微','贪狼'): 1.0, ('天府','天相'): 2.0, ('太阴','天机'): 1.5,
    ('七杀','破军'): -1.5, ('太阳','巨门'): -0.5, ('天机','巨门'): -1.0,
}

ZIWEI_SERIES = ['紫微','','','','廉贞','','','天同','武曲','太阳','','天机']
TIANFU_SERIES = ['天府','太阴','贪狼','巨门','天相','天梁','七杀','','','','破军','']
ZIWEI_TO_TIANFU = {'子':'辰','丑':'卯','寅':'寅','卯':'丑','辰':'子','巳':'亥','午':'戌','未':'酉','申':'申','酉':'未','戌':'午','亥':'巳'}

WXJU_NUM = {1:'水二局',2:'木三局',3:'金四局',4:'土五局',5:'火六局'}
JU_NUM_TO_ACTUAL = {1:2, 2:3, 3:4, 4:5, 5:6}
TG_GROUP = {'甲':1,'乙':1,'丙':2,'丁':2,'戊':3,'己':3,'庚':4,'辛':4,'壬':5,'癸':5}
DZ_GROUP = {'子':1,'丑':1,'午':1,'未':1,'寅':2,'卯':2,'申':2,'酉':2,'辰':3,'巳':3,'戌':3,'亥':3}

ZIWEI_TABLE = [
    [1,4,11,4,7],[2,1,4,11,4],[2,5,1,4,11],[3,3,2,1,4],[3,2,0,2,1],
    [4,3,3,5,2],[4,4,2,0,10],[5,3,3,3,5],[5,3,1,2,0],[6,5,4,5,3],
    [6,4,3,6,2],[7,3,11,1,3],[7,6,2,4,11],[8,3,5,3,6],[8,4,4,4,1],
    [9,7,0,7,4],[9,4,3,2,3],[10,5,6,5,4],[10,10,3,4,0],[11,5,4,3,7],
    [11,6,1,10,2],[0,5,7,3,5],[0,6,4,6,4],[1,7,5,3,3],[1,0,3,4,1],
    [2,7,10,11,10],[2,10,5,4,3],[3,1,6,7,6],[3,10,4,4,3],[4,2,11,5,4],
]

MING_ZHU = {'子':'贪狼','丑':'巨门','寅':'禄存','卯':'文曲','辰':'廉贞','巳':'武曲','午':'破军','未':'武曲','申':'廉贞','酉':'文曲','戌':'禄存','亥':'巨门'}
SHEN_ZHU = {'子':'铃星','丑':'天相','寅':'天梁','卯':'天同','辰':'文昌','巳':'天机','午':'火星','未':'天相','申':'天梁','酉':'天同','戌':'文昌','亥':'天机'}
HOUR_ZHI_MAP = {23:1,0:1,1:2,2:2,3:3,4:3,5:4,6:4,7:5,8:5,9:6,10:6,11:7,12:7,13:8,14:8,15:9,16:9,17:10,18:10,19:11,20:11,21:12,22:12}

PALACE_NAMES = ['命宫','兄弟宫','夫妻宫','子女宫','财帛宫','疾厄宫','迁移宫','交友宫','官禄宫','田宅宫','福德宫','父母宫']
SANFANG_MAP = {0: [4, 8], 1: [5, 9], 2: [6, 10], 3: [7, 11], 4: [0, 8], 5: [1, 9], 6: [2, 10], 7: [3, 11], 8: [0, 4], 9: [1, 5], 10: [2, 6], 11: [3, 7]}
SIZHENG_MAP = {0: 6, 1: 7, 2: 8, 3: 9, 4: 10, 5: 11, 6: 0, 7: 1, 8: 2, 9: 3, 10: 4, 11: 5}
YR = {1:range(1,7),2:range(7,13),3:range(13,19),4:range(19,25),5:range(25,31),6:range(31,36)}
F_NUM_POS = {}
for yi, rr in YR.items():
    for n in rr: F_NUM_POS[n] = yi
POS_TO_PALACE = {1:0, 2:1, 3:2, 4:3, 5:4, 6:5}
F_NUM_PALACE = {}
for n in range(1, 36):
    pos = F_NUM_POS.get(n, 1)
    F_NUM_PALACE[n] = POS_TO_PALACE.get(pos, 0)
BACK_ZHI = {1:'子',2:'丑',3:'寅',4:'卯',5:'辰',6:'巳',7:'午',8:'未',9:'申',10:'酉',11:'戌',12:'亥'}
ZHI_WX = {0:'水',1:'土',2:'木',3:'木',4:'土',5:'火',6:'火',7:'土',8:'金',9:'金',10:'土',11:'水'}

WX_POS_NUMS = {
    '金': [7,8,17,18,27,28], '木': [1,2,11,12,21,22,31,32],
    '水': [9,10,19,20,29,30], '火': [3,4,13,14,23,24,33,34],
    '土': [5,6,15,16,25,26,35]
}

MING_KEY_PALACES = [0, 4, 8, 6]

# ==================== V211 新增: 星曜管辖号码映射 ====================
# 每颗星曜按其五行属性管辖对应的前区号码
STAR_GOVERNED = {
    '紫微': [5, 6, 15, 16, 25, 26, 35],   # 土
    '天机': [1, 2, 11, 12, 21, 22, 31, 32],  # 木
    '太阳': [3, 4, 13, 14, 23, 24, 33, 34],  # 火
    '武曲': [7, 8, 17, 18, 27, 28],  # 金
    '天同': [9, 10, 19, 20, 29, 30],  # 水
    '廉贞': [3, 4, 13, 14, 23, 24, 33, 34],  # 火
    '天府': [5, 6, 15, 16, 25, 26, 35],  # 土
    '太阴': [9, 10, 19, 20, 29, 30],  # 水
    '贪狼': [1, 2, 11, 12, 21, 22, 31, 32],  # 木
    '巨门': [9, 10, 19, 20, 29, 30],  # 水
    '天相': [9, 10, 19, 20, 29, 30],  # 水
    '天梁': [5, 6, 15, 16, 25, 26, 35],  # 土
    '七杀': [7, 8, 17, 18, 27, 28],  # 金
    '破军': [7, 8, 17, 18, 27, 28],  # 金
    '文昌': [7, 8, 17, 18, 27, 28],  # 金
    '文曲': [9, 10, 19, 20, 29, 30],  # 水
    '左辅': [5, 6, 15, 16, 25, 26, 35],  # 土
    '右弼': [9, 10, 19, 20, 29, 30],  # 水
    '禄存': [5, 6, 15, 16, 25, 26, 35],  # 土
    '擎羊': [7, 8, 17, 18, 27, 28],  # 金
    '陀罗': [7, 8, 17, 18, 27, 28],  # 金
    '火星': [3, 4, 13, 14, 23, 24, 33, 34],  # 火
    '铃星': [3, 4, 13, 14, 23, 24, 33, 34],  # 火
    '天马': [3, 4, 13, 14, 23, 24, 33, 34],  # 火
}

# 地支→号码组映射 (用于命宫定胆和四化池)
DIZHI_NUM_GROUP = {
    '子': [9, 10, 19, 20, 29, 30],  # 水
    '丑': [5, 6, 15, 16, 25, 26],  # 土
    '寅': [1, 2, 11, 12, 21, 22, 31, 32],  # 木
    '卯': [1, 2, 11, 12, 21, 22, 31, 32],  # 木
    '辰': [5, 6, 15, 16, 25, 26],  # 土
    '巳': [3, 4, 13, 14, 23, 24, 33, 34],  # 火
    '午': [3, 4, 13, 14, 23, 24, 33, 34],  # 火
    '未': [5, 6, 15, 16, 25, 26],  # 土
    '申': [7, 8, 17, 18, 27, 28],  # 金
    '酉': [7, 8, 17, 18, 27, 28],  # 金
    '戌': [5, 6, 15, 16, 25, 26],  # 土
    '亥': [9, 10, 19, 20, 29, 30],  # 水
}

# 前区号码→地支反向映射
NUM_TO_DIZHI = {}
for dz, nums in DIZHI_NUM_GROUP.items():
    for n in nums:
        if n not in NUM_TO_DIZHI:
            NUM_TO_DIZHI[n] = []
        NUM_TO_DIZHI[n].append(dz)

# 星曜在命宫中的胆码权重调整
STAR_DAN_WEIGHT = {
    '紫微': 15, '天府': 12, '天相': 10, '武曲': 8, '太阴': 8, '太阳': 8,
    '天同': 6, '天机': 5, '贪狼': 3, '廉贞': 2,
    '七杀': -5, '破军': -5, '擎羊': -8, '陀罗': -8, '火星': -5, '铃星': -5,
}

# 五行局 → 号码跨度特征
WXJU_SPAN = {2: (3, 10), 3: (5, 14), 4: (6, 16), 5: (8, 20), 6: (10, 24)}

# 五宫视角定义: (宫位索引, 视角名称, 后区主码宫位, 后区副码宫位, 胆码数偏移)
PERSPECTIVES = [
    (0, '命宫视角', 0, 6, 0),    # 命宫 + 迁移宫
    (4, '财帛视角', 4, 10, 1),   # 财帛宫 + 福德宫
    (8, '官禄视角', 8, 2, 0),    # 官禄宫 + 夫妻宫
    (6, '迁移视角', 6, 0, -1),   # 迁移宫 + 命宫
    (10, '福德视角', 10, 4, -1), # 福德宫 + 财帛宫
]


def get_tiangan_dizhi(year, month, day):
    gan = (year - 4) % 10; zhi = (year - 4) % 12
    year_gan = TIAN_GAN[gan]; year_zhi = DI_ZHI[zhi]
    yin_gan = YIN_SHOU[year_gan]; yin_idx = TIAN_GAN.index(yin_gan)
    month_gan = TIAN_GAN[(yin_idx + month - 1) % 10]
    month_zhi = DI_ZHI[(month + 1) % 12]
    offset = (year - 2000) * 365 + (year - 2000)//4 + (month*30 + day) + 10
    day_gan = TIAN_GAN[(offset) % 10]; day_zhi = DI_ZHI[(offset + 2) % 12]
    hour_zhi = HOUR_ZHI_MAP.get(21, 1)
    hour_gan_map = {'甲':'甲','乙':'丙','丙':'戊','丁':'庚','戊':'壬','己':'甲','庚':'丙','辛':'戊','壬':'庚','癸':'壬'}
    hour_gan_start = hour_gan_map[day_gan]
    hour_gan = TIAN_GAN[(TIAN_GAN.index(hour_gan_start) + hour_zhi - 1) % 10]
    hour_zhi_str = DI_ZHI[hour_zhi - 1]
    return {
        'year_gan': year_gan, 'year_zhi': year_zhi,
        'month_gan': month_gan, 'month_zhi': month_zhi,
        'day_gan': day_gan, 'day_zhi': day_zhi,
        'hour_gan': hour_gan, 'hour_zhi': hour_zhi_str,
        'year_ganzhi': year_gan + year_zhi, 'day_ganzhi': day_gan + day_zhi,
    }

def get_ming_shen(month, hour_zhi):
    month_base = 3; month_pos = (month_base + month - 2) % 12
    ming_zhi = (month_pos - hour_zhi + 1) % 12; shen_zhi = (month_pos + hour_zhi - 1) % 12
    return ming_zhi, shen_zhi

def get_wuxing_ju(ming_gan, ming_zhi):
    tg = TG_GROUP.get(ming_gan, 3); dz = DZ_GROUP.get(DI_ZHI[ming_zhi], 2)
    s = tg + dz
    if s > 5: s -= 5
    actual_ju = JU_NUM_TO_ACTUAL[s]
    return WXJU_NUM[s], actual_ju

def get_ziwei_position(day_num, wuxing_ju_num):
    ju_map = {2:0, 3:1, 4:2, 5:3, 6:4}
    if wuxing_ju_num not in ju_map: wuxing_ju_num = 2
    ju_idx = ju_map[wuxing_ju_num]; day_idx = min(day_num - 1, 29)
    zhi_idx = ZIWEI_TABLE[day_idx][ju_idx]
    return DI_ZHI[zhi_idx], zhi_idx

def get_14_stars(ziwei_zhi_idx):
    stars = {}
    tianfu_zhi = ZIWEI_TO_TIANFU[DI_ZHI[ziwei_zhi_idx]]
    tianfu_idx = DIZHI_NUM[tianfu_zhi] - 1
    for i, star in enumerate(ZIWEI_SERIES):
        if star: stars[star] = DI_ZHI[(ziwei_zhi_idx + i) % 12]
    for i, star in enumerate(TIANFU_SERIES):
        if star:
            pos = DI_ZHI[(tianfu_idx + i) % 12]
            if star not in stars: stars[star] = pos
    return stars

def get_si_hua(year_gan):
    return SI_HUA.get(year_gan, {})

def get_palace_stars(all_stars, palace_zhi):
    return [star for star, pos in all_stars.items() if pos == palace_zhi]

def compute_star_combo_energy(stars_in_palace):
    energy = 0.0; star_list = list(stars_in_palace)
    for i in range(len(star_list)):
        for j in range(i+1, len(star_list)):
            key = (star_list[i], star_list[j]); key_rev = (star_list[j], star_list[i])
            if key in STAR_COMBOS: energy += STAR_COMBOS[key]
            elif key_rev in STAR_COMBOS: energy += STAR_COMBOS[key_rev]
    return energy

def get_auxiliary_stars(month, hour_zhi, year_zhi, ming_zhi):
    aux = {}
    chen_idx = 4; xu_idx = 10; yin_idx = 2
    aux['左辅'] = DI_ZHI[(chen_idx + month - 1) % 12]
    aux['右弼'] = DI_ZHI[(xu_idx - (month - 1)) % 12]
    aux['文昌'] = DI_ZHI[(xu_idx + hour_zhi - 1) % 12]
    aux['文曲'] = DI_ZHI[(chen_idx - (hour_zhi - 1)) % 12]
    lucun_idx = (yin_idx + hour_zhi - 1) % 12
    aux['禄存'] = DI_ZHI[lucun_idx]
    aux['擎羊'] = DI_ZHI[(lucun_idx + 1) % 12]
    aux['陀罗'] = DI_ZHI[(lucun_idx - 1) % 12]
    aux['火星'] = DI_ZHI[(ming_zhi + 3) % 12]; aux['铃星'] = DI_ZHI[(ming_zhi + 5) % 12]
    horse_map = {2:8,5:8,10:8,8:2,0:2,4:2,3:11,6:11,11:11,1:5,7:5,9:5}
    aux['天马'] = DI_ZHI[horse_map.get(year_zhi, 8)]
    return aux

def compute_ziwei(date, hour=21):
    """深度紫薇斗数计算"""
    y, m, d = date; hour_zhi = HOUR_ZHI_MAP.get(hour, 1)
    ganzhi = get_tiangan_dizhi(y, m, d)
    ming_zhi, shen_zhi = get_ming_shen(m, hour_zhi)
    yin_gan = YIN_SHOU[ganzhi['year_gan']]; yin_idx = TIAN_GAN.index(yin_gan)
    palace_gans = [TIAN_GAN[(yin_idx + i) % 10] for i in range(12)]
    ming_gan = palace_gans[ming_zhi]
    wxju_name, wxju_num = get_wuxing_ju(ming_gan, ming_zhi)
    try:
        import sxtwl; lunar = sxtwl.fromSolar(y, m, d); lunar_day = lunar.getLunarDay()
    except: lunar_day = d
    if lunar_day > 30: lunar_day = 30
    if lunar_day < 1: lunar_day = 1
    ziwei_zhi_str, ziwei_zhi_idx = get_ziwei_position(lunar_day, wxju_num)
    stars_14 = get_14_stars(ziwei_zhi_idx)
    sihua = get_si_hua(ganzhi['year_gan'])
    year_zhi = DIZHI_NUM.get(ganzhi['year_zhi'], 1) - 1
    aux_stars = get_auxiliary_stars(m, hour_zhi, year_zhi, ming_zhi)
    all_stars = {}
    for star, pos in stars_14.items(): all_stars[star] = pos
    for star, pos in aux_stars.items(): all_stars[star] = pos

    # 宫位分析
    palace_info = {}
    for i in range(12):
        dz = DI_ZHI[i]; stars_in = get_palace_stars(all_stars, dz)
        star_energy = 0.0; luck_energy = 0.0
        for star in stars_in:
            base = 1.0
            for hua_type, hua_star in sihua.items():
                if hua_star == star:
                    base *= (1.0 + {'禄':3.0, '权':2.5, '科':2.0, '忌':-1.0}.get(hua_type, 0))
            star_energy += base; luck_energy += STAR_LUCK.get(star, 0)
        combo_energy = compute_star_combo_energy(stars_in)
        sanfang_energy = 0.0
        for sf_idx in SANFANG_MAP.get(i, []):
            for sf_star in get_palace_stars(all_stars, DI_ZHI[sf_idx]):
                base = 0.5
                for hua_type, hua_star in sihua.items():
                    if hua_star == sf_star:
                        base *= (1.0 + {'禄':1.5, '权':1.0, '科':0.8, '忌':-0.5}.get(hua_type, 0) * 0.5)
                sanfang_energy += base
        sz_idx = SIZHENG_MAP.get(i, (i+6)%12)
        sizheng_energy = 0.0
        for sz_star in get_palace_stars(all_stars, DI_ZHI[sz_idx]):
            base = 0.3
            for hua_type, hua_star in sihua.items():
                if hua_star == sz_star:
                    base *= (1.0 + {'禄':1.0, '权':0.8, '科':0.5, '忌':-0.3}.get(hua_type, 0) * 0.3)
            sizheng_energy += base
        special_bonus = (5.0 if i == ming_zhi else 0) + (3.0 if i == shen_zhi else 0)
        total_energy = star_energy * 2.0 + combo_energy * 2.0 + sanfang_energy * 1.5 + sizheng_energy * 1.0 + luck_energy * 1.0 + special_bonus
        palace_info[dz] = {'name': PALACE_NAMES[i], 'index': i, 'stars': stars_in,
            'star_energy': star_energy, 'combo_energy': combo_energy, 'luck_energy': luck_energy,
            'sanfang_energy': sanfang_energy, 'sizheng_energy': sizheng_energy,
            'special_bonus': special_bonus, 'total_energy': total_energy}

    # 五行能量
    wx_palace_energy = {w:0.0 for w in ALL_WX}
    for i in range(12):
        pw = ZHI_WX.get(i, '')
        if pw in wx_palace_energy: wx_palace_energy[pw] += palace_info[DI_ZHI[i]]['total_energy']

    star_wx_energy = {w:0.0 for w in ALL_WX}
    for star, pos in all_stars.items():
        sw = STAR_WX.get(star, '')
        if sw in star_wx_energy:
            base = 1.0
            for hua_type, hua_star in sihua.items():
                if hua_star == star: base += {'禄':3.0, '权':2.0, '科':1.5, '忌':-1.0}.get(hua_type, 0)
            star_wx_energy[sw] += base

    hua_wx_energy = {w:0.0 for w in ALL_WX}
    for hua_type, star in sihua.items():
        sw = STAR_WX.get(star, '')
        if sw in hua_wx_energy: hua_wx_energy[sw] += {'禄':3.0, '权':2.0, '科':1.5, '忌':-1.5}.get(hua_type, 0) * 2.0

    hua_palace_indices = {}
    for hua_type, hua_star in sihua.items():
        if hua_star in all_stars:
            hua_pos = all_stars[hua_star]
            for i, dz in enumerate(DI_ZHI):
                if dz == hua_pos: hua_palace_indices[hua_type] = i; break

    ming_sanfang_energy = sum(palace_info[DI_ZHI[idx]]['total_energy'] * 1.5 for idx in [0, 4, 8])

    return {
        'ganzhi': ganzhi, 'ming_palace': DI_ZHI[ming_zhi], 'shen_palace': DI_ZHI[shen_zhi],
        'ming_zhi_idx': ming_zhi, 'shen_zhi_idx': shen_zhi,
        'palace_gans': palace_gans, 'wuxing_ju': wxju_name, 'wuxing_ju_num': wxju_num,
        'ziwei_star': ziwei_zhi_str, 'ziwei_zhi_idx': ziwei_zhi_idx,
        'stars_14': stars_14, 'aux_stars': aux_stars, 'all_stars': all_stars,
        'sihua': sihua, 'palace_info': palace_info,
        'wx_palace_energy': wx_palace_energy, 'star_wx_energy': star_wx_energy,
        'hua_wx_energy': hua_wx_energy, 'hua_palace_indices': hua_palace_indices,
        'ming_sanfang_energy': ming_sanfang_energy, 'lunar_day': lunar_day,
    }


# ==================== 六爻 ====================
def get_hour_zhi(hour):
    return {23:1,0:1,1:2,2:2,3:3,4:3,5:4,6:4,7:5,8:5,9:6,10:6,11:7,12:7,13:8,14:8,15:9,16:9,17:10,18:10,19:11,20:11,21:12,22:12}.get(hour,12)

def qigua_spacetime(y,m,d,hour=21):
    hz=get_hour_zhi(hour); up=(y+m+d)%8 or 8; lo=(y+m+d+hz)%8 or 8; dong=(y+m+d+hz)%6 or 6
    ub,lb=BAGUA[up],BAGUA[lo]
    return {'upper':ub,'lower':lb,'hexagram':HEX_NAMES.get((ub,lb),f'{ub}{lb}'),'dong_yao':dong}

def get_changing_hexagram(gua):
    bb={'乾':7,'兑':6,'离':5,'震':4,'巽':3,'坎':2,'艮':1,'坤':0}
    br={7:'乾',6:'兑',5:'离',4:'震',3:'巽',2:'坎',1:'艮',0:'坤'}
    u,l,d=bb[gua['upper']],bb[gua['lower']],gua['dong_yao']
    if d<=3: l^=1<<(d-1)
    else: u^=1<<(d-4)
    nu,nl=br[u],br[l]
    return {'upper':nu,'lower':nl,'hexagram':HEX_NAMES.get((nu,nl),f'{nu}{nl}')}

def get_liuqin(gw,yw):
    if not gw or not yw: return '无关'
    if gw==yw: return '兄弟'
    if WX_SHENG.get(yw)==gw: return '父母'
    if WX_SHENG.get(gw)==yw: return '子孙'
    if WX_KE.get(yw)==gw: return '官鬼'
    if WX_KE.get(gw)==yw: return '妻财'
    return '无关'

def get_shi_ying(u,l,d):
    if u==l: return 6,3
    return d,SHI_YING_MAP[d]

def get_wuxing_relation(wx1,wx2):
    if not wx1 or not wx2: return '无关'
    if wx1==wx2: return '比和'
    if WX_SHENG.get(wx1)==wx2: return '生'
    if WX_KE.get(wx1)==wx2: return '克'
    if WX_SHENG.get(wx2)==wx1: return '被生'
    if WX_KE.get(wx2)==wx1: return '被克'
    return '无关'


class DltV211:
    """V211 — 紫薇命宫定胆·星曜聚能·四化暴击·五宫五注"""

    def __init__(self): self.draws=[]
    def load(self,d): self.draws=list(d)

    def analyze_hexagram(self,date):
        """六爻卦象分析"""
        gua=qigua_spacetime(*date); uw=BAGUA_WX[gua['upper']]; lw=BAGUA_WX[gua['lower']]; gw=BAGUA_WX[gua['upper']]
        yw={1:lw,2:lw,3:uw,4:uw,5:uw,6:uw}; lq={}
        for i in range(1,7): lq[i]=get_liuqin(gw,yw[i])
        shi,ying=get_shi_ying(gua['upper'],gua['lower'],gua['dong_yao'])
        cai=[i for i,q in lq.items() if q=='妻财']; guan=[i for i,q in lq.items() if q=='官鬼']
        fu=[i for i,q in lq.items() if q=='父母']; zi=[i for i,q in lq.items() if q=='子孙']
        cg=get_changing_hexagram(gua); ti_wx=BAGUA_WX[gua['upper']]; yong_wx=BAGUA_WX[gua['lower']]
        ti_yong_rel=get_wuxing_relation(ti_wx, yong_wx)
        if ti_yong_rel=='克': yong_shen=yong_wx
        elif ti_yong_rel=='被克': yong_shen=ti_wx
        elif ti_yong_rel=='生': yong_shen=yong_wx
        elif ti_yong_rel=='被生': yong_shen=ti_wx
        else: yong_shen=ti_wx
        yuan_shen=next((w for w in ALL_WX if WX_SHENG.get(w)==yong_shen), None)
        ji_shen=next((w for w in ALL_WX if WX_KE.get(w)==yong_shen), None)
        return {'gua':gua,'yao_wxs':yw,'liuqin_yao':lq,'shi':shi,'ying':ying,
            'cai_yaos':cai,'guan_yaos':guan,'fu_yaos':fu,'zi_yaos':zi,
            'hexagram':gua['hexagram'],'gong_wx':gw,'changing_gua':cg,
            'changing_wx':BAGUA_WX[cg['upper']],'ti_wx':ti_wx,'yong_wx':yong_wx,
            'ti_yong_rel':ti_yong_rel,'yong_shen':yong_shen,'yuan_shen':yuan_shen,'ji_shen':ji_shen}

    # ==================== V211 模块1: 命宫定胆 ====================
    def get_palace_core_numbers(self, palace_idx, ziwei):
        """
        命宫定胆: 根据宫位定胆码组
        palace_idx: 宫位索引(0-11)
        ziwei: 紫薇命盘
        返回: (胆码组列表, 胆码组权重字典)
        """
        dz = DI_ZHI[palace_idx]
        core_group = list(DIZHI_NUM_GROUP.get(dz, []))
        
        # 五行局确定胆码数量
        wxju = ziwei['wuxing_ju_num']
        dan_count = {2: 2, 3: 3, 4: 4, 5: 5, 6: 5}.get(wxju, 3)
        
        # 该宫位中的星曜调整胆码权重
        palace_stars = ziwei['palace_info'][dz]['stars']
        dan_weights = {}
        for n in core_group:
            dan_weights[n] = 30  # 基础胆分
        for star in palace_stars:
            adj = STAR_DAN_WEIGHT.get(star, 0)
            for n in core_group:
                dan_weights[n] = dan_weights.get(n, 30) + adj
        
        # 四化调整
        sihua = ziwei.get('sihua', {})
        for hua_type, hua_star in sihua.items():
            if hua_star in ziwei['all_stars']:
                hua_dz = ziwei['all_stars'][hua_star]
                if hua_dz == dz:
                    mult = {'禄': 20, '权': 15, '科': 10, '忌': -10}.get(hua_type, 0)
                    for n in core_group:
                        dan_weights[n] = dan_weights.get(n, 30) + mult
        
        # 如果胆码组为空, 用五行号码补充
        if not core_group:
            ref_wx = ZHI_WX.get(palace_idx, '土')
            core_group = list(WX_POS_NUMS.get(ref_wx, []))
            for n in core_group:
                dan_weights[n] = 20
        
        return core_group, dan_weights, dan_count

    # ==================== V211 模块2: 星曜聚能 ====================
    def compute_star_energy_scores(self, ziwei, focus_palace=None):
        """
        星曜聚能: 计算每个前区号码的星曜能量分
        focus_palace: 聚焦宫位索引(可选), 用于5宫视角加权
        返回: {号码: 能量分}
        """
        all_stars = ziwei['all_stars']
        palace_info = ziwei['palace_info']
        sihua = ziwei['sihua']
        
        star_energy = {n: 0.0 for n in range(1, 36)}
        
        for star, pos_dz in all_stars.items():
            governed = STAR_GOVERNED.get(star, [])
            if not governed:
                continue
            
            # 星曜基础能量
            palace_data = palace_info.get(pos_dz, {})
            base_energy = palace_data.get('total_energy', 0) * 2.0
            star_luck = STAR_LUCK.get(star, 0) * 1.5
            
            # 宫位权重
            pos_idx = DIZHI_NUM[pos_dz] - 1
            palace_weight = 1.0
            if focus_palace is not None:
                if pos_idx == focus_palace:
                    palace_weight = 2.0  # 聚焦宫位内星曜权重x2
                elif pos_idx in SANFANG_MAP.get(focus_palace, []):
                    palace_weight = 1.5  # 三合宫位星曜权重x1.5
                elif pos_idx == SIZHENG_MAP.get(focus_palace, -1):
                    palace_weight = 1.2  # 对宫星曜权重x1.2
            
            # 四化影响
            hua_mult = 1.0
            for hua_type, hua_star in sihua.items():
                if hua_star == star:
                    hua_mult = {'禄': 3.0, '权': 2.5, '科': 2.0, '忌': 0.0}.get(hua_type, 1.0)
            
            # 星曜组合加成
            combo_bonus = 0.0
            for other_star, other_pos in all_stars.items():
                if other_star != star:
                    key = (star, other_star)
                    key_rev = (other_star, star)
                    if key in STAR_COMBOS:
                        combo_bonus += STAR_COMBOS[key] * 0.5
                    elif key_rev in STAR_COMBOS:
                        combo_bonus += STAR_COMBOS[key_rev] * 0.5
            
            # 分配给管辖号码
            star_energy_per_num = (base_energy * palace_weight + star_luck + combo_bonus) * hua_mult
            for n in governed:
                star_energy[n] += star_energy_per_num
        
        # 归一化到0-100
        if star_energy:
            max_e = max(star_energy.values())
            if max_e > 0:
                for n in star_energy:
                    star_energy[n] = (star_energy[n] / max_e) * 100.0
        
        return star_energy

    # ==================== V211 模块3: 四化池 ====================
    def get_sihua_pools(self, ziwei):
        """
        四化定方向: 计算禄权科忌四级池
        返回: {禄池: [号码], 权池: [号码], 科池: [号码], 忌池: [号码]}
        """
        sihua = ziwei.get('sihua', {})
        all_stars = ziwei.get('all_stars', {})
        palace_info = ziwei.get('palace_info', {})
        
        pools = {'禄': [], '权': [], '科': [], '忌': []}
        pool_extended = {'禄': [], '权': [], '科': [], '忌': []}
        
        for hua_type, hua_star in sihua.items():
            if hua_star in all_stars:
                hua_dz = all_stars[hua_star]
                hua_idx = DIZHI_NUM[hua_dz] - 1
                
                # 主池: 四化宫位对应号码组
                main_nums = list(DIZHI_NUM_GROUP.get(hua_dz, []))
                pools[hua_type] = main_nums
                pool_extended[hua_type] = list(main_nums)
                
                # 扩展池: 三合宫位
                for sf_idx in SANFANG_MAP.get(hua_idx, []):
                    sf_dz = DI_ZHI[sf_idx]
                    sf_nums = DIZHI_NUM_GROUP.get(sf_dz, [])
                    pool_extended[hua_type].extend(sf_nums)
        
        # 去重
        for k in pools:
            pools[k] = list(set(pools[k]))
            pool_extended[k] = list(set(pool_extended[k]))
        
        return pools, pool_extended

    # ==================== V211 模块4: 纯紫薇后区评分 ====================
    def score_back_pure_ziwei(self, ziwei):
        """
        纯紫薇后区评分: 12宫位能量直接决定后区号码
        返回: [(分, [b1,b2]), ...]
        """
        palace_info = ziwei['palace_info']
        sihua = ziwei['sihua']
        all_stars = ziwei['all_stars']
        ming_zhi = ziwei['ming_zhi_idx']
        shen_zhi = ziwei['shen_zhi_idx']
        
        # 单号评分
        single_scores = []
        for bn in range(1, 13):
            dz = BACK_ZHI[bn]
            pi = palace_info.get(dz, {})
            idx = bn - 1
            
            s = pi.get('total_energy', 0) * 3.0
            s += pi.get('star_energy', 0) * 2.0
            s += pi.get('combo_energy', 0) * 2.5
            s += pi.get('sanfang_energy', 0) * 1.5
            s += pi.get('luck_energy', 0) * 1.0
            
            # 命宫/身宫加成
            if idx == ming_zhi: s += 15.0
            if idx == shen_zhi: s += 10.0
            if idx in SANFANG_MAP.get(ming_zhi, []): s += 5.0
            if idx == SIZHENG_MAP.get(ming_zhi, -1): s += 3.0
            
            # 四化加成
            for hua_type, hua_star in sihua.items():
                if hua_star in all_stars:
                    hua_dz = all_stars[hua_star]
                    hua_idx = DIZHI_NUM[hua_dz] - 1
                    if idx == hua_idx:
                        s += {'禄': 20.0, '权': 15.0, '科': 10.0, '忌': -5.0}.get(hua_type, 0)
                    elif idx in SANFANG_MAP.get(hua_idx, []):
                        s += {'禄': 8.0, '权': 5.0, '科': 3.0, '忌': -2.0}.get(hua_type, 0)
            
            # 星曜组合加成
            stars_in = pi.get('stars', [])
            combo_energy = compute_star_combo_energy(stars_in)
            s += combo_energy * 2.0
            
            single_scores.append((s, bn))
        
        single_scores.sort(key=lambda x: -x[0])
        
        # 组合评分
        scored = []
        for bp in ALL_BACK_PAIRS:
            b1, b2 = bp
            s1 = single_scores[b1-1][0]
            s2 = single_scores[b2-1][0]
            s = s1 + s2
            
            # 两宫五行关系
            wx1 = ZHI_WX.get(b1-1, '')
            wx2 = ZHI_WX.get(b2-1, '')
            rel = get_wuxing_relation(wx1, wx2)
            if rel == '比和': s += 10.0
            elif rel in ('生', '被生'): s += 6.0
            elif rel in ('克', '被克'): s += -3.0
            
            # 星曜跨宫联动
            dz1 = BACK_ZHI[b1]; dz2 = BACK_ZHI[b2]
            stars1 = palace_info.get(dz1, {}).get('stars', [])
            stars2 = palace_info.get(dz2, {}).get('stars', [])
            for star1 in stars1:
                for star2 in stars2:
                    if star1 != star2:
                        key = (star1, star2); key_rev = (star2, star1)
                        if key in STAR_COMBOS: s += STAR_COMBOS[key] * 2.0
                        elif key_rev in STAR_COMBOS: s += STAR_COMBOS[key_rev] * 2.0
            
            # 至少一个在四化宫
            for hua_type, hua_star in sihua.items():
                if hua_star in all_stars:
                    hua_idx = DIZHI_NUM[all_stars[hua_star]] - 1
                    if (b1-1) == hua_idx or (b2-1) == hua_idx:
                        s += {'禄': 15.0, '权': 10.0, '科': 6.0, '忌': -3.0}.get(hua_type, 0)
            
            scored.append((s, list(bp)))
        
        scored.sort(key=lambda x: -x[0])
        return scored

    # ==================== V211 模块5: 按视角选择后区 ====================
    def select_back_by_perspective(self, persp_idx, back_scores, ziwei):
        """
        按宫位视角选择后区组合
        persp_idx: 宫位索引
        back_scores: 后区评分列表
        ziwei: 紫薇命盘
        """
        palace_info = ziwei['palace_info']
        ming_zhi = ziwei['ming_zhi_idx']
        
        # 主码: 视角宫位对应的后区号码
        main_back = persp_idx + 1
        
        # 副码候选: 三合宫位对应的后区号码
        secondary_candidates = []
        for sf_idx in SANFANG_MAP.get(persp_idx, []):
            secondary_candidates.append(sf_idx + 1)
        # 对宫
        sz_idx = SIZHENG_MAP.get(persp_idx, (persp_idx + 6) % 12)
        secondary_candidates.append(sz_idx + 1)
        
        # 从back_scores中找包含主码且分数最高的组合
        candidates_with_main = [(s, bp) for s, bp in back_scores if main_back in bp]
        if candidates_with_main:
            # 优先选副码在secondary_candidates中的
            best_pair = None
            best_score = -999
            for s, bp in candidates_with_main:
                other = bp[0] if bp[1] == main_back else bp[1]
                bonus = 5.0 if other in secondary_candidates else 0.0
                if s + bonus > best_score:
                    best_score = s + bonus
                    best_pair = bp
            if best_pair:
                return best_pair
        
        # 回退: 从back_scores取top1
        if back_scores:
            return back_scores[0][1]
        return [1, 2]

    # ==================== V211 模块6: 候选池构建 ====================
    def build_candidate_pool(self, star_energy, core_nums, dan_weights, dan_count,
                             sihua_pools, sihua_pools_ext, perspective_name):
        """
        构建候选池: 星曜能量 + 命宫定胆 + 四化调制
        """
        sihua_pool, sihua_pool_ext = sihua_pools, sihua_pools_ext
        
        # 综合评分
        all_scores = {}
        for n in range(1, 36):
            s = 0.0
            
            # 1. 星曜能量 (基础分)
            s += star_energy.get(n, 0) * 1.0
            
            # 2. 命宫定胆分
            s += dan_weights.get(n, 0)
            
            # 3. 四化调制
            hua_mult = 1.0
            if n in sihua_pool.get('禄', []):
                hua_mult = 3.0
            elif n in sihua_pool.get('权', []):
                hua_mult = 2.5
            elif n in sihua_pool.get('科', []):
                hua_mult = 2.0
            elif n in sihua_pool.get('忌', []):
                hua_mult = 0.0  # 排除忌池
            
            # 扩展池半效
            if hua_mult == 1.0:
                if n in sihua_pool_ext.get('禄', []):
                    hua_mult = 1.5
                elif n in sihua_pool_ext.get('权', []):
                    hua_mult = 1.3
                elif n in sihua_pool_ext.get('科', []):
                    hua_mult = 1.2
                elif n in sihua_pool_ext.get('忌', []):
                    hua_mult = 0.3
            
            s *= hua_mult
            
            all_scores[n] = s
        
        return all_scores

    # ==================== V211 模块7: 组合优化 ====================
    def score_combos_v211(self, all_scores, core_group, dan_count, ziwei, window, perspective_name):
        """
        组合优化: 从候选号码中选出最优5码组合
        """
        from itertools import combinations
        
        # 排序号码
        ranked = sorted(all_scores.items(), key=lambda x: -x[1])
        
        # 候选池: 星曜能量top20 + 胆码组(去重)
        top_candidates = set()
        for n, s in ranked[:20]:
            top_candidates.add(n)
        for n in core_group:
            top_candidates.add(n)
        candidates = sorted(top_candidates)
        
        # 排除忌池号码(四化分=0)
        excluded = {n for n, s in all_scores.items() if s <= 0}
        candidates = [n for n in candidates if n not in excluded]
        
        if len(candidates) < 5:
            # 补充: 未排除的top号码
            for n, s in ranked:
                if n not in candidates and n not in excluded:
                    candidates.append(n)
                    if len(candidates) >= 10:
                        break
        
        # 五行局跨度
        wxju = ziwei['wuxing_ju_num']
        min_span, max_span = WXJU_SPAN.get(wxju, (5, 20))
        
        # 历史共现(近20期)
        recent_combos = {}
        for _, _, f, _ in window[-20:]:
            ft = tuple(sorted(f))
            recent_combos[ft] = recent_combos.get(ft, 0) + 1
        
        # 枚举组合
        scored = []
        for combo in combinations(candidates, 5):
            combo = sorted(combo)
            s = 0.0
            
            # 1. 号码分总和 (40%)
            num_sum = sum(all_scores.get(n, 0) for n in combo)
            s += num_sum * 0.4
            
            # 2. 胆码强制约束
            dan_hit = len(set(combo) & set(core_group))
            required_dan = min(dan_count, len(core_group))
            if dan_hit >= required_dan:
                s += 50.0  # 胆码达标奖励
            elif dan_hit > 0:
                s += 20.0 * dan_hit
            else:
                s -= 30.0  # 无胆码惩罚
            
            # 3. 五行均衡 (20%)
            combo_wx = set()
            for n in combo:
                wx = WX_F_REV.get(n, '')
                if wx: combo_wx.add(wx)
            wx_count = len(combo_wx)
            if wx_count >= 4:
                s += 30.0
            elif wx_count == 3:
                s += 20.0
            elif wx_count <= 1:
                s -= 15.0
            
            # 4. 跨度匹配 (15%)
            span = combo[-1] - combo[0]
            if min_span <= span <= max_span:
                s += 25.0
            elif span < min_span:
                s -= 10.0
            else:
                s -= 5.0
            
            # 5. 位置多样性 (15%)
            positions = set()
            for n in combo:
                for yi, rr in YR.items():
                    if n in rr:
                        positions.add(yi)
                        break
            if len(positions) >= 5:
                s += 25.0
            elif len(positions) == 4:
                s += 15.0
            elif len(positions) >= 3:
                s += 8.0
            
            # 6. 历史共现 (10%)
            ct = tuple(combo)
            for hc, freq in recent_combos.items():
                overlap = len(set(ct) & set(hc))
                if overlap >= 4:
                    s += freq * 10.0
                elif overlap == 3:
                    s += freq * 3.0
            
            # 7. 连号惩罚
            penalty = 0
            for i in range(4):
                if combo[i+1] - combo[i] == 1:
                    penalty -= 8.0
                elif combo[i+1] - combo[i] == 2:
                    penalty -= 3.0
            intervals = [combo[i+1] - combo[i] for i in range(4)]
            avg_interval = sum(intervals) / 4
            if avg_interval < 2.5:
                penalty -= 10.0
            elif avg_interval > 18:
                penalty -= 5.0
            s += penalty
            
            # 8. 视角宫位星曜管辖号码奖励
            # 已通过star_energy内置
            
            scored.append((s, combo))
        
        if not scored:
            # 回退: 取top5
            return sorted(candidates[:5])
        
        scored.sort(key=lambda x: -x[0])
        
        # 去重
        top = []
        seen = []
        for score, combo in scored:
            cs = set(combo)
            if any(len(cs & s) >= 4 for s in seen):
                continue
            top.append(combo)
            seen.append(cs)
            if len(top) >= 1:
                break
        
        return top[0] if top else sorted(candidates[:5])

    # ==================== V211 预测 ====================
    def predict_5sets(self, window, date, period, **kw):
        """
        V211 5注预测 — 紫薇命宫定胆·星曜聚能·四化暴击·五宫五注
        ======================================================
        《紫微斗数全书》:"星曜布列，宫垣分野，命身所主，四化流转。"

        核心:
        1. 命宫定胆: 命宫地支+五行局 → 确定核心胆码(硬性约束)
        2. 星曜聚能: 26颗星曜管辖号码 → 星曜能量排序候选池
        3. 四化暴击: 禄权科忌四级池 → 直接决定号码方向
        4. 纯紫薇后区: 12宫位能量 → 纯紫薇后区评分(无数据干扰)
        5. 五宫五注: 命宫/财帛/官禄/迁移/福德 → 5个不同视角生成5注
        """
        hi = self.analyze_hexagram(date)
        ziwei = compute_ziwei(date)
        
        # 四化池
        sihua_pools, sihua_pools_ext = self.get_sihua_pools(ziwei)
        
        # 星曜全局能量(无聚焦)
        global_star_energy = self.compute_star_energy_scores(ziwei)
        
        # 纯紫薇后区评分
        back_scores = self.score_back_pure_ziwei(ziwei)
        
        tickets = []
        seen_fronts = set()
        
        for persp_idx, persp_name, main_back_palace, alt_back_palace, dan_offset in PERSPECTIVES:
            # 1. 命宫定胆(以该宫位为视角)
            core_group, dan_weights, base_dan_count = self.get_palace_core_numbers(persp_idx, ziwei)
            dan_count = max(1, min(5, base_dan_count + dan_offset))
            
            # 2. 星曜聚能(以该宫位为聚焦中心)
            star_energy = self.compute_star_energy_scores(ziwei, focus_palace=persp_idx)
            
            # 3. 四化调制 → 候选池
            all_scores = self.build_candidate_pool(
                star_energy, core_group, dan_weights, dan_count,
                sihua_pools, sihua_pools_ext, persp_name
            )
            
            # 4. 组合优化
            best_combo = self.score_combos_v211(
                all_scores, core_group, dan_count, ziwei, window, persp_name
            )
            
            # 5. 后区选择
            back_pair = self.select_back_by_perspective(persp_idx, back_scores, ziwei)
            
            tickets.append({
                'front': sorted(best_combo),
                'back': back_pair,
                'strategy': f'V211-{persp_name}',
                'perspective': persp_idx,
                'core_group': core_group
            })
        
        # 去重: 若前区重叠>=3, 替换为下一候选
        for i, t in enumerate(tickets):
            ft = tuple(t['front'])
            if ft in seen_fronts:
                # 尝试用该视角的次级组合
                persp_idx = t['perspective']
                # 重新用全局星曜能量评分
                all_scores = self.build_candidate_pool(
                    global_star_energy, t['core_group'], {}, 2,
                    sihua_pools, sihua_pools_ext, t['strategy']
                )
                ranked = sorted(all_scores.items(), key=lambda x: -x[1])
                candidates = [n for n, s in ranked[:12]]
                # 找不同组合
                from itertools import combinations
                best_alt = None
                for combo in combinations(candidates, 5):
                    combo = sorted(combo)
                    ct = tuple(combo)
                    if ct not in seen_fronts:
                        best_alt = combo
                        break
                if best_alt:
                    tickets[i]['front'] = sorted(best_alt)
                    tickets[i]['strategy'] = f'V211-{t["strategy"]}(替换)'
            seen_fronts.add(tuple(t['front']))
        
        return {
            'period': period, 'date': list(date), 'model': 'V211',
            'hexagram': hi['hexagram'],
            'tickets': tickets[:5]
        }

    def backtest_5sets(self):
        """5注/期回测"""
        ws = 25; n = len(self.draws); tt=0; pc=Counter(); all_r=[]; tfh=tbh=0
        for i in range(ws, n):
            w = self.draws[:i]; t = self.draws[i]; per, date, af, ab = t
            sys.stdout.write(f"  {per}..."); sys.stdout.flush()
            try: pred = self.predict_5sets(w, date, per)
            except Exception as e:
                print(f"  {per} 错误: {e}")
                import traceback; traceback.print_exc()
                continue
            bf=bb=bpl=0; bpr='无奖'; tr=[]
            for ticket in pred['tickets']:
                pf=ticket['front']; pb=ticket['back']
                fm=sorted(set(pf)&set(af)); bm=sorted(set(pb)&set(ab))
                nf=len(fm); nb=len(bm); tt+=1; tfh+=nf; tbh+=nb
                if nf>bf: bf=nf
                if nb>bb: bb=nb
                pl=0; pn='无奖'
                if nf==5 and nb==2: pl=1; pn='一等奖'
                elif nf==5 and nb==1: pl=2; pn='二等奖'
                elif nf==5 and nb==0: pl=3; pn='三等奖'
                elif nf==4 and nb==2: pl=4; pn='四等奖'
                elif nf==4 and nb==1: pl=5; pn='五等奖'
                elif nf==3 and nb==2: pl=6; pn='六等奖'
                elif nf==4 and nb==0: pl=7; pn='七等奖'
                elif (nf==3 and nb==1) or (nf==2 and nb==2): pl=8; pn='八等奖'
                elif (nf==3 and nb==0) or (nf==1 and nb==2) or (nf==2 and nb==1) or (nf==0 and nb==2): pl=9; pn='九等奖'
                if pl>0 and (bpl==0 or pl<bpl): bpl=pl; bpr=pn
                tr.append({'front_pred':pf,'back_pred':pb,'front_hit':list(fm),'back_hit':list(bm),'front_hit_n':nf,'back_hit_n':nb,'prize_level':pl,'prize_name':pn,'strategy':ticket.get('strategy','')})
            if bpl>0: pc[bpl]+=1
            all_r.append({'period':per,'date':list(date),'actual_front':af,'actual_back':ab,'best_hits':(bf,bb),'best_prize':bpl,'best_prize_name':bpr,'has_prize':bpl>0,'has_3plus':bf>=3,'has_back2':bb==2,'front_hits':sum(t['front_hit_n'] for t in tr),'back_hits':sum(t['back_hit_n'] for t in tr),'tickets':tr,'hexagram':pred.get('hexagram',''),'yong_shen':pred.get('yong_shen',''),'ti_yong_rel':pred.get('ti_yong_rel','')})
        np_=len(all_r); af_=round(tfh/tt,4) if tt>0 else 0; ab_=round(tbh/tt,4) if tt>0 else 0
        pc_={}
        for lv in range(1,10): pc_[str(lv)]=pc.get(lv,0)
        pc_['无奖']=np_-sum(pc.values())
        fh={str(k):sum(1 for r in all_r if r['best_hits'][0]==k) for k in range(6)}
        bh={str(k):sum(1 for r in all_r if r['best_hits'][1]==k) for k in range(3)}
        f3t=sum(1 for r in all_r if r['best_hits'][0]>=3)
        f4t=sum(1 for r in all_r if r['best_hits'][0]>=4)
        b2t=sum(1 for r in all_r if r['best_hits'][1]==2)
        f3b2=sum(1 for r in all_r if r['best_hits'][0]>=3 and r['best_hits'][1]==2)
        summary={'total_periods':np_,'total_tickets':tt,'avg_front_hits_per_ticket':af_,'avg_back_hits_per_ticket':ab_,'front_hit_period_distribution':fh,'back_hit_period_distribution':bh,'front3plus_tickets':f3t,'front4plus_tickets':f4t,'back2_tickets':b2t,'front3plus_back2_periods':f3b2,'prize_counts':pc_}
        return {'summary':summary,'results':all_r,'prize_counts':pc,'period_prizes':{}}


if __name__=='__main__':
    with open('/workspace/all_draws_complete.json') as f: data=json.load(f)
    draws=[(d['period'],tuple(d['date']),d['front'],d['back']) for d in data]
    print(f"加载 {len(draws)} 期数据")
    p=DltV211(); p.load(draws)
    print("\n"+"="*70)
    print("V211 = 紫薇命宫定胆·星曜聚能·四化暴击·五宫五注")
    print("="*70)
    print("核心创新: 紫薇斗数核心驱动选号(100%紫薇, 0%数据共现)")
    print("命宫定胆: 命宫地支+五行局 → 确定核心胆码(硬性约束)")
    print("星曜聚能: 26颗星曜管辖号码 → 星曜能量排序候选池")
    print("四化暴击: 禄权科忌四级池 → 直接决定号码方向")
    print("纯紫薇后区: 12宫位能量 → 纯紫薇后区评分(无数据干扰)")
    print("五宫五注: 命宫/财帛/官禄/迁移/福德 → 5个不同视角")
    print("="*70)
    print("策略1(1注): 命宫视角 — 稳健均衡, 全局覆盖")
    print("策略2(1注): 财帛视角 — 进取偏大, 财星优先")
    print("策略3(1注): 官禄视角 — 规整有序, 官星优先")
    print("策略4(1注): 迁移视角 — 灵活多变, 变动星优先")
    print("策略5(1注): 福德视角 — 机遇型, 福星优先")
    print("5注/期 — 命宫定胆! 星曜聚能! 四化暴击! 五宫五注!")
    print("="*70)
    r=p.backtest_5sets()
    with open('/workspace/batch_v211_5sets_results.json','w',encoding='utf-8') as f: json.dump(r,f,ensure_ascii=False,indent=2)
    s=r['summary']
    print("\n"+"="*70); print("V211 关键指标"); print("="*70)
    print(f"回测期数: {s['total_periods']}"); print(f"总注数: {s['total_tickets']}")
    print(f"平均前区命中/注: {s['avg_front_hits_per_ticket']}"); print(f"平均后区命中/注: {s['avg_back_hits_per_ticket']}")
    print(f"前区3+命中期数: {s['front3plus_tickets']}"); print(f"前区4+命中期数: {s['front4plus_tickets']}")
    print(f"后区2命中期数: {s['back2_tickets']}"); print(f"前区3+后区2: {s['front3plus_back2_periods']}")
    print()
    print("前区命中分布(期):")
    for k in ['0','1','2','3','4','5']: print(f"  命中{k}个: {s['front_hit_period_distribution'].get(k,0)}期")
    print("后区命中分布(期):")
    for k in ['0','1','2']: print(f"  命中{k}个: {s['back_hit_period_distribution'].get(k,0)}期")
    print()
    print("奖项统计:")
    pn={1:'一等奖',2:'二等奖',3:'三等奖',4:'四等奖',5:'五等奖',6:'六等奖',7:'七等奖',8:'八等奖',9:'九等奖'}
    for lv in range(1,10):
        cnt=s['prize_counts'].get(str(lv),0)
        if cnt>0: print(f"  {pn[lv]}: {cnt}次")
    print(f"  无奖: {s['prize_counts'].get('无奖',0)}期")
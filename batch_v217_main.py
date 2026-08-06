#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V217 — 紫薇多策略并行·50注超大覆盖
===================================================================

【V217 核心架构】
5个独立紫薇策略，每个策略选10注，共50注/期。
即使某个策略不准，其他策略可能补上。

策略1: 命宫定胆策略 — 命宫+身宫+三合宫号码为核心池，命宫/身宫权重翻倍
策略2: 四化暴击策略 — 化禄/化权/化科号码获得暴击权重，化忌号码排除
策略3: 星曜亮度策略 — 星曜庙旺(亮度≥2)的宫位号码获得高权重
策略4: 三方四正策略 — 三合宫+对宫的能量叠加作为评分基础
策略5: 数据驱动策略 — 以近期数据为主，紫薇评分仅作为微调

《孙子兵法》:"故善战者，立于不败之地，而不失敌之败也。"
================================================================================
"""
import json, math, sys, random, itertools
from collections import Counter

# ==================== 五行系统 ====================
WX_SHENG = {'金':'水','水':'木','木':'火','火':'土','土':'金'}
WX_KE = {'金':'木','木':'土','土':'水','水':'火','火':'金'}
ALL_WX = ['金','木','水','火','土']
BAGUA = {1:'乾',2:'兑',3:'离',4:'震',5:'巽',6:'坎',7:'艮',8:'坤'}
BAGUA_WX = {'乾':'金','兑':'金','离':'火','震':'木','巽':'木','坎':'水','艮':'土','坤':'土'}
WX_F = {'金':[7,8,17,18,27,28],'木':[1,2,11,12,21,22,31,32],'水':[9,10,19,20,29,30],'火':[3,4,13,14,23,24,33,34],'土':[5,6,15,16,25,26,35]}
WX_F_REV = {}
for w,nums in WX_F.items():
    for n in nums: WX_F_REV[n] = w
WX_B = {'金':[7,8],'木':[1,2,11,12],'水':[9,10],'火':[3,4],'土':[5,6]}
WX_B_REV = {}
for w,nums in WX_B.items():
    for n in nums: WX_B_REV[n] = w
MONTH_WX_STATE = {1:{'木':'旺','火':'相','水':'休','金':'囚','土':'死'},2:{'木':'旺','火':'相','水':'休','金':'囚','土':'死'},3:{'土':'旺','金':'相','火':'休','木':'囚','水':'死'},4:{'火':'旺','土':'相','木':'休','水':'囚','金':'死'},5:{'火':'旺','土':'相','木':'休','水':'囚','金':'死'},6:{'土':'旺','金':'相','火':'休','木':'囚','水':'死'},7:{'金':'旺','水':'相','土':'休','火':'囚','木':'死'},8:{'金':'旺','水':'相','土':'休','火':'囚','木':'死'},9:{'土':'旺','金':'相','火':'休','木':'囚','水':'死'},10:{'水':'旺','木':'相','金':'休','土':'囚','火':'死'},11:{'水':'旺','木':'相','金':'休','土':'囚','火':'死'},12:{'土':'旺','金':'相','火':'休','木':'囚','水':'死'}}
WX_STATE_VAL = {'旺':0.30,'相':0.15,'休':0.0,'囚':-0.10,'死':-0.20}
ALL_BACK_PAIRS = [(i,j) for i in range(1,13) for j in range(i+1,13)]
SHI_YING_MAP = {1:4,2:5,3:6,4:1,5:2,6:3}
HEX_NAMES = {}
for u,l,n in [('乾','乾','乾为天'),('坤','坤','坤为地'),('坎','坎','坎为水'),('离','离','离为火'),('震','震','震为雷'),('巽','巽','巽为风'),('艮','艮','艮为山'),('兑','兑','兑为泽'),('乾','坎','天水讼'),('坎','乾','水天需'),('乾','离','天火同人'),('离','乾','火天大有'),('乾','震','天雷无妄'),('震','乾','雷天大壮'),('乾','巽','天风姤'),('巽','乾','风天小畜'),('乾','艮','天山遁'),('艮','乾','山天大畜'),('乾','兑','天泽履'),('兑','乾','泽天夬'),('坤','坎','地水师'),('坎','坤','水地比'),('坤','离','地火明夷'),('离','坤','火地晋'),('坤','震','地雷复'),('震','坤','雷地豫'),('坤','巽','地风升'),('巽','坤','风地观'),('坤','艮','地山谦'),('艮','坤','山地剥'),('坤','兑','地泽临'),('兑','坤','泽地萃'),('坎','离','水火既济'),('离','坎','火水未济'),('坎','震','水雷屯'),('震','坎','雷水解'),('坎','巽','水风井'),('巽','坎','风水涣'),('坎','艮','水山蹇'),('艮','坎','山水蒙'),('坎','兑','水泽节'),('兑','坎','泽水困'),('离','震','火雷噬嗑'),('震','离','雷火丰'),('离','巽','火风鼎'),('巽','离','风火家人'),('离','艮','火山旅'),('艮','离','山火贲'),('离','兑','火泽睽'),('兑','离','泽火革'),('震','巽','雷风恒'),('巽','震','风雷益'),('震','艮','雷山小过'),('艮','震','山雷颐'),('震','兑','雷泽归妹'),('兑','震','泽雷随'),('巽','艮','风山渐'),('艮','巽','山风蛊'),('巽','兑','风泽中孚'),('兑','巽','泽风大过'),('艮','兑','山泽损'),('兑','艮','泽山咸')]: HEX_NAMES[(u,l)] = n

# ==================== 五运六气 ====================
WUYUN = {0:'金运太过',1:'金运不及',2:'水运太过',3:'水运不及',4:'木运太过',5:'木运不及',6:'火运太过',7:'火运不及',8:'土运太过',9:'土运不及'}
LIUQI = {0:'厥阴风木',1:'少阴君火',2:'少阳相火',3:'太阴湿土',4:'阳明燥金',5:'太阳寒水'}

# ==================== 深度紫薇斗数引擎 ====================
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

# V213 新增: 星曜管辖号码映射
STAR_GOVERNED = {
    '紫微': [5, 6, 15, 16, 25, 26, 35],
    '天机': [1, 2, 11, 12, 21, 22, 31, 32],
    '太阳': [3, 4, 13, 14, 23, 24, 33, 34],
    '武曲': [7, 8, 17, 18, 27, 28],
    '天同': [9, 10, 19, 20, 29, 30],
    '廉贞': [3, 4, 13, 14, 23, 24, 33, 34],
    '天府': [5, 6, 15, 16, 25, 26, 35],
    '太阴': [9, 10, 19, 20, 29, 30],
    '贪狼': [1, 2, 11, 12, 21, 22, 31, 32],
    '巨门': [9, 10, 19, 20, 29, 30],
    '天相': [9, 10, 19, 20, 29, 30],
    '天梁': [5, 6, 15, 16, 25, 26, 35],
    '七杀': [7, 8, 17, 18, 27, 28],
    '破军': [7, 8, 17, 18, 27, 28],
    '文昌': [7, 8, 17, 18, 27, 28],
    '文曲': [9, 10, 19, 20, 29, 30],
    '左辅': [5, 6, 15, 16, 25, 26, 35],
    '右弼': [9, 10, 19, 20, 29, 30],
    '禄存': [5, 6, 15, 16, 25, 26, 35],
    '擎羊': [7, 8, 17, 18, 27, 28],
    '陀罗': [7, 8, 17, 18, 27, 28],
    '火星': [3, 4, 13, 14, 23, 24, 33, 34],
    '铃星': [3, 4, 13, 14, 23, 24, 33, 34],
    '天马': [3, 4, 13, 14, 23, 24, 33, 34],
}

DIZHI_NUM_GROUP = {
    '子': [9, 10, 19, 20, 29, 30],
    '丑': [5, 6, 15, 16, 25, 26],
    '寅': [1, 2, 11, 12, 21, 22, 31, 32],
    '卯': [1, 2, 11, 12, 21, 22, 31, 32],
    '辰': [5, 6, 15, 16, 25, 26],
    '巳': [3, 4, 13, 14, 23, 24, 33, 34],
    '午': [3, 4, 13, 14, 23, 24, 33, 34],
    '未': [5, 6, 15, 16, 25, 26],
    '申': [7, 8, 17, 18, 27, 28],
    '酉': [7, 8, 17, 18, 27, 28],
    '戌': [5, 6, 15, 16, 25, 26],
    '亥': [9, 10, 19, 20, 29, 30],
}

# V213: 五宫视角定义
V213_PERSPECTIVES = [
    (0, '命宫', 0, 0, 2),
    (4, '财帛', 4, 1, 2),
    (8, '官禄', 8, 2, 2),
    (6, '迁移', 6, 3, 1),
    (10, '福德', 10, 4, 1),
]

# ==================== V214 新增: 星曜亮度系统(庙旺利陷) ====================
# 庙:3, 旺:2, 得:1, 利:0.5, 平:0, 不:-0.5, 陷:-1
STAR_BRIGHTNESS = {
    '紫微': {'寅':3,'卯':2,'辰':1,'巳':0.5,'午':3,'未':2,'申':0.5,'酉':1,'戌':3,'亥':2,'子':1,'丑':0.5},
    '天机': {'寅':2,'卯':3,'辰':1,'巳':0.5,'午':0,'未':0.5,'申':2,'酉':3,'戌':1,'亥':0.5,'子':0.5,'丑':0},
    '太阳': {'寅':2,'卯':3,'辰':2,'巳':1,'午':3,'未':2,'申':1,'酉':0.5,'戌':0,'亥':-1,'子':-1,'丑':0},
    '武曲': {'寅':2,'卯':1,'辰':2,'巳':3,'午':2,'未':1,'申':3,'酉':2,'戌':1,'亥':0.5,'子':0.5,'丑':1},
    '天同': {'寅':2,'卯':3,'辰':2,'巳':1,'午':2,'未':1,'申':0.5,'酉':1,'戌':2,'亥':1,'子':0.5,'丑':0.5},
    '廉贞': {'寅':2,'卯':1,'辰':2,'巳':3,'午':2,'未':1,'申':2,'酉':0.5,'戌':1,'亥':0.5,'子':0.5,'丑':0.5},
    '天府': {'寅':3,'卯':2,'辰':1,'巳':2,'午':3,'未':2,'申':1,'酉':2,'戌':3,'亥':2,'子':1,'丑':0.5},
    '太阴': {'寅':1,'卯':3,'辰':2,'巳':1,'午':0,'未':1,'申':2,'酉':3,'戌':2,'亥':1,'子':0.5,'丑':0.5},
    '贪狼': {'寅':2,'卯':1,'辰':2,'巳':3,'午':2,'未':1,'申':0.5,'酉':0.5,'戌':1,'亥':0.5,'子':0.5,'丑':0.5},
    '巨门': {'寅':2,'卯':1,'辰':2,'巳':3,'午':2,'未':1,'申':0.5,'酉':0.5,'戌':1,'亥':0.5,'子':0.5,'丑':0.5},
    '天相': {'寅':2,'卯':1,'辰':2,'巳':3,'午':2,'未':1,'申':0.5,'酉':0.5,'戌':1,'亥':0.5,'子':0.5,'丑':0.5},
    '天梁': {'寅':2,'卯':1,'辰':2,'巳':3,'午':2,'未':1,'申':0.5,'酉':0.5,'戌':1,'亥':0.5,'子':0.5,'丑':0.5},
    '七杀': {'寅':2,'卯':1,'辰':2,'巳':3,'午':2,'未':1,'申':0.5,'酉':0.5,'戌':1,'亥':0.5,'子':0.5,'丑':0.5},
    '破军': {'寅':2,'卯':1,'辰':2,'巳':3,'午':2,'未':1,'申':0.5,'酉':0.5,'戌':1,'亥':0.5,'子':0.5,'丑':0.5},
}

# ==================== V214 新增: 号码到地支映射 ====================
NUM_TO_DIZHI = {}
for dz, nums in DIZHI_NUM_GROUP.items():
    for n in nums:
        if n not in NUM_TO_DIZHI:
            NUM_TO_DIZHI[n] = []
        NUM_TO_DIZHI[n].append(dz)


# ==================== 函数: 紫薇斗数计算 ====================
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


# ==================== V214 新增: 大限计算 ====================
def get_great_limit(ming_zhi, wuxing_ju_num, age=30):
    """
    计算大限起始宫位和年限
    阳男阴女顺行，阴男阳女逆行
    五行局决定大限年数: 水二局2年, 木三局3年, 金四局4年, 土五局5年, 火六局6年
    """
    limit_years = wuxing_ju_num
    direction = 1  # 1=顺行, -1=逆行
    start_palace = ming_zhi
    age_offset = age // limit_years
    current_palace = (start_palace + age_offset * direction) % 12
    age_in_limit = age % limit_years
    return {
        'limit_years': limit_years,
        'start_palace': start_palace,
        'current_palace': current_palace,
        'age_in_limit': age_in_limit,
        'direction': direction,
    }


# ==================== V214: 紫薇深度全息评分函数 ====================
def score_number_v214(n, ziwei, gan_zhi, window):
    """
    对单个前区号码进行紫薇深度全息评分
    评分维度:
    1. 宫位能量分: 号码所属地支宫位的总能量
    2. 星曜亮度分: 宫位中星曜的庙旺利陷亮度
    3. 四化暴击分: 禄权科忌的暴击加成/扣减
    4. 命宫身宫分: 命宫身宫所在宫位加成
    5. 三方四正分: 三合宫和对宫的间接能量
    6. 位置分布分: 号码位置对应的宫位能量
    7. 数据共现分: 近30期共现频率微调
    """
    score = 0.0

    # 1. 号码所属地支
    dizhis = NUM_TO_DIZHI.get(n, [])

    # 2. 宫位能量分
    for dz in dizhis:
        pi = ziwei['palace_info'].get(dz, {})
        score += pi.get('total_energy', 0) * 2.0
        score += pi.get('star_energy', 0) * 1.5

    # 3. 星曜亮度分
    for dz in dizhis:
        stars = ziwei['palace_info'].get(dz, {}).get('stars', [])
        for star in stars:
            brightness = STAR_BRIGHTNESS.get(star, {}).get(dz, 0)
            score += brightness * 3.0

    # 4. 四化暴击分
    sihua = ziwei.get('sihua', {})
    for dz in dizhis:
        stars = ziwei['palace_info'].get(dz, {}).get('stars', [])
        for star in stars:
            for hua_type, hua_star in sihua.items():
                if star == hua_star:
                    if hua_type == '禄': score += 15.0
                    elif hua_type == '权': score += 12.0
                    elif hua_type == '科': score += 10.0
                    elif hua_type == '忌': score -= 20.0

    # 5. 命宫身宫分
    ming_dz = DI_ZHI[ziwei['ming_zhi_idx']]
    shen_dz = DI_ZHI[ziwei['shen_zhi_idx']]
    if ming_dz in dizhis: score += 10.0
    if shen_dz in dizhis: score += 6.0

    # 6. 三方四正分
    for i, dz in enumerate(DI_ZHI):
        if dz in dizhis:
            # 三合宫
            for sf_idx in SANFANG_MAP.get(i, []):
                sf_dz = DI_ZHI[sf_idx]
                sf_energy = ziwei['palace_info'].get(sf_dz, {}).get('total_energy', 0)
                score += sf_energy * 0.5
            # 对宫
            sz_idx = SIZHENG_MAP.get(i, (i+6)%12)
            sz_dz = DI_ZHI[sz_idx]
            sz_energy = ziwei['palace_info'].get(sz_dz, {}).get('total_energy', 0)
            score += sz_energy * 0.3

    # 7. 位置分布分
    pos = F_NUM_POS.get(n, 1)
    palace_idx = pos - 1
    if palace_idx < 6:
        target_dz = DI_ZHI[palace_idx]
        pi = ziwei['palace_info'].get(target_dz, {})
        score += pi.get('total_energy', 0) * 0.5

    # 8. 数据共现分(微调)
    cooc = 0
    for _, _, f, _ in window[-30:]:
        if n in f:
            cooc += 1
    score += cooc * 0.5

    return score


def score_back_v214(bn, ziwei, window):
    """
    对后区号码进行紫薇深度全息评分
    """
    dz = BACK_ZHI[bn]
    pi = ziwei['palace_info'].get(dz, {})
    score = 0.0

    # 宫位能量
    score += pi.get('total_energy', 0) * 3.0
    score += pi.get('star_energy', 0) * 2.0

    # 星曜亮度
    stars = pi.get('stars', [])
    for star in stars:
        brightness = STAR_BRIGHTNESS.get(star, {}).get(dz, 0)
        score += brightness * 5.0

    # 四化
    sihua = ziwei.get('sihua', {})
    for star in stars:
        for hua_type, hua_star in sihua.items():
            if star == hua_star:
                if hua_type == '禄': score += 20.0
                elif hua_type == '权': score += 15.0
                elif hua_type == '科': score += 12.0
                elif hua_type == '忌': score -= 25.0

    # 命宫身宫
    idx = bn - 1
    if idx == ziwei['ming_zhi_idx']: score += 20.0
    if idx == ziwei['shen_zhi_idx']: score += 12.0

    # 数据频率微调
    freq = sum(1 for _, _, _, b in window[-30:] if bn in b)
    score += freq * 0.5

    return score


# ==================== V216/V217: 紫薇评分去偏函数(共用) ====================
def score_number_v216_balanced(n, ziwei, gan_zhi, window):
    """
    紫薇评分 - 去偏版
    在score_number_v214基础上增加:
    1. 五行去偏: 减去该号码五行平均评分 * 0.3
    2. 位置去偏: 减去该位置区间平均评分 * 0.2
    3. 数据共现权重提升: 从0.5提升到2.0
    4. 遗漏值权重提升: 从0.5提升到0.8
    5. 近期热号提升: 近10期出现次数 * 3.0
    """
    s = score_number_v214(n, ziwei, gan_zhi, window)

    # 1. 五行去偏: 计算该号码五行的平均评分，减去五行偏差
    wx = WX_F_REV.get(n, '土')
    wx_nums = WX_F.get(wx, [])
    wx_scores = [score_number_v214(x, ziwei, gan_zhi, window) for x in wx_nums]
    wx_avg = sum(wx_scores) / len(wx_scores) if wx_scores else 0
    s -= wx_avg * 0.3  # 减去30%的五行偏差

    # 2. 位置去偏: 计算该位置区间的平均评分
    pos = F_NUM_POS.get(n, 1)
    pos_nums = list(YR.get(pos, []))
    pos_scores = [score_number_v214(x, ziwei, gan_zhi, window) for x in pos_nums]
    pos_avg = sum(pos_scores) / len(pos_scores) if pos_scores else 0
    s -= pos_avg * 0.2  # 减去20%的位置偏差

    # 3. 数据共现权重提升
    cooc = 0
    for _, _, f, _ in window[-20:]:
        if n in f:
            cooc += 1
    s += cooc * 2.0  # 共现权重从0.5提升到2.0

    # 4. 遗漏值权重提升
    n_periods = len(window)
    miss = n_periods
    for i, (_, _, f, _) in enumerate(reversed(window)):
        if n in f:
            miss = i
            break
    s += min(miss, 20) * 0.8  # 遗漏权重从0.5提升到0.8

    # 5. 近期热号提升
    recent = sum(1 for _, _, f, _ in window[-10:] if n in f)
    s += recent * 3.0  # 近期热号权重提升

    return s


def score_number_v216_adaptive(n, ziwei, window, weights=None):
    """
    自适应权重紫薇评分
    将评分分解为9个维度，每个维度可独立加权
    """
    if weights is None:
        weights = {
            'palace_energy': 1.0,    # 宫位能量
            'star_brightness': 1.0,  # 星曜亮度
            'sihua_strike': 1.0,     # 四化暴击
            'ming_shen': 1.0,        # 命身宫
            'sanfang': 1.0,          # 三方四正
            'position': 1.0,         # 位置分布
            'cooc_data': 1.0,        # 数据共现
            'miss_value': 1.0,       # 遗漏值
            'recent_hot': 1.0,       # 近期热号
        }

    # 分解评分
    dizhis = NUM_TO_DIZHI.get(n, [])
    score_parts = {}

    # 宫位能量
    pe = 0
    for dz in dizhis:
        pi = ziwei['palace_info'].get(dz, {})
        pe += pi.get('total_energy', 0) * 2.0
        pe += pi.get('star_energy', 0) * 1.5
    score_parts['palace_energy'] = pe

    # 星曜亮度
    sb = 0
    for dz in dizhis:
        stars = ziwei['palace_info'].get(dz, {}).get('stars', [])
        for star in stars:
            brightness = STAR_BRIGHTNESS.get(star, {}).get(dz, 0)
            sb += brightness * 3.0
    score_parts['star_brightness'] = sb

    # 四化暴击
    ss = 0
    sihua = ziwei.get('sihua', {})
    for dz in dizhis:
        stars = ziwei['palace_info'].get(dz, {}).get('stars', [])
        for star in stars:
            for hua_type, hua_star in sihua.items():
                if star == hua_star:
                    if hua_type == '禄': ss += 15.0
                    elif hua_type == '权': ss += 12.0
                    elif hua_type == '科': ss += 10.0
                    elif hua_type == '忌': ss -= 20.0
    score_parts['sihua_strike'] = ss

    # 命身宫
    ms = 0
    ming_dz = DI_ZHI[ziwei['ming_zhi_idx']]
    shen_dz = DI_ZHI[ziwei['shen_zhi_idx']]
    if ming_dz in dizhis: ms += 10.0
    if shen_dz in dizhis: ms += 6.0
    score_parts['ming_shen'] = ms

    # 三方四正
    sf = 0
    for i, dz in enumerate(DI_ZHI):
        if dz in dizhis:
            for sf_idx in SANFANG_MAP.get(i, []):
                sf_dz = DI_ZHI[sf_idx]
                sf_energy = ziwei['palace_info'].get(sf_dz, {}).get('total_energy', 0)
                sf += sf_energy * 0.5
            sz_idx = SIZHENG_MAP.get(i, (i+6)%12)
            sz_dz = DI_ZHI[sz_idx]
            sz_energy = ziwei['palace_info'].get(sz_dz, {}).get('total_energy', 0)
            sf += sz_energy * 0.3
    score_parts['sanfang'] = sf

    # 位置分布
    pd = 0
    pos = F_NUM_POS.get(n, 1)
    palace_idx = pos - 1
    if palace_idx < 6:
        target_dz = DI_ZHI[palace_idx]
        pi = ziwei['palace_info'].get(target_dz, {})
        pd += pi.get('total_energy', 0) * 0.5
    score_parts['position'] = pd

    # 数据共现
    cd = sum(1 for _, _, f, _ in window[-20:] if n in f)
    score_parts['cooc_data'] = cd

    # 遗漏值
    n_periods = len(window)
    mv = n_periods
    for i, (_, _, f, _) in enumerate(reversed(window)):
        if n in f:
            mv = i
            break
    score_parts['miss_value'] = min(mv, 20)

    # 近期热号
    rh = sum(1 for _, _, f, _ in window[-10:] if n in f)
    score_parts['recent_hot'] = rh

    # 加权总分
    total = sum(score_parts[k] * weights.get(k, 1.0) for k in score_parts)
    return total, score_parts


def learn_weights(window, ziwei, recent_n=10):
    """
    从近期开奖结果学习各维度权重
    对近期每一期，统计各维度与开奖号码的匹配度
    权重 = 基准 + 命中率偏差
    """
    if len(window) < recent_n:
        return None

    recent = window[-recent_n:]
    weights = {
        'palace_energy': 1.0, 'star_brightness': 1.0, 'sihua_strike': 1.0,
        'ming_shen': 1.0, 'sanfang': 1.0, 'position': 1.0,
        'cooc_data': 1.0, 'miss_value': 1.0, 'recent_hot': 1.0,
    }

    # 对近期每一期，统计各维度与开奖号码的匹配度
    dim_hits = {k: 0 for k in weights}
    dim_total = {k: 0 for k in weights}

    for _, date, actual_front, actual_back in recent:
        current_ziwei = compute_ziwei(date)
        for n in range(1, 36):
            _, parts = score_number_v216_adaptive(n, current_ziwei, window)
            is_hit = 1 if n in actual_front else 0
            for k in parts:
                # 只统计该维度有贡献的号码
                if parts[k] != 0:
                    dim_total[k] += 1
                    if is_hit:
                        dim_hits[k] += 1

    # 计算各维度命中率
    for k in weights:
        if dim_total[k] > 0:
            hit_rate = dim_hits[k] / dim_total[k]
            # 权重 = 基准 + 命中率偏差
            weights[k] = 1.0 + (hit_rate - 0.143) * 20  # 0.143 = 5/35 随机基准

    # 归一化
    avg_w = sum(weights.values()) / len(weights)
    for k in weights:
        weights[k] = max(0.1, weights[k] / avg_w)

    return weights


# ==================== V217 主类: DltV217 ====================
class DltV217:
    """V217 — 紫薇多策略并行·50注超大覆盖"""

    def __init__(self):
        self.draws = []

    def load(self, d):
        self.draws = list(d)

    # ==================== 六爻分析 ====================
    def analyze_hexagram(self, date):
        gua = qigua_spacetime(*date); uw = BAGUA_WX[gua['upper']]; lw = BAGUA_WX[gua['lower']]; gw = BAGUA_WX[gua['upper']]
        yw = {1:lw,2:lw,3:uw,4:uw,5:uw,6:uw}; lq = {}
        for i in range(1,7): lq[i] = get_liuqin(gw, yw[i])
        shi,ying = get_shi_ying(gua['upper'], gua['lower'], gua['dong_yao'])
        cai = [i for i,q in lq.items() if q=='妻财']; guan = [i for i,q in lq.items() if q=='官鬼']
        fu = [i for i,q in lq.items() if q=='父母']; zi = [i for i,q in lq.items() if q=='子孙']
        cg = get_changing_hexagram(gua); ti_wx = BAGUA_WX[gua['upper']]; yong_wx = BAGUA_WX[gua['lower']]
        ti_yong_rel = get_wuxing_relation(ti_wx, yong_wx)
        if ti_yong_rel == '克': yong_shen = yong_wx
        elif ti_yong_rel == '被克': yong_shen = ti_wx
        elif ti_yong_rel == '生': yong_shen = yong_wx
        elif ti_yong_rel == '被生': yong_shen = ti_wx
        else: yong_shen = ti_wx
        yuan_shen = next((w for w in ALL_WX if WX_SHENG.get(w)==yong_shen), None)
        ji_shen = next((w for w in ALL_WX if WX_KE.get(w)==yong_shen), None)
        return {'gua':gua,'yao_wxs':yw,'liuqin_yao':lq,'shi':shi,'ying':ying,
            'cai_yaos':cai,'guan_yaos':guan,'fu_yaos':fu,'zi_yaos':zi,
            'hexagram':gua['hexagram'],'gong_wx':gw,'changing_gua':cg,
            'changing_wx':BAGUA_WX[cg['upper']],'ti_wx':ti_wx,'yong_wx':yong_wx,
            'ti_yong_rel':ti_yong_rel,'yong_shen':yong_shen,'yuan_shen':yuan_shen,'ji_shen':ji_shen}

    # ==================== V213 核心: 紫薇五宫定池(保留) ====================
    def get_palace_pool(self, palace_idx, ziwei, window):
        """
        根据宫位生成号码候选池
        palace_idx: 宫位索引(0-11)
        ziwei: 紫薇命盘
        window: 历史数据窗口
        返回: (候选池列表, 后区主码, 后区副码, 宫位数据)
        """
        dz = DI_ZHI[palace_idx]
        palace_data = ziwei['palace_info'].get(dz, {})
        stars_in = palace_data.get('stars', [])
        sihua = ziwei.get('sihua', {})
        all_stars = ziwei.get('all_stars', {})

        # 1. 基础池: 该宫位地支对应的号码组
        base_pool = set(DIZHI_NUM_GROUP.get(dz, []))

        # 2. 星曜管辖池: 该宫位中星曜管辖的号码
        star_pool = set()
        for star in stars_in:
            governed = STAR_GOVERNED.get(star, [])
            for n in governed:
                star_pool.add(n)

        # 3. 三合宫池
        sanfang_pool = set()
        for sf_idx in SANFANG_MAP.get(palace_idx, []):
            sf_dz = DI_ZHI[sf_idx]
            sf_nums = DIZHI_NUM_GROUP.get(sf_dz, [])
            for n in sf_nums:
                sanfang_pool.add(n)
            sf_stars = ziwei['palace_info'].get(sf_dz, {}).get('stars', [])
            for star in sf_stars:
                for gn in STAR_GOVERNED.get(star, []):
                    sanfang_pool.add(gn)

        # 4. 四化池
        sihua_pool = set()
        for hua_type, hua_star in sihua.items():
            if hua_star in all_stars:
                hua_dz = all_stars[hua_star]
                hua_nums = DIZHI_NUM_GROUP.get(hua_dz, [])
                if hua_type != '忌':
                    for n in hua_nums:
                        sihua_pool.add(n)

        # 5. 合并池
        final_pool = set()
        for n in base_pool:
            final_pool.add(n)
        for n in star_pool:
            final_pool.add(n)
        for n in sihua_pool:
            final_pool.add(n)
        for n in sanfang_pool:
            final_pool.add(n)

        # 6. 如果池太小, 用该宫位五行属性补充
        if len(final_pool) < 8:
            wx = ZHI_WX.get(palace_idx, '土')
            wx_nums = WX_POS_NUMS.get(wx, [])
            for n in wx_nums:
                final_pool.add(n)

        # 7. 四化忌池排除
        ji_pool = set()
        for hua_type, hua_star in sihua.items():
            if hua_type == '忌' and hua_star in all_stars:
                hua_dz = all_stars[hua_star]
                for n in DIZHI_NUM_GROUP.get(hua_dz, []):
                    ji_pool.add(n)

        final_pool = final_pool - ji_pool

        candidates = sorted(final_pool)

        # 如果候选池太小, 补充数据驱动的热门号码
        if len(candidates) < 8:
            freq = Counter()
            for _, _, f, _ in window[-30:]:
                for n in f:
                    freq[n] += 1
            top_freq = [n for n, c in freq.most_common(20)]
            for n in top_freq:
                if n not in final_pool:
                    candidates.append(n)
                    if len(candidates) >= 15:
                        break

        # 后区选择: 该宫位对应的后区号码
        main_back = palace_idx + 1
        alt_back = SIZHENG_MAP.get(palace_idx, (palace_idx + 6) % 12) + 1

        return candidates, main_back, alt_back, palace_data

    # ==================== V213: 组合评分(保留) ====================
    def score_combos_v213(self, candidates, window, ziwei, back_pair, palace_data):
        """评分组合: 数据共现为主 + 紫薇能量微调"""
        from itertools import combinations

        if len(candidates) < 5:
            return [sorted(candidates[:5])]

        # 共现数据
        pair_cooc = {}
        for bp in ALL_BACK_PAIRS: pair_cooc[bp] = Counter()
        for _, _, f, b in window:
            bp = tuple(sorted(b))
            for fn in f: pair_cooc[bp][fn] += 1

        # 近期共现
        recent_cooc = Counter()
        for _, _, f, _ in window[-10:]:
            for fn in f: recent_cooc[fn] += 1

        # 遗漏值
        n = len(window)
        miss = {i: n for i in range(1, 36)}
        for i, (_, _, f, _) in enumerate(reversed(window)):
            for x in f:
                if miss[x] > i: miss[x] = i

        # 紫薇能量: 宫位能量
        palace_energy = palace_data.get('total_energy', 0) / 100.0
        if palace_energy > 5: palace_energy = 5.0

        scored = []
        for combo in combinations(candidates, 5):
            combo = sorted(combo)
            s = 0.0

            # 1. 共现分(后区配对)
            bp = tuple(sorted(back_pair))
            cooc_scores = [pair_cooc.get(bp, Counter()).get(n, 0) for n in combo]
            s += sum(cooc_scores) * 3.0

            # 2. 近期共现
            recent = sum(recent_cooc.get(n, 0) for n in combo)
            s += recent * 2.0

            # 3. 遗漏补偿
            miss_sum = sum(min(miss[n], 15) for n in combo)
            s += miss_sum * 0.5

            # 4. 位置多样性
            positions = set()
            for n in combo:
                for yi, rr in YR.items():
                    if n in rr: positions.add(yi); break
            if len(positions) >= 5: s += 20.0
            elif len(positions) == 4: s += 12.0
            elif len(positions) >= 3: s += 6.0

            # 5. 紫薇宫位能量微调
            s += palace_energy * 5.0

            # 6. 非连号
            penalty = 0
            for i in range(4):
                if combo[i+1] - combo[i] == 1: penalty -= 8.0
                elif combo[i+1] - combo[i] == 2: penalty -= 3.0
            intervals = [combo[i+1] - combo[i] for i in range(4)]
            avg_interval = sum(intervals) / 4.0
            if avg_interval < 2.5: penalty -= 10.0
            s += penalty

            scored.append((s, combo))

        scored.sort(key=lambda x: -x[0])

        # 去重
        top = []
        seen = set()
        for score, combo in scored:
            ft = tuple(combo)
            if ft in seen: continue
            seen.add(ft)
            top.append(combo)
            if len(top) >= 5:
                break

        return top

    # ==================== V213: 后区选择(保留) ====================
    def select_back_v213(self, main_back, alt_back, back_scores, ziwei):
        """选择后区: 主码+对宫/三合宫"""
        candidates = [(s, bp) for s, bp in back_scores if main_back in bp]
        if candidates:
            best = candidates[0]
            for s, bp in candidates[:5]:
                if alt_back in bp:
                    best = (s, bp)
                    break
            return best[1]
        return [main_back, alt_back if alt_back != main_back else (main_back % 12 + 1)]

    # ==================== V215: 后区选择函数 ====================
    def select_back_v215(self, main_back, alt_back, back_scores, ziwei):
        """后区选择：综合评分+紫薇能量"""
        all_scores = {}
        for bn in range(1, 13):
            dz = BACK_ZHI[bn]
            pi = ziwei['palace_info'].get(dz, {})
            s = 0.0
            s += pi.get('total_energy', 0) * 3.0
            s += pi.get('star_energy', 0) * 2.0
            s += pi.get('combo_energy', 0) * 2.0
            idx = bn - 1
            if idx == ziwei['ming_zhi_idx']: s += 15.0
            if idx == ziwei['shen_zhi_idx']: s += 10.0
            # 四化
            sihua = ziwei.get('sihua', {})
            stars = pi.get('stars', [])
            for star in stars:
                for hua_type, hua_star in sihua.items():
                    if star == hua_star:
                        if hua_type == '禄': s += 20.0
                        elif hua_type == '权': s += 15.0
                        elif hua_type == '科': s += 12.0
                        elif hua_type == '忌': s -= 30.0
            # 星曜亮度
            for star in stars:
                brightness = STAR_BRIGHTNESS.get(star, {}).get(dz, 0)
                s += brightness * 5.0
            # 数据评分
            for bs_score, bs_nums in back_scores:
                if bn in bs_nums:
                    s += bs_score * 0.3
            all_scores[bn] = s

        # 选出Top6后区号码
        sorted_back = sorted(all_scores.items(), key=lambda x: -x[1])
        top6 = [bn for bn, _ in sorted_back[:6]]

        # 组合成3对（最优搭配）
        pairs = []
        used = set()
        for i in range(0, len(top6)-1, 2):
            b1, b2 = top6[i], top6[i+1]
            if b1 not in used and b2 not in used:
                pairs.append((b1, b2))
                used.add(b1)
                used.add(b2)

        # 如果不够3对，补足
        if len(pairs) < 3:
            for b1 in top6:
                for b2 in top6:
                    if b1 < b2 and b1 not in used and b2 not in used:
                        pairs.append((b1, b2))
                        used.add(b1)
                        used.add(b2)
                        if len(pairs) >= 3: break
                if len(pairs) >= 3: break

        return pairs

    # ==================== V213: 5注预测(保留) ====================
    def predict_5sets(self, window, date, period, **kw):
        """
        V213 5注预测 — 紫薇五宫定池·数据驱动填充·五注五源
        (保留以支持5注回测)
        """
        hi = self.analyze_hexagram(date)
        ziwei = compute_ziwei(date)

        # 全局后区评分
        back_scores = []
        for bp in ALL_BACK_PAIRS:
            b1, b2 = bp
            s = 0.0
            for bn in [b1, b2]:
                dz = BACK_ZHI[bn]; pi = ziwei['palace_info'].get(dz, {})
                s += pi.get('total_energy', 0) * 3.0
                s += pi.get('star_energy', 0) * 2.0
                s += pi.get('combo_energy', 0) * 2.0
                idx = bn - 1
                if idx == ziwei['ming_zhi_idx']: s += 10.0
                if idx == ziwei['shen_zhi_idx']: s += 6.0
            wx1 = ZHI_WX.get(b1-1, ''); wx2 = ZHI_WX.get(b2-1, '')
            rel = get_wuxing_relation(wx1, wx2)
            if rel == '比和': s += 5.0
            back_scores.append((s, list(bp)))
        back_scores.sort(key=lambda x: -x[0])

        tickets = []
        seen_fronts = set()

        for persp_idx, persp_name, _, _, _ in V213_PERSPECTIVES:
            candidates, main_back, alt_back, palace_data = self.get_palace_pool(
                persp_idx, ziwei, window
            )
            back_pair = self.select_back_v213(main_back, alt_back, back_scores, ziwei)
            combos = self.score_combos_v213(candidates, window, ziwei, back_pair, palace_data)
            best_combo = combos[0] if combos else sorted(candidates[:5])

            ft = tuple(best_combo)
            if ft in seen_fronts:
                for alt_combo in combos[1:]:
                    if tuple(alt_combo) not in seen_fronts:
                        best_combo = alt_combo
                        break
            seen_fronts.add(tuple(best_combo))

            tickets.append({
                'front': sorted(best_combo),
                'back': back_pair,
                'strategy': f'V213-{persp_name}',
                'pool_size': len(candidates)
            })

        return {
            'period': period, 'date': list(date), 'model': 'V217',
            'hexagram': hi['hexagram'],
            'tickets': tickets[:5]
        }

    # ==================== V215: 20注预测(保留为参考) ====================
    def predict_20sets(self, window, date, period, **kw):
        """
        V215 20注预测 — 前区紫薇全息评分 + 后区5注逻辑 + 20注超大覆盖
        (保留为参考)
        """
        ziwei = compute_ziwei(date)

        # 1. 全号码评分 (沿用V214的score_number_v214)
        front_scores = []
        for n in range(1, 36):
            s = score_number_v214(n, ziwei, None, window)
            # 排除化忌号码
            sihua = ziwei.get('sihua', {})
            for dz in NUM_TO_DIZHI.get(n, []):
                stars = ziwei['palace_info'].get(dz, {}).get('stars', [])
                for star in stars:
                    if sihua.get('忌') == star:
                        s -= 50  # 化忌号码大幅扣分
            front_scores.append((s, n))
        front_scores.sort(key=lambda x: -x[0])

        # 2. Top 18 前区号码
        top18 = [n for _, n in front_scores[:18]]

        # 3. 后区评分: 使用V213/V214-5注的全局后区评分(按pair评分)
        back_scores = []
        for bp in ALL_BACK_PAIRS:
            b1, b2 = bp
            s = 0.0
            for bn in [b1, b2]:
                dz = BACK_ZHI[bn]; pi = ziwei['palace_info'].get(dz, {})
                s += pi.get('total_energy', 0) * 3.0
                s += pi.get('star_energy', 0) * 2.0
                s += pi.get('combo_energy', 0) * 2.0
                idx = bn - 1
                if idx == ziwei['ming_zhi_idx']: s += 10.0
                if idx == ziwei['shen_zhi_idx']: s += 6.0
            wx1 = ZHI_WX.get(b1-1, ''); wx2 = ZHI_WX.get(b2-1, '')
            rel = get_wuxing_relation(wx1, wx2)
            if rel == '比和': s += 5.0
            back_scores.append((s, list(bp)))
        back_scores.sort(key=lambda x: -x[0])

        # 4. 用select_back_v215选出Top6 → 组合成3对
        top_back_pairs = self.select_back_v215(None, None, back_scores, ziwei)
        # 确保至少3对
        while len(top_back_pairs) < 3:
            for b1 in range(1, 13):
                for b2 in range(b1+1, 13):
                    if (b1, b2) not in top_back_pairs:
                        top_back_pairs.append((b1, b2))
                        if len(top_back_pairs) >= 3: break
                if len(top_back_pairs) >= 3: break

        # 5. 从top18中生成组合 (C(18,5) = 8568)
        from itertools import combinations
        scored_combos = []

        # 共现数据
        pair_cooc = {}
        for bp in ALL_BACK_PAIRS:
            pair_cooc[bp] = Counter()
        for _, _, f, b in window:
            bp = tuple(sorted(b))
            for fn in f:
                pair_cooc[bp][fn] += 1

        # 遗漏值
        n_periods = len(window)
        miss = {i: n_periods for i in range(1, 36)}
        for i, (_, _, f, _) in enumerate(reversed(window)):
            for x in f:
                if miss[x] > i: miss[x] = i

        # 近期频率
        recent = Counter()
        for _, _, f, _ in window[-15:]:
            for fn in f:
                recent[fn] += 1

        for combo in combinations(top18, 5):
            combo = sorted(combo)
            s = 0.0

            # 紫薇总分: 每个号码单独评分加权
            for n in combo:
                for fs, fn in front_scores:
                    if fn == n:
                        s += fs * 3.0
                        break

            # 位置多样性
            positions = set()
            for n in combo:
                pos = F_NUM_POS.get(n, 1)
                positions.add(pos)
            if len(positions) >= 5: s += 40.0
            elif len(positions) == 4: s += 20.0

            # 跨度
            span = combo[-1] - combo[0]
            if 18 <= span <= 30: s += 30.0
            elif 12 <= span < 18: s += 15.0

            # 非连号
            has_consec = any(combo[i+1] - combo[i] == 1 for i in range(4))
            if not has_consec: s += 20.0

            # 遗漏补偿
            miss_sum = sum(min(miss[n], 20) for n in combo)
            s += miss_sum * 0.5

            # 近期频率
            recent_sum = sum(recent.get(n, 0) for n in combo)
            s += recent_sum * 1.5

            # 五行均衡
            wx_set = set()
            for n in combo:
                wx_set.add(WX_F_REV.get(n, ''))
            if len(wx_set) >= 4: s += 30.0
            elif len(wx_set) >= 3: s += 15.0

            scored_combos.append((s, combo))

        scored_combos.sort(key=lambda x: -x[0])

        # 6. 去重生成20注
        tickets = []
        seen_fronts = set()
        for score, combo in scored_combos:
            ft = tuple(combo)
            if ft in seen_fronts: continue
            seen_fronts.add(ft)

            # 搭配后区: 轮换使用3对后区
            back_pair = top_back_pairs[len(tickets) % len(top_back_pairs)]

            tickets.append({
                'front': list(combo),
                'back': list(back_pair),
                'strategy': f'V215-全息评分#{len(tickets)+1}',
                'score': round(score, 1)
            })
            if len(tickets) >= 20: break

        return {
            'period': period, 'date': list(date), 'model': 'V217',
            'tickets': tickets[:20]
        }

    # ==================== V216/V217: 30注预测(保留) ====================
    def predict_30sets(self, window, date, period, **kw):
        """
        V216/V217 30注预测 — 紫薇自适应评分·大覆盖

        核心流程:
        1. 学习自适应权重
        2. 全号码评分(去偏+自适应) → 选出Top25前区号码
        3. 后区全局评分 → 选出Top6 → 组合成3对
        4. Top25生成C(25,5)=53130组合 → 多维评分
        5. 去重选出Top30注
        """
        ziwei = compute_ziwei(date)

        # 1. 学习自适应权重
        weights = learn_weights(window, ziwei, recent_n=15)
        if weights is None:
            weights = {
                'palace_energy': 1.0, 'star_brightness': 1.0, 'sihua_strike': 1.5,
                'ming_shen': 1.5, 'sanfang': 1.0, 'position': 1.0,
                'cooc_data': 2.0, 'miss_value': 1.5, 'recent_hot': 2.0,
            }

        # 2. 全号码评分
        front_scores = []
        for n in range(1, 36):
            s, parts = score_number_v216_adaptive(n, ziwei, window, weights)
            # 去偏
            s = score_number_v216_balanced(n, ziwei, None, window)
            front_scores.append((s, n))
        front_scores.sort(key=lambda x: -x[0])

        # 3. Top 25 前区号码
        top25 = [n for _, n in front_scores[:25]]

        # 4. 后区评分
        back_scores = []
        for bp in ALL_BACK_PAIRS:
            b1, b2 = bp
            s = 0.0
            for bn in [b1, b2]:
                dz = BACK_ZHI[bn]; pi = ziwei['palace_info'].get(dz, {})
                s += pi.get('total_energy', 0) * 3.0
                s += pi.get('star_energy', 0) * 2.0
                s += pi.get('combo_energy', 0) * 2.0
                idx = bn - 1
                if idx == ziwei['ming_zhi_idx']: s += 10.0
                if idx == ziwei['shen_zhi_idx']: s += 6.0
            wx1 = ZHI_WX.get(b1-1, ''); wx2 = ZHI_WX.get(b2-1, '')
            rel = get_wuxing_relation(wx1, wx2)
            if rel == '比和': s += 5.0
            back_scores.append((s, list(bp)))
        back_scores.sort(key=lambda x: -x[0])

        top6_back = [bn for _, bn_list in back_scores[:6] for bn in bn_list][:6]
        # 去重
        top6_back = list(dict.fromkeys(top6_back))
        # 确保至少有6个
        for bn in range(1, 13):
            if len(top6_back) >= 6: break
            if bn not in top6_back: top6_back.append(bn)

        top_back_pairs = [(top6_back[i], top6_back[i+1]) for i in range(0, 5, 2)]
        # 确保至少3对
        while len(top_back_pairs) < 3:
            for b1 in range(1, 13):
                for b2 in range(b1+1, 13):
                    if (b1, b2) not in top_back_pairs:
                        top_back_pairs.append((b1, b2))
                        if len(top_back_pairs) >= 3: break
                if len(top_back_pairs) >= 3: break

        # 5. 从top25中生成组合 (C(25,5) = 53130)
        from itertools import combinations
        scored_combos = []

        # 遗漏值
        n_periods = len(window)
        miss = {i: n_periods for i in range(1, 36)}
        for i, (_, _, f, _) in enumerate(reversed(window)):
            for x in f:
                if miss[x] > i: miss[x] = i

        # 近期频率
        recent = Counter()
        for _, _, f, _ in window[-15:]:
            for fn in f:
                recent[fn] += 1

        for combo in combinations(top25, 5):
            combo = sorted(combo)
            s = 0.0

            # 紫薇总分
            for n in combo:
                for fs, fn in front_scores:
                    if fn == n:
                        s += fs * 2.0
                        break

            # 位置多样性
            positions = set(F_NUM_POS.get(n, 1) for n in combo)
            if len(positions) >= 5: s += 50
            elif len(positions) == 4: s += 25

            # 跨度
            span = combo[-1] - combo[0]
            if 18 <= span <= 30: s += 30
            elif 12 <= span < 18: s += 15

            # 非连号
            has_consec = any(combo[i+1] - combo[i] == 1 for i in range(4))
            if not has_consec: s += 20

            # 遗漏
            miss_sum = sum(min(miss[n], 20) for n in combo)
            s += miss_sum * 0.5

            # 近期频率
            recent_sum = sum(recent.get(n, 0) for n in combo)
            s += recent_sum * 2.0

            # 五行均衡
            wx_set = set(WX_F_REV.get(n, '') for n in combo)
            if len(wx_set) >= 4: s += 30
            elif len(wx_set) >= 3: s += 15

            # 奇偶比
            odd_count = sum(1 for n in combo if n % 2 == 1)
            if 2 <= odd_count <= 3: s += 15

            # AC值(复杂度)
            diff_set = set()
            for i in range(4):
                for j in range(i+1, 5):
                    diff_set.add(abs(combo[j] - combo[i]))
            ac = len(diff_set) - 4
            if 4 <= ac <= 7: s += 10

            scored_combos.append((s, combo))

        scored_combos.sort(key=lambda x: -x[0])

        # 6. 去重选30注
        tickets = []
        seen_fronts = set()
        for score, combo in scored_combos:
            ft = tuple(combo)
            if ft in seen_fronts: continue
            seen_fronts.add(ft)

            bp = top_back_pairs[len(tickets) % len(top_back_pairs)]
            tickets.append({
                'front': list(combo),
                'back': list(bp),
                'strategy': f'V217-自适应#{len(tickets)+1}',
                'score': round(score, 1)
            })
            if len(tickets) >= 30: break

        return {
            'period': period, 'date': list(date), 'model': 'V217',
            'tickets': tickets[:30]
        }

    # ==================== V217 新增: strategy_pick_10 ====================
    def strategy_pick_10(self, window, date, ziwei, strategy_id):
        """根据策略ID选10注"""
        from itertools import combinations
        from collections import Counter

        # 1. 计算各维度评分
        scores = {}
        for n in range(1, 36):
            s_balanced, parts = score_number_v216_adaptive(n, ziwei, window)

            if strategy_id == 1:  # 命宫定胆
                ming_dz = DI_ZHI[ziwei['ming_zhi_idx']]
                shen_dz = DI_ZHI[ziwei['shen_zhi_idx']]
                dzs = NUM_TO_DIZHI.get(n, [])
                if ming_dz in dzs:
                    s_balanced += 30
                if shen_dz in dzs:
                    s_balanced += 20
                for i, dz in enumerate(DI_ZHI):
                    if dz in dzs:
                        for sf_idx in SANFANG_MAP.get(i, []):
                            if DI_ZHI[sf_idx] == ming_dz:
                                s_balanced += 15
                            if DI_ZHI[sf_idx] == shen_dz:
                                s_balanced += 10
            elif strategy_id == 2:  # 四化暴击
                sihua = ziwei.get('sihua', {})
                dzs = NUM_TO_DIZHI.get(n, [])
                for dz in dzs:
                    stars = ziwei['palace_info'].get(dz, {}).get('stars', [])
                    for star in stars:
                        for hua_type, hua_star in sihua.items():
                            if star == hua_star:
                                if hua_type == '禄':
                                    s_balanced += 50
                                elif hua_type == '权':
                                    s_balanced += 40
                                elif hua_type == '科':
                                    s_balanced += 30
                                elif hua_type == '忌':
                                    s_balanced -= 100
            elif strategy_id == 3:  # 星曜亮度
                dzs = NUM_TO_DIZHI.get(n, [])
                for dz in dzs:
                    stars = ziwei['palace_info'].get(dz, {}).get('stars', [])
                    for star in stars:
                        brightness = STAR_BRIGHTNESS.get(star, {}).get(dz, 0)
                        s_balanced += brightness * 10
            elif strategy_id == 4:  # 三方四正
                dzs = NUM_TO_DIZHI.get(n, [])
                for i, dz in enumerate(DI_ZHI):
                    if dz in dzs:
                        for sf_idx in SANFANG_MAP.get(i, []):
                            sf_dz = DI_ZHI[sf_idx]
                            sf_energy = ziwei['palace_info'].get(sf_dz, {}).get('total_energy', 0)
                            s_balanced += sf_energy * 2
                        sz_idx = SIZHENG_MAP.get(i, (i + 6) % 12)
                        sz_dz = DI_ZHI[sz_idx]
                        sz_energy = ziwei['palace_info'].get(sz_dz, {}).get('total_energy', 0)
                        s_balanced += sz_energy * 1.5
            else:  # 策略5: 数据驱动
                # 数据评分为主
                n_periods = len(window)
                miss = n_periods
                for i, (_, _, f, _) in enumerate(reversed(window)):
                    if n in f:
                        miss = i
                        break
                recent = sum(1 for _, _, f, _ in window[-15:] if n in f)
                cooc = sum(1 for _, _, f, _ in window[-20:] if n in f)
                s_balanced = recent * 5 + min(miss, 20) * 2 + cooc * 3
                # 紫薇微调
                s_balanced += parts['palace_energy'] * 0.1

            scores[n] = s_balanced

        # 2. Top20
        top20_nums = sorted(scores, key=lambda x: -scores[x])[:20]

        # 3. 生成组合
        n_periods = len(window)
        miss = {i: n_periods for i in range(1, 36)}
        for i, (_, _, f, _) in enumerate(reversed(window)):
            for x in f:
                if miss[x] > i:
                    miss[x] = i
        recent = Counter()
        for _, _, f, _ in window[-15:]:
            for fn in f:
                recent[fn] += 1

        scored = []
        for combo in combinations(top20_nums, 5):
            combo = sorted(combo)
            s = sum(scores[n] for n in combo)

            # 位置多样性
            positions = set(F_NUM_POS.get(n, 1) for n in combo)
            if len(positions) >= 5:
                s += 50
            elif len(positions) == 4:
                s += 25

            # 跨度
            span = combo[-1] - combo[0]
            if 18 <= span <= 30:
                s += 30

            # 非连号
            if not any(combo[i + 1] - combo[i] == 1 for i in range(4)):
                s += 20

            # 遗漏
            s += sum(min(miss[n], 20) for n in combo) * 0.5

            # 近期频率
            s += sum(recent.get(n, 0) for n in combo) * 2

            # 五行均衡
            wx_set = set(WX_F_REV.get(n, '') for n in combo)
            if len(wx_set) >= 4:
                s += 30

            # 奇偶
            odd = sum(1 for n in combo if n % 2 == 1)
            if 2 <= odd <= 3:
                s += 15

            # AC值
            diff_set = set(abs(combo[j] - combo[i]) for i in range(4) for j in range(i + 1, 5))
            ac = len(diff_set) - 4
            if 4 <= ac <= 7:
                s += 10

            scored.append((s, combo))

        scored.sort(key=lambda x: -x[0])

        # 选10注，去重
        tickets = []
        seen = set()
        for s, combo in scored:
            ft = tuple(combo)
            if ft in seen:
                continue
            seen.add(ft)
            tickets.append(list(combo))
            if len(tickets) >= 10:
                break

        return tickets

    # ==================== V217 新增: predict_50sets ====================
    def predict_50sets(self, window, date, period, **kw):
        """V217 50注预测 — 5个紫薇策略各10注"""
        ziwei = compute_ziwei(date)

        # 后区评分(V213 5注方法: ALL_BACK_PAIRS综合评分)
        back_scores = []
        for bp in ALL_BACK_PAIRS:
            b1, b2 = bp
            s = 0.0
            for bn in [b1, b2]:
                dz = BACK_ZHI[bn]; pi = ziwei['palace_info'].get(dz, {})
                s += pi.get('total_energy', 0) * 3.0
                s += pi.get('star_energy', 0) * 2.0
                s += pi.get('combo_energy', 0) * 2.0
                idx = bn - 1
                if idx == ziwei['ming_zhi_idx']: s += 10.0
                if idx == ziwei['shen_zhi_idx']: s += 6.0
            wx1 = ZHI_WX.get(b1-1, ''); wx2 = ZHI_WX.get(b2-1, '')
            rel = get_wuxing_relation(wx1, wx2)
            if rel == '比和': s += 5.0
            # 紫薇四化加成
            sihua = ziwei.get('sihua', {})
            for bn in [b1, b2]:
                dz = BACK_ZHI[bn]
                stars = ziwei['palace_info'].get(dz, {}).get('stars', [])
                for star in stars:
                    for hua_type, hua_star in sihua.items():
                        if star == hua_star:
                            if hua_type == '禄': s += 15.0
                            elif hua_type == '权': s += 12.0
                            elif hua_type == '科': s += 10.0
                            elif hua_type == '忌': s -= 20.0
            back_scores.append((s, list(bp)))
        back_scores.sort(key=lambda x: -x[0])
        top_back_pairs = [bp for _, bp in back_scores[:5]]

        strategy_names = ['命宫定胆', '四化暴击', '星曜亮度', '三方四正', '数据驱动']
        tickets = []
        seen_fronts = set()

        for sid in range(1, 6):
            front_combos = self.strategy_pick_10(window, date, ziwei, sid)
            for i, combo in enumerate(front_combos):
                ft = tuple(combo)
                if ft in seen_fronts:
                    continue
                seen_fronts.add(ft)

                bp = top_back_pairs[len(tickets) % len(top_back_pairs)]
                tickets.append({
                    'front': sorted(combo),
                    'back': list(bp),
                    'strategy': f'V217-{strategy_names[sid - 1]}#{i + 1}'
                })
                if len(tickets) >= 50:
                    break
            if len(tickets) >= 50:
                break

        return {
            'period': period, 'date': list(date), 'model': 'V217',
            'tickets': tickets[:50]
        }

    # ==================== V217 新增: backtest_50sets ====================
    def backtest_50sets(self):
        """50注/期回测 — 5个紫薇策略各10注"""
        print(f"\n[V217 50注/期 回测]")
        print("策略: 5个紫薇策略各10注 = 50注超大覆盖")
        all_results = []
        total_front = 0
        total_back = 0
        total_tickets = 0
        front3_plus = 0
        front4_plus = 0
        back2 = 0
        front3_back2 = 0
        front_dist = {0: 0, 1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        back_dist = {0: 0, 1: 0, 2: 0}
        prize_counts = {
            '二等奖': 0, '三等奖': 0, '四等奖': 0, '五等奖': 0,
            '六等奖': 0, '七等奖': 0, '八等奖': 0, '九等奖': 0, '无奖': 0
        }

        window = []
        for idx, (period, date, front, back) in enumerate(self.draws):
            if idx < 25:
                window.append((period, date, front, back))
                continue
            result = self.predict_50sets(window, date, period)
            all_results.append(result)

            # 统计
            period_front3 = False
            period_front4 = False
            period_back2 = False
            for ticket in result['tickets']:
                total_tickets += 1
                pf = len(set(ticket['front']) & set(front))
                pb = len(set(ticket['back']) & set(back))
                total_front += pf
                total_back += pb
                if pf >= 3:
                    period_front3 = True
                if pf >= 4:
                    period_front4 = True
                if pb == 2:
                    period_back2 = True

                # 奖项
                prize_map = {
                    (5, 2): '一等奖', (5, 1): '二等奖', (5, 0): '三等奖',
                    (4, 2): '四等奖', (4, 1): '五等奖', (4, 0): '五等奖',
                    (3, 2): '六等奖', (3, 1): '七等奖', (3, 0): '七等奖',
                    (2, 2): '八等奖', (2, 1): '九等奖', (1, 2): '九等奖', (0, 2): '九等奖'
                }
                prize_key = (min(pf, 5), min(pb, 2))
                prize = prize_map.get(prize_key, '无奖')
                if prize in prize_counts:
                    prize_counts[prize] += 1

            if period_front3:
                front3_plus += 1
            if period_front4:
                front4_plus += 1
            if period_back2:
                back2 += 1
            if period_front3 and period_back2:
                front3_back2 += 1

            # 前区命中分布(按整期)
            period_max_front = max(len(set(t['front']) & set(front)) for t in result['tickets'])
            front_dist[period_max_front] = front_dist.get(period_max_front, 0) + 1

            # 后区命中分布(按整期)
            period_max_back = max(len(set(t['back']) & set(back)) for t in result['tickets'])
            back_dist[period_max_back] = back_dist.get(period_max_back, 0) + 1

            window.append((period, date, front, back))
            print(f"  {period}...", end='', flush=True)

        # 输出
        print(f"\n{'─' * 60}")
        print(f"V217 50注/期 关键指标")
        print(f"{'─' * 60}")
        print(f"回测期数: {len(all_results)}")
        print(f"总注数: {total_tickets}")
        print(f"平均前区命中/注: {total_front / total_tickets:.4f}" if total_tickets else "平均前区命中/注: 0")
        print(f"平均后区命中/注: {total_back / total_tickets:.4f}" if total_tickets else "平均后区命中/注: 0")
        print(f"前区3+命中期数: {front3_plus}")
        print(f"前区4+命中期数: {front4_plus}")
        print(f"后区2命中期数: {back2}")
        print(f"前区3+后区2: {front3_back2}")
        print(f"\n前区命中分布(期):")
        for k in sorted(front_dist.keys()):
            if front_dist[k] > 0:
                print(f"  命中{k}个: {front_dist[k]}期")
        print(f"后区命中分布(期):")
        for k in sorted(back_dist.keys()):
            if back_dist[k] > 0:
                print(f"  命中{k}个: {back_dist[k]}期")
        print(f"\n奖项统计:")
        for prize in ['二等奖', '三等奖', '四等奖', '五等奖', '六等奖', '七等奖', '八等奖', '九等奖', '无奖']:
            if prize_counts.get(prize, 0) > 0:
                print(f"  {prize}: {prize_counts[prize]}次")

        with open('/workspace/batch_v217_50sets_results.json', 'w') as f:
            json.dump(all_results, f, ensure_ascii=False, default=str)
        print(f"结果已保存到 /workspace/batch_v217_50sets_results.json")

        return {
            'summary': {
                'total_periods': len(all_results),
                'total_tickets': total_tickets,
                'avg_front_hits': round(total_front / total_tickets, 4) if total_tickets else 0,
                'avg_back_hits': round(total_back / total_tickets, 4) if total_tickets else 0,
                'front3_plus': front3_plus,
                'front4_plus': front4_plus,
                'back2': back2,
                'front3_back2': front3_back2,
                'front_dist': front_dist,
                'back_dist': back_dist,
                'prize_counts': prize_counts,
            },
            'results': all_results,
        }

    # ==================== V216/V217: 30注/期回测(保留) ====================
    def backtest_30sets(self):
        """30注/期回测 — 紫薇自适应评分·大覆盖"""
        print(f"\n[V217 30注/期 回测]")
        print("策略: 紫薇自适应评分 + 五行/位置去偏 + 30注大覆盖")
        all_results = []
        total_front = 0; total_back = 0; total_tickets = 0
        front3_plus = 0; front4_plus = 0; back2 = 0; front3_back2 = 0
        front_dist = {0:0,1:0,2:0,3:0,4:0,5:0}
        back_dist = {0:0,1:0,2:0}
        prize_counts = {'二等奖':0,'三等奖':0,'四等奖':0,'五等奖':0,'六等奖':0,'七等奖':0,'八等奖':0,'九等奖':0,'无奖':0}

        window = []
        for idx, (period, date, front, back) in enumerate(self.draws):
            if idx < 25:
                window.append((period, date, front, back))
                continue
            result = self.predict_30sets(window, date, period)
            all_results.append(result)

            # 统计
            period_front3 = False; period_front4 = False; period_back2 = False
            for ticket in result['tickets']:
                total_tickets += 1
                pf = len(set(ticket['front']) & set(front))
                pb = len(set(ticket['back']) & set(back))
                total_front += pf; total_back += pb
                if pf >= 3: period_front3 = True
                if pf >= 4: period_front4 = True
                if pb == 2: period_back2 = True

                # 奖项
                prize_map = {
                    (5,2):'一等奖',(5,1):'二等奖',(5,0):'三等奖',
                    (4,2):'四等奖',(4,1):'五等奖',(4,0):'五等奖',
                    (3,2):'六等奖',(3,1):'七等奖',(3,0):'七等奖',
                    (2,2):'八等奖',(2,1):'九等奖',(1,2):'九等奖',(0,2):'九等奖'
                }
                prize_key = (min(pf,5), min(pb,2))
                prize = prize_map.get(prize_key, '无奖')
                if prize in prize_counts: prize_counts[prize] += 1

            if period_front3: front3_plus += 1
            if period_front4: front4_plus += 1
            if period_back2: back2 += 1
            if period_front3 and period_back2: front3_back2 += 1

            # 前区命中分布(按整期)
            period_max_front = max(len(set(t['front']) & set(front)) for t in result['tickets'])
            for k in front_dist: front_dist[k] = front_dist.get(k, 0)
            front_dist[period_max_front] = front_dist.get(period_max_front, 0) + 1

            window.append((period, date, front, back))
            print(f"  {period}...", end='', flush=True)

        # 输出
        print(f"\n{'─'*60}")
        print(f"V217 30注/期 关键指标")
        print(f"{'─'*60}")
        print(f"回测期数: {len(all_results)}")
        print(f"总注数: {total_tickets}")
        print(f"平均前区命中/注: {total_front/total_tickets:.4f}")
        print(f"平均后区命中/注: {total_back/total_tickets:.4f}")
        print(f"前区3+命中期数: {front3_plus}")
        print(f"前区4+命中期数: {front4_plus}")
        print(f"后区2命中期数: {back2}")
        print(f"前区3+后区2: {front3_back2}")
        print(f"\n前区命中分布(期):")
        for k in sorted(front_dist.keys()):
            if front_dist[k] > 0:
                print(f"  命中{k}个: {front_dist[k]}期")
        print(f"后区命中分布(期):")
        for k in sorted(back_dist.keys()):
            if back_dist[k] > 0:
                print(f"  命中{k}个: {back_dist[k]}期")
        print(f"\n奖项统计:")
        for prize in ['二等奖','三等奖','四等奖','五等奖','六等奖','七等奖','八等奖','九等奖','无奖']:
            if prize_counts.get(prize, 0) > 0:
                print(f"  {prize}: {prize_counts[prize]}次")

        with open('/workspace/batch_v217_30sets_results.json','w') as f:
            json.dump(all_results, f, ensure_ascii=False, default=str)
        print(f"结果已保存到 /workspace/batch_v217_30sets_results.json")

        return {
            'summary': {
                'total_periods': len(all_results),
                'total_tickets': total_tickets,
                'avg_front_hits': round(total_front/total_tickets, 4) if total_tickets else 0,
                'avg_back_hits': round(total_back/total_tickets, 4) if total_tickets else 0,
                'front3_plus': front3_plus,
                'front4_plus': front4_plus,
                'back2': back2,
                'front3_back2': front3_back2,
                'front_dist': front_dist,
                'back_dist': back_dist,
                'prize_counts': prize_counts,
            },
            'results': all_results,
        }

    # ==================== 回测: 5注/期 ====================
    def backtest_5sets(self):
        """5注/期回测 — 使用V213五宫五池逻辑"""
        ws = 25; n = len(self.draws); tt = 0; pc = Counter(); all_r = []; tfh = tbh = 0
        for i in range(ws, n):
            w = self.draws[:i]; t = self.draws[i]; per, date, af, ab = t
            sys.stdout.write(f"  {per}..."); sys.stdout.flush()
            try:
                pred = self.predict_5sets(w, date, per)
            except Exception as e:
                print(f"  {per} 错误: {e}")
                import traceback; traceback.print_exc()
                continue
            bf = bb = bpl = 0; bpr = '无奖'; tr = []
            for ticket in pred['tickets']:
                pf = ticket['front']; pb = ticket['back']
                fm = sorted(set(pf) & set(af)); bm = sorted(set(pb) & set(ab))
                nf = len(fm); nb = len(bm); tt += 1; tfh += nf; tbh += nb
                if nf > bf: bf = nf
                if nb > bb: bb = nb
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
                tr.append({'front_pred': pf, 'back_pred': pb, 'front_hit': list(fm), 'back_hit': list(bm),
                           'front_hit_n': nf, 'back_hit_n': nb, 'prize_level': pl, 'prize_name': pn,
                           'strategy': ticket.get('strategy', '')})
            if bpl > 0: pc[bpl] += 1
            all_r.append({'period': per, 'date': list(date), 'actual_front': af, 'actual_back': ab,
                          'best_hits': (bf, bb), 'best_prize': bpl, 'best_prize_name': bpr,
                          'has_prize': bpl > 0, 'has_3plus': bf >= 3, 'has_back2': bb == 2,
                          'front_hits': sum(t['front_hit_n'] for t in tr),
                          'back_hits': sum(t['back_hit_n'] for t in tr),
                          'tickets': tr, 'hexagram': pred.get('hexagram', '')})
        np_ = len(all_r); af_ = round(tfh / tt, 4) if tt > 0 else 0; ab_ = round(tbh / tt, 4) if tt > 0 else 0
        pc_ = {}
        for lv in range(1, 10): pc_[str(lv)] = pc.get(lv, 0)
        pc_['无奖'] = np_ - sum(pc.values())
        fh = {str(k): sum(1 for r in all_r if r['best_hits'][0] == k) for k in range(6)}
        bh = {str(k): sum(1 for r in all_r if r['best_hits'][1] == k) for k in range(3)}
        f3t = sum(1 for r in all_r if r['best_hits'][0] >= 3)
        f4t = sum(1 for r in all_r if r['best_hits'][0] >= 4)
        b2t = sum(1 for r in all_r if r['best_hits'][1] == 2)
        f3b2 = sum(1 for r in all_r if r['best_hits'][0] >= 3 and r['best_hits'][1] == 2)
        summary = {'total_periods': np_, 'total_tickets': tt, 'avg_front_hits_per_ticket': af_,
                   'avg_back_hits_per_ticket': ab_, 'front_hit_period_distribution': fh,
                   'back_hit_period_distribution': bh, 'front3plus_tickets': f3t,
                   'front4plus_tickets': f4t, 'back2_tickets': b2t,
                   'front3plus_back2_periods': f3b2, 'prize_counts': pc_}
        return {'summary': summary, 'results': all_r, 'prize_counts': pc, 'period_prizes': {}}


# ==================== 主程序 ====================
if __name__ == '__main__':
    with open('/workspace/all_draws_complete.json') as f:
        data = json.load(f)
    draws = [(d['period'], tuple(d['date']), d['front'], d['back']) for d in data]
    print(f"加载 {len(draws)} 期数据")

    p = DltV217()
    p.load(draws)

    print("\n" + "=" * 70)
    print("V217 = 紫薇多策略并行·50注超大覆盖")
    print("=" * 70)
    print("核心架构: 5个紫薇策略各10注 = 50注/期")
    print("策略1: 命宫定胆策略 — 命宫+身宫+三合宫号码为核心池")
    print("策略2: 四化暴击策略 — 化禄/化权/化科号码获得暴击权重")
    print("策略3: 星曜亮度策略 — 星曜庙旺(亮度≥2)的宫位号码获得高权重")
    print("策略4: 三方四正策略 — 三合宫+对宫的能量叠加作为评分基础")
    print("策略5: 数据驱动策略 — 以近期数据为主，紫薇评分仅作为微调")
    print("=" * 70)

    # ===== 50注回测 =====
    print("\n" + "=" * 70)
    r50 = p.backtest_50sets()
    print(f"\n50注回测结果已保存到 /workspace/batch_v217_50sets_results.json")

    # ===== 5注回测 =====
    print("\n" + "=" * 70)
    print("\n[V217 5注/期 回测]")
    print("策略: 紫薇五宫定池·数据驱动填充·五注五源(保留V213)")
    r5 = p.backtest_5sets()
    with open('/workspace/batch_v217_5sets_results.json', 'w', encoding='utf-8') as f:
        json.dump(r5, f, ensure_ascii=False, indent=2)
    s5 = r5['summary']
    print("\n" + "-" * 60)
    print("V217 5注/期 关键指标")
    print("-" * 60)
    print(f"回测期数: {s5['total_periods']}")
    print(f"总注数: {s5['total_tickets']}")
    print(f"平均前区命中/注: {s5['avg_front_hits_per_ticket']}")
    print(f"平均后区命中/注: {s5['avg_back_hits_per_ticket']}")
    print(f"前区3+命中期数: {s5['front3plus_tickets']}")
    print(f"前区4+命中期数: {s5['front4plus_tickets']}")
    print(f"后区2命中期数: {s5['back2_tickets']}")
    print(f"前区3+后区2: {s5['front3plus_back2_periods']}")
    print()
    print("前区命中分布(期):")
    for k in ['0','1','2','3','4','5']:
        print(f"  命中{k}个: {s5['front_hit_period_distribution'].get(k, 0)}期")
    print("后区命中分布(期):")
    for k in ['0','1','2']:
        print(f"  命中{k}个: {s5['back_hit_period_distribution'].get(k, 0)}期")
    print()
    print("奖项统计:")
    pn = {1:'一等奖',2:'二等奖',3:'三等奖',4:'四等奖',5:'五等奖',6:'六等奖',7:'七等奖',8:'八等奖',9:'九等奖'}
    for lv in range(1, 10):
        cnt = s5['prize_counts'].get(str(lv), 0)
        if cnt > 0: print(f"  {pn[lv]}: {cnt}次")
    print(f"  无奖: {s5['prize_counts'].get('无奖', 0)}期")
    print(f"结果已保存到 /workspace/batch_v217_5sets_results.json")

    print("\n" + "=" * 70)
    print("V217 回测完成!")
    print("=" * 70)
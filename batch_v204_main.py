#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V204 — 紫薇主导·大限驱动·流年暴击·全息融合
=====================================================

【V204 核心创新 — 深度紫薇斗数全息驱动】
《孙子兵法》:"知彼知己，百战不殆；不知彼而知己，一胜一负；不知彼不知己，每战必殆。"

V203: 紫薇圈定五行 → 过滤弱五行号码 → 紫薇旺五行候选池 → 组合优化
V204: 紫薇主导评分(70%紫薇+30%数据) → 深度紫薇12维度 → 大限/流年/自化/亮度

V204 核心变革:
1. 星曜亮度: 庙旺利陷系统, 每颗星在12宫位的亮度能量
2. 大限驱动: 10年大限宫位+三方四正能量加权
3. 流年四化: 流年天干四化宫位暴击
4. 自化飞星: 宫位天干自化/飞星能量
5. 紫薇主导评分: 70%紫薇 + 30%数据
6. 5大新策略: 大限驱动/流年四化/自化飞星/命宫联动/全息融合

5注/期 — 紫薇主导! 大限驱动! 流年暴击! 全息融合!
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


# ==================== 深度紫薇斗数引擎(V204深度版) ====================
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

# ==================== V204 新增: 星曜亮度(庙旺利陷) ====================
# 2=庙(最强), 1=旺(强), 0=平(中性), -1=陷(弱)
# 索引0-11对应子丑寅卯辰巳午未申酉戌亥
STAR_BRIGHTNESS = {
    '紫微': {2:2,3:2,8:2, 6:1,10:1, 0:0,1:0,5:0,11:0},
    '天机': {2:2,3:2,4:2, 1:1,5:1,6:1, 0:0,7:0,8:0,9:0,10:0,11:0},
    '太阳': {2:2,3:2,4:2,5:2,6:2,7:2, 8:1,9:1, 0:0,1:0,11:0, 10:-1},
    '武曲': {4:2,10:2,1:2,7:2, 2:1,3:1,8:1, 0:0,5:0,6:0,9:0,11:0},
    '天同': {2:2,3:2,4:2,5:2,6:2,8:2, 9:1,10:1,11:1, 0:0,1:0,7:0},
    '廉贞': {2:2,3:2,4:2,5:2,6:2,7:2,8:2, 10:0,11:0, 0:-1,1:-1,9:-1},
    '天府': {2:2,3:2,4:2,5:2,6:2,7:2,8:2, 10:0,11:0, 0:-1,1:-1,9:-1},
    '太阴': {2:2,3:2,4:2,5:2,6:2,7:2, 8:1,9:1,10:1, 0:0,1:0,11:0},
    '贪狼': {2:2,3:2,4:2,6:2,7:2, 8:1,9:1,10:1,11:1, 0:0,1:0,5:0},
    '巨门': {2:2,3:2,4:2,5:2,6:2, 8:1,9:1,10:1,11:1, 0:0,1:0,7:0},
    '天相': {2:2,3:2,4:2,5:2,6:2,7:2,8:2, 10:0,11:0, 0:-1,1:-1,9:-1},
    '天梁': {2:2,3:2,4:2,6:2,7:2,8:2, 9:1,10:1,11:1, 0:0,1:0,5:0},
    '七杀': {2:2,3:2,4:2,6:2,7:2,8:2, 9:1,10:1,11:1, 0:0,1:0,5:0},
    '破军': {2:2,3:2,4:2,6:2,7:2, 5:1,8:1,9:1,10:1,11:1, 0:0,1:0},
    '文昌': {4:2,5:2,6:2,7:2,8:2,9:2, 2:1,3:1,10:1,11:1, 0:0,1:0},
    '文曲': {4:2,5:2,6:2,7:2,8:2,9:2, 2:1,3:1,10:1,11:1, 0:0,1:0},
    '左辅': {4:2,5:2,6:2,7:2,8:2, 2:1,3:1,9:1,10:1,11:1, 0:0,1:0},
    '右弼': {4:2,5:2,6:2,7:2,8:2, 2:1,3:1,9:1,10:1,11:1, 0:0,1:0},
    '禄存': {2:2,3:2,4:2,5:2,6:2,7:2,8:2, 9:1,10:1,11:1, 0:0,1:0},
}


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


# ==================== V204 新增: 星曜亮度计算 ====================
def get_star_brightness(stars_in_palace, palace_zhi_idx):
    """Calculate star brightness energy for a palace"""
    total = 0.0
    for star in stars_in_palace:
        if star in STAR_BRIGHTNESS:
            brightness = STAR_BRIGHTNESS[star].get(palace_zhi_idx, 0)
            total += brightness * 1.5  # 亮度权重
    return total


# ==================== V204 新增: 大限计算 ====================
def get_da_xian(ming_zhi_idx, birth_year, current_year, year_gan, wxju_num):
    """
    大限计算
    阳男阴女顺行, 阴男阳女逆行
    """
    tg_idx = TIAN_GAN.index(year_gan)
    is_yang = (tg_idx % 2 == 0)  # 甲丙戊庚壬为阳
    # 假设性别为男
    direction = 1 if is_yang else -1  # 顺行(+1) or 逆行(-1)

    age = current_year - birth_year
    # 五行局决定起运年龄
    wxju_start = {2: 2, 3: 3, 4: 4, 5: 5, 6: 6}  # 水二局2岁起, 木三局3岁起...
    start_age = wxju_start.get(wxju_num, 2)

    if age < start_age:
        return ming_zhi_idx, 0  # 未起运

    # 大限每10年一宫
    steps = (age - start_age) // 10
    da_xian_idx = (ming_zhi_idx + steps * direction) % 12

    return da_xian_idx, age - start_age - steps * 10  # 返回大限宫位索引和在大限中的年数


# ==================== V204 新增: 流年计算 ====================
def get_liu_nian(year):
    """流年四化"""
    year_gan = TIAN_GAN[(year - 4) % 10]
    year_zhi_idx = (year - 4) % 12
    liu_nian_sihua = SI_HUA.get(year_gan, {})
    return year_gan, year_zhi_idx, liu_nian_sihua


# ==================== V204 新增: 自化飞星计算 ====================
def get_zi_hua_energy(palace_gans, all_stars):
    """
    每个宫位天干的自化飞星能量
    宫位天干产生四化，若化星在该宫位，为自化
    若化星飞到其他宫位，为飞星
    """
    zi_hua_energy = [0.0] * 12
    fei_xing_energy = [0.0] * 12

    for i, gan in enumerate(palace_gans):
        sihua = SI_HUA.get(gan, {})
        for hua_type, hua_star in sihua.items():
            hua_energy = {'禄': 5.0, '权': 3.0, '科': 2.0, '忌': -1.0}.get(hua_type, 0)
            # Find which palace this star is in
            star_palace = None
            for star, pos in all_stars.items():
                if star == hua_star:
                    for pi, pz in enumerate(DI_ZHI):
                        if pz == pos:
                            star_palace = pi
                            break
                    break
            if star_palace is not None:
                if star_palace == i:
                    zi_hua_energy[star_palace] += hua_energy * 2.0  # 自化加倍
                else:
                    fei_xing_energy[star_palace] += hua_energy  # 飞星至目标宫位

    return zi_hua_energy, fei_xing_energy


# ==================== V204 增强版: compute_ziwei (含大限/流年/自化/亮度) ====================
def compute_ziwei(date, hour=21, birth_year=1990, current_year=None):
    """深度紫薇斗数计算 (V204: 含大限/流年/自化/亮度)"""
    y, m, d = date; hour_zhi = HOUR_ZHI_MAP.get(hour, 1)
    if current_year is None: current_year = y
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

    # ---- V204 新增: 星曜亮度 ----
    star_brightness = [0.0] * 12
    for i in range(12):
        dz = DI_ZHI[i]
        stars_in = get_palace_stars(all_stars, dz)
        star_brightness[i] = get_star_brightness(stars_in, i)

    # ---- V204 新增: 大限 ----
    da_xian_idx, da_xian_year = get_da_xian(ming_zhi, birth_year, current_year, ganzhi['year_gan'], wxju_num)

    # ---- V204 新增: 流年 ----
    liu_nian_year_gan, liu_nian_zhi_idx, liu_nian_sihua = get_liu_nian(current_year)

    # ---- V204 新增: 自化飞星 ----
    zi_hua_energy, fei_xing_energy = get_zi_hua_energy(palace_gans, all_stars)

    # ---- V204 新增: 大限能量加权 ----
    da_xian_palace_energy = [0.0] * 12
    # 大限宫位本身能量最高
    da_xian_palace_energy[da_xian_idx] = 10.0
    # 三方(财帛+官禄)
    for sf_idx in SANFANG_MAP.get(da_xian_idx, []):
        da_xian_palace_energy[sf_idx] = 5.0
    # 四正(迁移)
    sz_idx = SIZHENG_MAP.get(da_xian_idx, (da_xian_idx + 6) % 12)
    da_xian_palace_energy[sz_idx] = 3.0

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
        sz_idx_local = SIZHENG_MAP.get(i, (i+6)%12)
        sizheng_energy = 0.0
        for sz_star in get_palace_stars(all_stars, DI_ZHI[sz_idx_local]):
            base = 0.3
            for hua_type, hua_star in sihua.items():
                if hua_star == sz_star:
                    base *= (1.0 + {'禄':1.0, '权':0.8, '科':0.5, '忌':-0.3}.get(hua_type, 0) * 0.3)
            sizheng_energy += base
        special_bonus = (5.0 if i == ming_zhi else 0) + (3.0 if i == shen_zhi else 0)
        # V204: 加上亮度、大限、自化飞星能量
        brightness_bonus = star_brightness[i] * 1.0
        da_xian_bonus = da_xian_palace_energy[i] * 2.0
        zi_hua_bonus = zi_hua_energy[i] * 1.0 + fei_xing_energy[i] * 0.5
        total_energy = (star_energy * 2.0 + combo_energy * 2.0 + sanfang_energy * 1.5
                        + sizheng_energy * 1.0 + luck_energy * 1.0 + special_bonus
                        + brightness_bonus + da_xian_bonus + zi_hua_bonus)
        palace_info[dz] = {'name': PALACE_NAMES[i], 'index': i, 'stars': stars_in,
            'star_energy': star_energy, 'combo_energy': combo_energy, 'luck_energy': luck_energy,
            'sanfang_energy': sanfang_energy, 'sizheng_energy': sizheng_energy,
            'special_bonus': special_bonus, 'brightness': star_brightness[i],
            'da_xian_bonus': da_xian_bonus, 'zi_hua_bonus': zi_hua_bonus,
            'total_energy': total_energy}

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

    # ---- V204 新增: 流年四化宫位索引 ----
    liu_nian_hua_palaces = {}
    for hua_type, hua_star in liu_nian_sihua.items():
        if hua_star in all_stars:
            hua_pos = all_stars[hua_star]
            for i, dz in enumerate(DI_ZHI):
                if dz == hua_pos:
                    liu_nian_hua_palaces[hua_type] = i
                    break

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
        # V204 新增字段
        'star_brightness': star_brightness,
        'da_xian_idx': da_xian_idx, 'da_xian_year': da_xian_year,
        'da_xian_palace_energy': da_xian_palace_energy,
        'liu_nian_year_gan': liu_nian_year_gan, 'liu_nian_zhi_idx': liu_nian_zhi_idx,
        'liu_nian_sihua': liu_nian_sihua, 'liu_nian_hua_palaces': liu_nian_hua_palaces,
        'zi_hua_energy': zi_hua_energy, 'fei_xing_energy': fei_xing_energy,
    }


# ==================== 六爻 ====================
def get_hour_zhi(hour):
    return {23:1,0:1,1:2,2:2,3:3,4:3,5:5,6:5,7:5,8:5,9:6,10:6,11:7,12:7,13:8,14:8,15:9,16:9,17:10,18:10,19:11,20:11,21:12,22:12}.get(hour,12)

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


class DltV204:
    """V204 — 紫薇主导·大限驱动·流年暴击·全息融合"""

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

    def build_cooc_matrix(self, window):
        cooc = [[0]*35 for _ in range(12)]
        for _, _, f, b in window:
            for bn in b:
                for fn in f: cooc[bn-1][fn-1] += 1
        return cooc

    def build_back_pair_cooc(self, window):
        pair_cooc = {}
        for bp in ALL_BACK_PAIRS: pair_cooc[bp] = [0]*35
        for _, _, f, b in window:
            bp = tuple(sorted(b))
            for fn in f: pair_cooc[bp][fn-1] += 1
        return pair_cooc

    # ==================== V196 纯数据前区评分(6维) ====================
    def score_front_data(self, window, date, hi, cooc, back_pairs, pair_cooc):
        """V196 纯数据前区评分(已验证18期前区3+)"""
        month=date[1]; mw=MONTH_WX_STATE.get(month,{})
        lq_w={'妻财':1.0,'官鬼':0.8,'父母':0.6,'子孙':0.5,'兄弟':0.3,'无关':0.0}
        n=len(window)
        miss=[n]*35
        for i,(_,_,f,_) in enumerate(reversed(window)):
            for x in f: miss[x-1]=min(miss[x-1],i)
        freq_hist=[0.0]*35
        for i,(_,_,f,_) in enumerate(reversed(window[-30:])):
            wt = 1.0 - (i / 30.0) * 0.7
            for x in f: freq_hist[x-1] += wt
        recent_back_freq=[0]*12
        for _,_,_,bk in window[-10:]:
            for bn in bk: recent_back_freq[bn-1] += 1
        back_freq=[0]*12
        for _,_,_,bk in window[-30:]:
            for bn in bk: back_freq[bn-1] += 1
        back_cooc_energy=[[0]*35 for _ in range(12)]
        for _,_,f,b in window[-50:]:
            for bn in b:
                for fn in f: back_cooc_energy[bn-1][fn-1] += 1
        top_back_pairs=[tuple(bp) if isinstance(bp,list) else bp for bp in back_pairs[:10]]
        pos_probs=[[0]*35 for _ in range(5)]
        for _,_,f,_ in window[-30:]:
            for pos in range(5): pos_probs[pos][f[pos]-1] += 1
        pos_ranges=[]
        for pos in range(5):
            probs=[(pos_probs[pos][i],i+1) for i in range(35)]
            probs.sort(key=lambda x:-x[0])
            pos_ranges.append([n for _,n in probs[:12]])
        scored_nums=[]
        for num in range(1,36):
            nw=WX_F_REV.get(num,''); yp=None
            for yi,rr in YR.items():
                if num in rr: yp=yi; break
            if yp is None or not nw: continue
            cooc_score=0.0
            for bp in top_back_pairs:
                pw=2.0; b1,b2=bp
                if recent_back_freq[b1-1]>0: pw*=1.3
                if recent_back_freq[b2-1]>0: pw*=1.3
                cooc_score+=pair_cooc.get(bp,[0]*35)[num-1]*pw*2.0
            for bn in range(1,13):
                bw=1.0+back_freq[bn-1]*0.1
                cooc_score+=back_cooc_energy[bn-1][num-1]*bw*0.5
            cooc_score+=sum(cooc[bn-1][num-1] for bn in range(1,13))*0.5
            hist_score=freq_hist[num-1]*2.5
            recent_trend=sum((1.0-i*0.15)*3.0 for i,(_,_,f,_) in enumerate(reversed(window[-5:])) if num in f)
            pos_score=sum(2.0 for pos in range(5) if num in pos_ranges[pos])
            miss_score=min(5.0,miss[num-1]/4.0)
            yps=0
            if yp==hi['shi']: yps=2.0
            elif yp==hi['ying']: yps=1.5
            elif yp==hi['gua']['dong_yao']: yps=1.0
            elif yp in hi['cai_yaos']: yps=0.8
            elif yp in hi['guan_yaos']: yps=0.5
            elif yp in hi['fu_yaos']: yps=0.3
            elif yp in hi['zi_yaos']: yps=0.2
            wxs=0
            if nw==hi['yong_shen']: wxs=2.0
            elif hi['yuan_shen'] and nw==hi['yuan_shen']: wxs=1.5
            elif hi['ji_shen'] and nw==hi['ji_shen']: wxs=-1.0
            lqs=lq_w.get(hi['liuqin_yao'][yp],0)*1.0
            hex_score=yps+wxs+lqs
            st=mw.get(nw,'休')
            sw=WX_STATE_VAL.get(st,0)*5.0
            total=cooc_score+hist_score+recent_trend+pos_score+miss_score+hex_score+sw
            scored_nums.append((total,num,yp,nw,st,{'cooc':round(cooc_score,2),'hist':round(hist_score,2),'trend':round(recent_trend,2),'pos':round(pos_score,1),'miss':round(miss_score,2),'hex':round(hex_score,1),'sw':round(sw,1)}))
        scored_nums.sort(key=lambda x:-x[0])
        return scored_nums,pos_ranges

    # ==================== V200 深度紫薇后区评分 ====================
    def score_back_ziwei(self, window, date, hi, ziwei):
        """V200 深度紫薇后区评分"""
        month=date[1]; mw=MONTH_WX_STATE.get(month,{})
        palace_info=ziwei['palace_info']; ming_zhi=ziwei['ming_zhi_idx']; shen_zhi=ziwei['shen_zhi_idx']
        back_freq_30=[0]*12
        for _,_,_,bk in window[-30:]:
            for bn in bk: back_freq_30[bn-1]+=1
        back_freq_10=[0]*12
        for _,_,_,bk in window[-10:]:
            for bn in bk: back_freq_10[bn-1]+=1
        n=len(window); back_miss=[n]*12
        for i,(_,_,_,bk) in enumerate(reversed(window)):
            for bn in bk: back_miss[bn-1]=min(back_miss[bn-1],i)
        scored=[]
        for bp in ALL_BACK_PAIRS:
            b1,b2=bp; w1,w2=WX_B_REV.get(b1,''),WX_B_REV.get(b2,'')
            s=0.0; zhi1=BACK_ZHI[b1]; zhi2=BACK_ZHI[b2]
            pi1=palace_info.get(zhi1,{}); pi2=palace_info.get(zhi2,{})
            s+=pi1.get('total_energy',0)*3.0+pi2.get('total_energy',0)*3.0
            s+=pi1.get('star_energy',0)*2.0+pi2.get('star_energy',0)*2.0
            for hua_type,hpa_idx in ziwei.get('hua_palace_indices',{}).items():
                for bn in [b1,b2]:
                    bz=bn-1
                    if bz==hpa_idx: s+={'禄':10.0,'权':6.0,'科':4.0,'忌':-2.0}.get(hua_type,0)
                    if bz in SANFANG_MAP.get(hpa_idx,[]): s+={'禄':5.0,'权':3.0,'科':2.0,'忌':-1.0}.get(hua_type,0)*0.5
            for bn in [b1,b2]:
                bz=bn-1
                if w1: s+=ziwei['hua_wx_energy'].get(w1,0)*3.0
                if w2: s+=ziwei['hua_wx_energy'].get(w2,0)*3.0
                if bz==ming_zhi: s+=8.0
                elif bz==shen_zhi: s+=5.0
                elif bz==(ming_zhi+6)%12: s+=4.0
                elif bz==4: s+=3.0
                elif bz==8: s+=3.0
            for bn in [b1,b2]:
                bz=bn-1; dz=DI_ZHI[bz]; bpi=palace_info.get(dz,{})
                s+=bpi.get('sanfang_energy',0)*2.0+bpi.get('sizheng_energy',0)*1.5
                s+=bpi.get('combo_energy',0)*2.0+bpi.get('luck_energy',0)*1.5
            s+=back_freq_30[b1-1]*1.0+back_freq_30[b2-1]*1.0
            s+=back_freq_10[b1-1]*1.5+back_freq_10[b2-1]*1.5
            mv=min(back_miss[b1-1],back_miss[b2-1])
            if mv>=5: s+=8.0
            elif mv>=3: s+=4.0
            elif mv>=2: s+=2.0
            st1=mw.get(w1,'休'); st2=mw.get(w2,'休')
            s+=WX_STATE_VAL.get(st1,0)*10+WX_STATE_VAL.get(st2,0)*10
            if len(window)>0 and window[-1][3]:
                if b1 in window[-1][3]: s+=2
                if b2 in window[-1][3]: s+=2
            if w1 and w2:
                rel=get_wuxing_relation(w1,w2)
                if rel=='比和': s+=5
                elif rel in ('生','被生'): s+=3
            scored.append((s,list(bp)))
        scored.sort(key=lambda x:-x[0])
        return scored

    # ==================== V204 核心: 紫薇主导评分(70%紫薇+30%数据) ====================
    def score_front_ziwei_dominant(self, window, date, hi, cooc, back_pairs, pair_cooc, ziwei):
        """
        紫薇主导评分 (70%紫薇 + 30%数据)

        紫薇评分维度:
        1. 大限能量 (25%): 当前10年大限宫位及其三方四正
        2. 流年四化 (20%): 流年四化宫位暴击
        3. 自化飞星 (15%): 宫位自化/飞星能量
        4. 星曜亮度 (15%): 庙旺利陷能量
        5. 命宫体系 (15%): 命宫+身宫+财帛+官禄
        6. 四化暴击 (10%): 年干四化宫位暴击

        数据评分维度(30%):
        - V196共现 + 历史频率 + 遗漏 + 六爻
        """
        # ---- 先计算V196纯数据评分 ----
        sn, pos_ranges = self.score_front_data(window, date, hi, cooc, back_pairs, pair_cooc)

        # ---- 紫薇维度数据 ----
        ming_zhi = ziwei['ming_zhi_idx']
        shen_zhi = ziwei['shen_zhi_idx']
        da_xian_idx = ziwei['da_xian_idx']
        da_xian_palace_energy = ziwei['da_xian_palace_energy']
        liu_nian_sihua = ziwei['liu_nian_sihua']
        liu_nian_hua_palaces = ziwei['liu_nian_hua_palaces']
        zi_hua_energy = ziwei['zi_hua_energy']
        fei_xing_energy = ziwei['fei_xing_energy']
        star_brightness = ziwei['star_brightness']
        sihua = ziwei['sihua']
        hua_palace_indices = ziwei['hua_palace_indices']
        palace_info = ziwei['palace_info']

        # 计算每个号码的紫薇分数
        for idx, entry in enumerate(sn):
            total, num, yp, nw, st, details = entry
            num_zhi = F_NUM_POS.get(num, 1) - 1  # 0-5对应的宫位

            # 1. 大限能量 (25%)
            da_xian_score = 0.0
            # 号码所在宫位的大限能量
            da_xian_score += da_xian_palace_energy[num_zhi] * 3.0
            # 大限宫位的三方四正
            for sf_idx in SANFANG_MAP.get(da_xian_idx, []):
                if num_zhi == sf_idx:
                    da_xian_score += 5.0
            sz_idx = SIZHENG_MAP.get(da_xian_idx, (da_xian_idx + 6) % 12)
            if num_zhi == sz_idx:
                da_xian_score += 3.0
            # 大限宫位所在的地支五行能量
            da_xian_wx = ZHI_WX.get(da_xian_idx, '')
            if da_xian_wx and nw == da_xian_wx:
                da_xian_score += 8.0

            # 2. 流年四化 (20%)
            liu_nian_score = 0.0
            for hua_type, hpa_idx in liu_nian_hua_palaces.items():
                if num_zhi == hpa_idx:
                    liu_nian_score += {'禄': 12.0, '权': 8.0, '科': 5.0, '忌': -2.0}.get(hua_type, 0)
                # 流年四化宫位的三方
                if num_zhi in SANFANG_MAP.get(hpa_idx, []):
                    liu_nian_score += {'禄': 6.0, '权': 4.0, '科': 2.5, '忌': -1.0}.get(hua_type, 0) * 0.5
            # 流年地支本身
            liu_nian_zhi = ziwei['liu_nian_zhi_idx']
            if num_zhi == liu_nian_zhi:
                liu_nian_score += 5.0
            # 流年地支五行
            liu_nian_wx = ZHI_WX.get(liu_nian_zhi, '')
            if liu_nian_wx and nw == liu_nian_wx:
                liu_nian_score += 6.0

            # 3. 自化飞星 (15%)
            zi_hua_score = 0.0
            zi_hua_score += zi_hua_energy[num_zhi] * 2.0
            zi_hua_score += fei_xing_energy[num_zhi] * 1.0
            # 自化飞星到达的宫位五行
            for i in range(12):
                if zi_hua_energy[i] > 0:
                    i_wx = ZHI_WX.get(i, '')
                    if i_wx and nw == i_wx:
                        zi_hua_score += zi_hua_energy[i] * 0.5

            # 4. 星曜亮度 (15%)
            brightness_score = 0.0
            brightness_score += star_brightness[num_zhi] * 2.0
            # 亮度高的宫位五行
            for i in range(12):
                if star_brightness[i] > 0:
                    i_wx = ZHI_WX.get(i, '')
                    if i_wx and nw == i_wx:
                        brightness_score += star_brightness[i] * 1.0

            # 5. 命宫体系 (15%)
            ming_system_score = 0.0
            key_palaces = [ming_zhi, shen_zhi, 4, 8]  # 命宫, 身宫, 财帛, 官禄
            for kp in key_palaces:
                if num_zhi == kp:
                    ming_system_score += 10.0
                if num_zhi in SANFANG_MAP.get(kp, []):
                    ming_system_score += 5.0
                kp_wx = ZHI_WX.get(kp, '')
                if kp_wx and nw == kp_wx:
                    ming_system_score += 3.0

            # 6. 四化暴击 (10%)
            sihua_score = 0.0
            for hua_type, hpa_idx in hua_palace_indices.items():
                if num_zhi == hpa_idx:
                    sihua_score += {'禄': 10.0, '权': 6.0, '科': 4.0, '忌': -1.0}.get(hua_type, 0)
                if num_zhi in SANFANG_MAP.get(hpa_idx, []):
                    sihua_score += {'禄': 5.0, '权': 3.0, '科': 2.0, '忌': -0.5}.get(hua_type, 0) * 0.5

            # 紫薇总分 (70%权重)
            zw_total = (da_xian_score * 0.25 + liu_nian_score * 0.20 + zi_hua_score * 0.15
                        + brightness_score * 0.15 + ming_system_score * 0.15 + sihua_score * 0.10)

            # 数据分数归一化(30%权重)
            data_score = total

            # 综合评分: 70%紫薇 + 30%数据
            combined_score = zw_total * 0.70 + data_score * 0.30

            # 更新评分
            sn[idx] = (combined_score, num, yp, nw, st, {
                **details,
                'zw_da_xian': round(da_xian_score, 2),
                'zw_liu_nian': round(liu_nian_score, 2),
                'zw_zi_hua': round(zi_hua_score, 2),
                'zw_brightness': round(brightness_score, 2),
                'zw_ming_system': round(ming_system_score, 2),
                'zw_sihua': round(sihua_score, 2),
                'zw_total': round(zw_total, 2),
                'combined': round(combined_score, 2),
            })

        # 按综合评分排序
        sn.sort(key=lambda x: -x[0])
        return sn, pos_ranges

    # ==================== V203 紫薇圈定五行过滤 ====================
    def get_ziwei_filtered_pool(self, scored_nums, ziwei, keep_top_wx=3):
        """
        Zi Wei filtering: keep only numbers from the top N five-elements.
        """
        wx_palace = ziwei['wx_palace_energy']
        hua_wx = ziwei['hua_wx_energy']
        star_wx = ziwei['star_wx_energy']

        combined = {}
        for wx in ALL_WX:
            combined[wx] = wx_palace.get(wx, 0) + hua_wx.get(wx, 0) * 3.0 + star_wx.get(wx, 0) * 2.0

        sihua = ziwei.get('sihua', {})
        for hua_type, hua_star in sihua.items():
            hua_star_wx = STAR_WX.get(hua_star, '')
            if hua_star_wx and hua_star_wx in combined:
                mult = {'禄': 5.0, '权': 3.0, '科': 2.0, '忌': -1.0}.get(hua_type, 0)
                combined[hua_star_wx] += mult * 10.0

        ming_zhi_idx = ziwei.get('ming_zhi_idx', 0)
        ming_palace_wx = ZHI_WX.get(ming_zhi_idx, '')
        if ming_palace_wx and ming_palace_wx in combined:
            combined[ming_palace_wx] += 15.0

        ranked = sorted(combined.items(), key=lambda x: -x[1])
        keep_wx = {wx for wx, energy in ranked[:keep_top_wx]}
        filtered = [entry for entry in scored_nums if entry[3] in keep_wx]

        if len(filtered) < 10 and keep_top_wx < 5:
            return self.get_ziwei_filtered_pool(scored_nums, ziwei, keep_top_wx + 1)

        return filtered, keep_wx, combined

    # ==================== V204 组合优化评分(在紫薇主导评分候选池上) ====================
    def score_combinations(self, filtered_pool, window=[]):
        """评分所有5码组合"""
        from itertools import combinations

        candidates = [entry[1] for entry in filtered_pool]
        candidate_scores = {entry[1]: entry[0] for entry in filtered_pool if entry[1] in candidates}
        candidate_wx = {n: WX_F_REV.get(n, '') for n in candidates}

        historical_combo_scores = {}
        for _, _, f, _ in window:
            ft = tuple(sorted(f))
            historical_combo_scores[ft] = historical_combo_scores.get(ft, 0) + 1

        scored_combos = []
        for combo in combinations(candidates, 5):
            combo = sorted(combo)
            combo_score = 0.0
            indiv_score = sum(candidate_scores.get(n, 0) for n in combo)
            combo_score += indiv_score * 1.0

            positions = set()
            for n in combo:
                for yi, rr in YR.items():
                    if n in rr:
                        positions.add(yi)
                        break
            pos_diversity = len(positions)
            pos_bonus = 0.0
            if pos_diversity >= 5: pos_bonus = 50.0
            elif pos_diversity == 4: pos_bonus = 30.0
            elif pos_diversity >= 3: pos_bonus = 15.0
            combo_score += pos_bonus * 1.0

            wxs = set()
            for n in combo:
                wx = WX_F_REV.get(n, '')
                if wx: wxs.add(wx)
            wx_diversity = len(wxs)
            wx_bonus = 0.0
            if wx_diversity >= 4: wx_bonus = 40.0
            elif wx_diversity == 3: wx_bonus = 25.0
            elif wx_diversity >= 2: wx_bonus = 10.0
            combo_score += wx_bonus * 1.0

            hist_score = 0.0
            ct = tuple(combo)
            for hist_combo, freq in historical_combo_scores.items():
                overlap = len(set(ct) & set(hist_combo))
                if overlap >= 4: hist_score += freq * 20.0
                elif overlap == 3: hist_score += freq * 5.0
            recent_window = window[-10:] if len(window) >= 10 else window
            for _, _, f, _ in recent_window:
                overlap = len(set(ct) & set(f))
                if overlap >= 3: hist_score += 5.0
            combo_score += hist_score * 1.0

            penalty = 0.0
            for i in range(4):
                if combo[i+1] - combo[i] == 1: penalty -= 15.0
                elif combo[i+1] - combo[i] == 2: penalty -= 5.0
            intervals = [combo[i+1] - combo[i] for i in range(4)]
            avg_interval = sum(intervals) / 4
            if avg_interval < 3: penalty -= 20.0
            elif avg_interval > 15: penalty -= 10.0
            combo_score += penalty * 1.0

            scored_combos.append((combo_score, combo, indiv_score, pos_diversity, wx_diversity, hist_score, penalty))

        scored_combos.sort(key=lambda x: -x[0])

        top_combos = []
        seen_sets = []
        for score, combo, *rest in scored_combos:
            combo_set = set(combo)
            is_unique = True
            for existing in seen_sets:
                if len(combo_set & existing) >= 4:
                    is_unique = False
                    break
            if is_unique:
                top_combos.append((score, combo))
                seen_sets.append(combo_set)
                if len(top_combos) >= 5:
                    break

        return top_combos

    # ==================== V204 5大策略 ====================
    def _get_strategy_A_pool(self, ziwei, scored_nums):
        """策略A (大限驱动): 大限宫位+三方四正对应的号码优先"""
        da_xian_idx = ziwei['da_xian_idx']
        da_xian_palace_energy = ziwei['da_xian_palace_energy']

        # 大限高能量宫位
        high_energy_palaces = [i for i in range(12) if da_xian_palace_energy[i] >= 3.0]
        high_energy_wxs = set()
        for pi in high_energy_palaces:
            pw = ZHI_WX.get(pi, '')
            if pw: high_energy_wxs.add(pw)

        # 优先大限宫位五行号码
        pool = [e for e in scored_nums if e[3] in high_energy_wxs]
        if len(pool) < 15:
            # 补充非大限但评分高的号码
            remaining = [e for e in scored_nums if e[3] not in high_energy_wxs]
            pool.extend(remaining[:15-len(pool)])
        return pool[:20]

    def _get_strategy_B_pool(self, ziwei, scored_nums):
        """策略B (流年四化): 流年四化宫位号码优先"""
        liu_nian_hua_palaces = ziwei['liu_nian_hua_palaces']
        liu_nian_zhi_idx = ziwei['liu_nian_zhi_idx']

        # 流年四化宫位 + 流年地支
        liu_nian_palaces = set(liu_nian_hua_palaces.values())
        liu_nian_palaces.add(liu_nian_zhi_idx)
        # 加上三方
        for hp in list(liu_nian_palaces):
            for sf in SANFANG_MAP.get(hp, []):
                liu_nian_palaces.add(sf)

        liu_nian_wxs = set()
        for pi in liu_nian_palaces:
            pw = ZHI_WX.get(pi, '')
            if pw: liu_nian_wxs.add(pw)

        pool = [e for e in scored_nums if e[3] in liu_nian_wxs]
        if len(pool) < 15:
            remaining = [e for e in scored_nums if e[3] not in liu_nian_wxs]
            pool.extend(remaining[:15-len(pool)])
        return pool[:20]

    def _get_strategy_C_pool(self, ziwei, scored_nums):
        """策略C (自化飞星): 自化/飞星能量高的宫位五行号码优先"""
        zi_hua_energy = ziwei['zi_hua_energy']
        fei_xing_energy = ziwei['fei_xing_energy']

        # 自化+飞星综合能量
        combined_zh = [zi_hua_energy[i] + fei_xing_energy[i] * 0.5 for i in range(12)]
        top_zh_indices = sorted(range(12), key=lambda i: -combined_zh[i])[:4]
        zh_wxs = set()
        for pi in top_zh_indices:
            pw = ZHI_WX.get(pi, '')
            if pw: zh_wxs.add(pw)

        pool = [e for e in scored_nums if e[3] in zh_wxs]
        if len(pool) < 15:
            remaining = [e for e in scored_nums if e[3] not in zh_wxs]
            pool.extend(remaining[:15-len(pool)])
        return pool[:20]

    def _get_strategy_D_pool(self, ziwei, scored_nums):
        """策略D (命宫联动): 命宫+身宫+财帛+官禄宫位五行优先"""
        ming_zhi = ziwei['ming_zhi_idx']
        shen_zhi = ziwei['shen_zhi_idx']
        key_palaces = [ming_zhi, shen_zhi, 4, 8]  # 命宫, 身宫, 财帛, 官禄
        # 加上三方四正
        all_key = set(key_palaces)
        for kp in key_palaces:
            for sf in SANFANG_MAP.get(kp, []):
                all_key.add(sf)
            all_key.add(SIZHENG_MAP.get(kp, (kp+6)%12))

        key_wxs = set()
        for pi in all_key:
            pw = ZHI_WX.get(pi, '')
            if pw: key_wxs.add(pw)

        pool = [e for e in scored_nums if e[3] in key_wxs]
        if len(pool) < 15:
            remaining = [e for e in scored_nums if e[3] not in key_wxs]
            pool.extend(remaining[:15-len(pool)])
        return pool[:20]

    def _get_strategy_E_pool(self, ziwei, scored_nums):
        """策略E (全息融合): 所有维度综合, 取紫薇评分最高的号码"""
        # 直接取紫薇综合评分最高的前25个号码
        return scored_nums[:25]

    # ==================== V204 预测 ====================
    def predict_5sets(self, window, date, period, **kw):
        """
        V204 5注预测 — 紫薇主导·大限驱动·流年暴击·全息融合
        ======================================================
        核心:
        1. 紫薇主导评分: 70%紫薇深度12维度 + 30%数据
        2. 5大新策略: 大限驱动/流年四化/自化飞星/命宫联动/全息融合
        3. 五星冲奖: 5注/期 — 紫薇主导! 大限驱动! 流年暴击! 全息融合!
        """
        hi = self.analyze_hexagram(date)
        ziwei = compute_ziwei(date, birth_year=1990, current_year=date[0])
        cooc = self.build_cooc_matrix(window)
        pair_cooc = self.build_back_pair_cooc(window)

        back_scores = self.score_back_ziwei(window, date, hi, ziwei)
        back_pairs = [bp for _, bp in back_scores]

        # V204: 紫薇主导评分 (70%紫薇 + 30%数据)
        sn, pos_ranges = self.score_front_ziwei_dominant(window, date, hi, cooc, back_pairs, pair_cooc, ziwei)

        # V203: 紫薇五行过滤 (保留)
        filtered_pool, keep_wx, wx_energy = self.get_ziwei_filtered_pool(sn, ziwei, keep_top_wx=3)

        # V204: 5大策略
        strategy_pools = {
            'A': self._get_strategy_A_pool(ziwei, filtered_pool),
            'B': self._get_strategy_B_pool(ziwei, filtered_pool),
            'C': self._get_strategy_C_pool(ziwei, filtered_pool),
            'D': self._get_strategy_D_pool(ziwei, filtered_pool),
            'E': self._get_strategy_E_pool(ziwei, filtered_pool),
        }

        strategy_names = {
            'A': 'V204-A 大限驱动',
            'B': 'V204-B 流年四化',
            'C': 'V204-C 自化飞星',
            'D': 'V204-D 命宫联动',
            'E': 'V204-E 全息融合',
        }

        tickets = []
        for i, skey in enumerate(['A', 'B', 'C', 'D', 'E']):
            pool = strategy_pools[skey]
            top_combos = self.score_combinations(pool, window=window)
            if top_combos:
                combo = top_combos[0][1]
            else:
                # fallback: take top 5 numbers from pool
                combo = sorted([e[1] for e in pool[:5]])

            bp = back_pairs[i] if i < len(back_pairs) else back_pairs[-1]
            tickets.append({'front': sorted(combo), 'back': bp, 'strategy': strategy_names[skey]})

        # Check front duplicates
        seen_fronts = set()
        for i, t in enumerate(tickets):
            ft = tuple(t['front'])
            if ft in seen_fronts:
                # Try to use a different back pair
                alt_idx = (i + 5) % len(back_pairs)
                tickets[i]['back'] = back_pairs[alt_idx]
                tickets[i]['strategy'] = f'V204-F 备选#{alt_idx}'
            seen_fronts.add(tuple(t['front']))

        return {
            'period': period, 'date': list(date), 'model': 'V204',
            'hexagram': hi['hexagram'],
            'changing_hexagram': hi['changing_gua']['hexagram'],
            'ti_yong_rel': hi['ti_yong_rel'],
            'yong_shen': hi['yong_shen'],
            'ziwei_ming_palace': ziwei['ming_palace'],
            'ziwei_sihua': ziwei['sihua'],
            'ziwei_keep_wx': list(keep_wx),
            'ziwei_wx_energy': {k: round(v, 2) for k, v in wx_energy.items()},
            'ziwei_da_xian_idx': ziwei['da_xian_idx'],
            'ziwei_da_xian_palace': PALACE_NAMES[ziwei['da_xian_idx']],
            'ziwei_liu_nian_gan': ziwei['liu_nian_year_gan'],
            'ziwei_liu_nian_sihua': ziwei['liu_nian_sihua'],
            'tickets': tickets[:5]
        }

    def backtest_5sets(self):
        """5注/期回测 (与V203保持相同)"""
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
    p=DltV204(); p.load(draws)
    print("\n"+"="*70)
    print("V204 = 紫薇主导·大限驱动·流年暴击·全息融合")
    print("="*70)
    print("核心创新: 紫薇主导评分(70%紫薇+30%数据)")
    print("紫薇6维度: 大限能量(25%) + 流年四化(20%) + 自化飞星(15%)")
    print("          + 星曜亮度(15%) + 命宫体系(15%) + 四化暴击(10%)")
    print("="*70)
    print("策略A(1注): 大限驱动 — 大限宫位+三方四正")
    print("策略B(1注): 流年四化 — 流年四化宫位暴击")
    print("策略C(1注): 自化飞星 — 自化/飞星能量")
    print("策略D(1注): 命宫联动 — 命宫+身宫+财帛+官禄")
    print("策略E(1注): 全息融合 — 所有维度综合")
    print("5注/期 — 紫薇主导! 大限驱动! 流年暴击! 全息融合!")
    print("="*70)
    r=p.backtest_5sets()
    with open('/workspace/batch_v204_5sets_results.json','w',encoding='utf-8') as f: json.dump(r,f,ensure_ascii=False,indent=2)
    s=r['summary']
    print("\n"+"="*70); print("V204 关键指标"); print("="*70)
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
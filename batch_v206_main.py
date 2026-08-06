#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V206 — 位置概率驱动·多窗口融合·紫薇调制
=====================================================

【V206 核心创新 — 位置概率驱动·多窗口融合·紫薇调制】
《孙子兵法》:"激水之疾，至于漂石者，势也。"

V203: 紫薇圈定五行 → 过滤弱五行号码 → 紫薇旺五行候选池 → 组合优化
V205: 紫薇二限盘 + 流年四化 + 动态大限五行
V206: 位置概率驱动·多窗口融合·紫薇调制

V206 核心变革:
1. 位置优先: 对每个位置(第1-5位)从历史数据构建概率分布
2. 多窗口融合: 使用窗口 [20,30,40,50] 融合概率
3. 紫薇调制: 用紫薇斗数五行能量调制位置概率
4. 组合生成: 从位置候选生成组合, 而非从独立号码评分
5. 后区驱动: 用后区预测影响位置选择

策略A-E(5注): 位置概率top5, 分别搭配后区top1-5
5注/期 — 位置概率驱动! 多窗口融合! 紫薇调制! 五星冲奖!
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


class DltV206:
    """V206 — 位置概率驱动·多窗口融合·紫薇调制"""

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
        """V197 深度紫薇后区评分"""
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

    # ==================== V206 核心: 位置概率构建 ====================
    def build_position_probs(self, window, windows=[20, 30, 40, 50]):
        """
        从多窗口构建位置概率分布。
        对每个位置(0-4)，从多个窗口大小[20,30,40,50]统计号码出现概率。
        近期开奖权重更高(线性衰减)。
        
        算法:
        1. 对每个窗口大小ws, 取最近ws期数据
        2. 对窗口内每期开奖, 按位置统计号码出现次数, 权重 = 1.0 + (i/len)*1.0
        3. 所有窗口等权重融合, 除以ws归一化
        4. 最终每个位置归一化到[0,1]概率分布
        
        返回: pos_probs — 5个dict的列表, 每个dict映射号码->概率
        """
        pos_probs = [{n: 0.0 for n in range(1, 36)} for _ in range(5)]

        for ws in windows:
            w = window[-ws:] if len(window) >= ws else window
            if len(w) < 2:
                continue
            for i, (_, _, f, _) in enumerate(w):
                # 近期权重: 从1.0线性增加到2.0
                # i=0(最旧) -> weight=1.0, i=len-1(最新) -> weight=2.0
                weight = 1.0 + (i / len(w)) * 1.0
                for pos in range(5):
                    num = f[pos]
                    pos_probs[pos][num] += weight / ws

        # 归一化每个位置
        for pos in range(5):
            total = sum(pos_probs[pos].values())
            if total > 0:
                for num in range(1, 36):
                    pos_probs[pos][num] /= total

        return pos_probs

    # ==================== V206 核心: 紫薇调制 ====================
    def apply_ziwei_modulation(self, pos_probs, ziwei, date):
        """
        用紫薇斗数五行能量调制位置概率。
        紫薇能量 = 宫位五行能量 + 四化五行能量*3 + 星曜五行能量*2
        四化加成: 禄*10, 权*3, 科*2, 忌*-1
        调制: 概率 * (1.0 + max(0, 归一化能量) * 0.5)
        """
        wx_palace = ziwei['wx_palace_energy']
        hua_wx = ziwei['hua_wx_energy']
        star_wx = ziwei['star_wx_energy']

        # 综合紫薇五行能量
        zw_energy = {}
        for wx in ['金','木','水','火','土']:
            zw_energy[wx] = wx_palace.get(wx, 0) + hua_wx.get(wx, 0) * 3.0 + star_wx.get(wx, 0) * 2.0

        # 四化加成
        sihua = ziwei.get('sihua', {})
        for hua_type, hua_star in sihua.items():
            hua_star_wx = {'紫微':'土','天机':'木','太阳':'火','武曲':'金','天同':'水','廉贞':'火','天府':'土','太阴':'水','贪狼':'木','巨门':'水','天相':'水','天梁':'土','七杀':'金','破军':'金','文昌':'金','文曲':'水','左辅':'土','右弼':'水','禄存':'土','擎羊':'金','陀罗':'金','火星':'火','铃星':'火','天马':'火'}.get(hua_star, '')
            if hua_star_wx and hua_star_wx in zw_energy:
                mult = {'禄': 5.0, '权': 3.0, '科': 2.0, '忌': -1.0}.get(hua_type, 0)
                zw_energy[hua_star_wx] += mult * 10.0

        # 归一化紫薇能量
        max_energy = max(abs(v) for v in zw_energy.values()) or 1
        zw_norm = {wx: zw_energy[wx] / max_energy for wx in zw_energy}

        # 调制每个位置
        modulated = [{n: 0.0 for n in range(1, 36)} for _ in range(5)]
        for pos in range(5):
            for num in range(1, 36):
                wx = WX_F_REV.get(num, '')
                if wx and wx in zw_norm:
                    # 提升: 1.0 + max(0, 能量) * 0.5, 最大1.5倍
                    boost = 1.0 + max(0, zw_norm[wx]) * 0.5
                    modulated[pos][num] = pos_probs[pos][num] * boost
                else:
                    modulated[pos][num] = pos_probs[pos][num]

        # 重新归一化
        for pos in range(5):
            total = sum(modulated[pos].values())
            if total > 0:
                for num in range(1, 36):
                    modulated[pos][num] /= total

        return modulated

    # ==================== V206 核心: 从位置候选生成组合 ====================
    def generate_combos_from_positions(self, modulated_probs, top_n=8):
        """
        从位置候选生成组合。
        对每个位置取top_n候选, 生成所有有效组合(严格递增, 无重复)。
        返回: 按位置置信度排序的前100组合
        """
        # 获取每个位置的top N候选
        pos_candidates = []
        for pos in range(5):
            # 按概率降序排列
            ranked = sorted(modulated_probs[pos].items(), key=lambda x: -x[1])
            candidates = [num for num, prob in ranked[:top_n]]
            pos_candidates.append(candidates)

        # 生成组合
        from itertools import product
        combos = []
        for p0, p1, p2, p3, p4 in product(
            pos_candidates[0], pos_candidates[1], pos_candidates[2],
            pos_candidates[3], pos_candidates[4]
        ):
            combo = [p0, p1, p2, p3, p4]
            # 必须严格递增且无重复
            if combo == sorted(combo) and len(set(combo)) == 5:
                # 位置置信度
                conf = 0.0
                for pos in range(5):
                    conf += modulated_probs[pos][combo[pos]]
                combos.append((conf, combo))

        # 按置信度排序
        combos.sort(key=lambda x: -x[0])
        return combos[:100]  # 保留前100做进一步评分

    # ==================== V206 辅助: 调试信息输出 ====================
    def print_position_debug(self, pos_probs, modulated, top_n=8):
        """打印位置概率调试信息"""
        print("\n  --- 位置概率调试 ---")
        for pos in range(5):
            ranked = sorted(pos_probs[pos].items(), key=lambda x: -x[1])
            top_raw = ranked[:5]
            ranked_mod = sorted(modulated[pos].items(), key=lambda x: -x[1])
            top_mod = ranked_mod[:5]
            raw_str = ", ".join(f"{n}({p*100:.1f}%)" for n, p in top_raw)
            mod_str = ", ".join(f"{n}({p*100:.1f}%)" for n, p in top_mod)
            print(f"  位置{pos+1}: 原始top5={{{raw_str}}}")
            print(f"           调制top5={{{mod_str}}}")
        # 显示调制前后的候选号码变化
        print("  --- 候选变化(top8) ---")
        for pos in range(5):
            raw_set = set(n for n, p in sorted(pos_probs[pos].items(), key=lambda x: -x[1])[:top_n])
            mod_set = set(n for n, p in sorted(modulated[pos].items(), key=lambda x: -x[1])[:top_n])
            added = mod_set - raw_set
            removed = raw_set - mod_set
            if added:
                print(f"  位置{pos+1} 新增: {sorted(added)}")
            if removed:
                print(f"  位置{pos+1} 移除: {sorted(removed)}")

    def print_zw_energy_debug(self, ziwei):
        """打印紫薇五行能量调试信息"""
        wx_palace = ziwei['wx_palace_energy']
        hua_wx = ziwei['hua_wx_energy']
        star_wx = ziwei['star_wx_energy']
        print("\n  --- 紫薇五行能量 ---")
        print(f"  {'五行':<4} {'宫位':<8} {'四化':<8} {'星曜':<8} {'综合':<8}")
        for wx in ['金','木','水','火','土']:
            combined = wx_palace.get(wx, 0) + hua_wx.get(wx, 0) * 3.0 + star_wx.get(wx, 0) * 2.0
            print(f"  {wx:<4} {wx_palace.get(wx, 0):<8.1f} {hua_wx.get(wx, 0):<8.1f} {star_wx.get(wx, 0):<8.1f} {combined:<8.1f}")
        sihua = ziwei.get('sihua', {})
        if sihua:
            print(f"  四化: {sihua}")
        print(f"  命宫: {ziwei['ming_palace']}, 身宫: {ziwei['shen_palace']}")

    # ==================== V206 核心: 深度组合评分 ====================
    def score_combos_v206(self, combos, window, ziwei, back_pairs, back_scores):
        """
        深度评分前100组合。
        评分维度:
        - 位置置信度(30%): 位置概率和
        - 紫薇五行匹配(25%): 五行分布匹配紫薇能量top3
        - 历史共现(20%): 该组合在历史上出现频率
        - 后区适配(15%): 前区与后区共现频率
        - 非连续惩罚(10%): 连续号码惩罚
        返回: top5去重组合(最多3个相同号码)
        """
        # 紫薇五行能量(用于五行匹配评分)
        wx_palace = ziwei['wx_palace_energy']
        hua_wx = ziwei['hua_wx_energy']
        star_wx = ziwei['star_wx_energy']
        combined_zw = {}
        for wx in ['金','木','水','火','土']:
            combined_zw[wx] = wx_palace.get(wx, 0) + hua_wx.get(wx, 0) * 3.0 + star_wx.get(wx, 0) * 2.0

        # 加入四化加成
        sihua = ziwei.get('sihua', {})
        for hua_type, hua_star in sihua.items():
            hua_star_wx = {'紫微':'土','天机':'木','太阳':'火','武曲':'金','天同':'水','廉贞':'火','天府':'土','太阴':'水','贪狼':'木','巨门':'水','天相':'水','天梁':'土','七杀':'金','破军':'金','文昌':'金','文曲':'水','左辅':'土','右弼':'水','禄存':'土','擎羊':'金','陀罗':'金','火星':'火','铃星':'火','天马':'火'}.get(hua_star, '')
            if hua_star_wx and hua_star_wx in combined_zw:
                mult = {'禄': 5.0, '权': 3.0, '科': 2.0, '忌': -1.0}.get(hua_type, 0)
                combined_zw[hua_star_wx] += mult * 10.0

        # 五行能量排名top3
        ranked_wx = sorted(combined_zw.items(), key=lambda x: -x[1])
        top_wx = ranked_wx[:3]  # Top 3 elements

        # 构建历史组合频率
        historical_combos = {}
        for _, _, f, _ in window:
            ft = tuple(sorted(f))
            historical_combos[ft] = historical_combos.get(ft, 0) + 1

        # 构建后区共现矩阵
        cooc = self.build_cooc_matrix(window)

        scored = []
        for conf, combo in combos:
            combo = sorted(combo)
            score = conf * 10.0  # 基础置信度 (30%权重)

            # ---- 紫薇五行匹配 (25%) ----
            wx_match = 0
            combo_wx = {}
            for n in combo:
                wx = WX_F_REV.get(n, '')
                if wx:
                    combo_wx[wx] = combo_wx.get(wx, 0) + 1
            strongest_wx = top_wx[0][0] if top_wx else ''
            if strongest_wx and combo_wx.get(strongest_wx, 0) >= 1:
                wx_match += 15.0
            if len(top_wx) >= 2 and combo_wx.get(top_wx[1][0], 0) >= 1:
                wx_match += 10.0
            if len(top_wx) >= 3 and combo_wx.get(top_wx[2][0], 0) >= 1:
                wx_match += 5.0
            # 五行多样性加分
            wx_count = len(combo_wx)
            if wx_count >= 4:
                wx_match += 10.0
            elif wx_count == 3:
                wx_match += 5.0
            score += wx_match

            # ---- 历史共现 (20%) ----
            hist_score = 0
            ct = tuple(combo)
            for hc, freq in historical_combos.items():
                overlap = len(set(ct) & set(hc))
                if overlap >= 4:
                    hist_score += freq * 20.0
                elif overlap == 3:
                    hist_score += freq * 5.0
            # 近期窗口匹配
            for _, _, f, _ in window[-10:]:
                overlap = len(set(ct) & set(f))
                if overlap >= 3:
                    hist_score += 5.0
            score += hist_score

            # ---- 后区适配 (15%) ----
            back_fit = 0
            for bp_score, bp in back_scores[:5]:
                b1, b2 = bp
                for n in combo:
                    # 前区号码与后区号码的共现频率
                    cooc_val = cooc[b1-1][n-1] + cooc[b2-1][n-1]
                    if cooc_val > 0:
                        back_fit += cooc_val * 0.5
            # 后区分数加权
            back_fit = min(back_fit, 50.0)
            score += back_fit

            # ---- 非连续惩罚 (10%) ----
            penalty = 0
            for i in range(4):
                if combo[i+1] - combo[i] == 1:
                    penalty -= 15.0
                elif combo[i+1] - combo[i] == 2:
                    penalty -= 5.0
            intervals = [combo[i+1] - combo[i] for i in range(4)]
            avg_interval = sum(intervals) / 4
            if avg_interval < 3:
                penalty -= 20.0
            elif avg_interval > 15:
                penalty -= 10.0
            score += penalty

            scored.append((score, combo))

        scored.sort(key=lambda x: -x[0])

        # 去重: 最多3个相同号码
        top = []
        seen = []
        for score, combo in scored:
            cs = set(combo)
            if any(len(cs & s) >= 4 for s in seen):
                continue
            top.append(combo)
            seen.append(cs)
            if len(top) >= 5:
                break

        return top

    # ==================== V206 单期预测 ====================
    def predict_single(self, date, period, debug=False):
        """
        单期预测(非回测模式), 直接基于全量历史数据生成预测。
        
        参数:
            date: (year, month, day) 开奖日期
            period: 期号字符串
            debug: 是否打印调试信息
        
        返回: 预测结果dict
        """
        window = self.draws
        hi = self.analyze_hexagram(date)
        ziwei = compute_ziwei(date)
        cooc = self.build_cooc_matrix(window)
        pair_cooc = self.build_back_pair_cooc(window)

        back_scores = self.score_back_ziwei(window, date, hi, ziwei)
        back_pairs = [bp for _, bp in back_scores]
        sn, pos_ranges = self.score_front_data(window, date, hi, cooc, back_pairs, pair_cooc)

        pos_probs = self.build_position_probs(window)
        modulated = self.apply_ziwei_modulation(pos_probs, ziwei, date)
        top_combos = self.generate_combos_from_positions(modulated, top_n=8)
        final_combos = self.score_combos_v206(top_combos, window, ziwei, back_pairs, back_scores)

        if debug:
            self.print_position_debug(pos_probs, modulated)
            self.print_zw_energy_debug(ziwei)

        tickets = []
        for i, combo in enumerate(final_combos[:5]):
            bp = back_pairs[i] if i < len(back_pairs) else back_pairs[-1]
            tickets.append({'front': sorted(combo), 'back': bp, 'strategy': f'V206-位置概率#{i+1}'})

        # 前区重复检查
        seen_fronts = set()
        for i, t in enumerate(tickets):
            ft = tuple(t['front'])
            if ft in seen_fronts:
                alt_idx = (i + 5) % len(back_pairs)
                tickets[i]['back'] = back_pairs[alt_idx]
                tickets[i]['strategy'] = f'V206-备选#{alt_idx}'
            seen_fronts.add(tuple(t['front']))

        return {
            'period': period, 'date': list(date), 'model': 'V206',
            'hexagram': hi['hexagram'],
            'changing_hexagram': hi['changing_gua']['hexagram'],
            'ti_yong_rel': hi['ti_yong_rel'],
            'yong_shen': hi['yong_shen'],
            'ziwei_ming_palace': ziwei['ming_palace'],
            'ziwei_sihua': ziwei['sihua'],
            'tickets': tickets[:5]
        }

    # ==================== V206 预测 ====================
    def predict_5sets(self, window, date, period, **kw):
        """
        V206 5注预测 — 位置概率驱动·多窗口融合·紫薇调制
        ======================================================
        《孙子兵法》:"激水之疾，至于漂石者，势也。"

        核心:
        1. 位置概率: 对每个位置从多窗口构建概率分布
        2. 紫薇调制: 用紫薇五行能量调制位置概率, 强化旺五行号码
        3. 组合生成: 从位置候选(每个位置top8)生成组合, 8^5=32768种
        4. 深度评分: 多维度评分选择top5, 去重(最多3个相同号码)
        
        5维评分权重:
        - 位置置信度(30%): 各位置概率和 x10
        - 紫薇五行匹配(25%): top3五行匹配 + 五行多样性
        - 历史共现(20%): 全历史+近期部分匹配
        - 后区适配(15%): 前区与后区top5的共现频率
        - 非连续惩罚(10%): 连续/密集间隔惩罚
        """
        hi = self.analyze_hexagram(date)
        ziwei = compute_ziwei(date)
        cooc = self.build_cooc_matrix(window)
        pair_cooc = self.build_back_pair_cooc(window)

        # 后区评分
        back_scores = self.score_back_ziwei(window, date, hi, ziwei)
        back_pairs = [bp for _, bp in back_scores]

        # 前区纯数据评分(辅助, 仅用于附加信息)
        sn, pos_ranges = self.score_front_data(window, date, hi, cooc, back_pairs, pair_cooc)

        # Step 1: 构建位置概率(多窗口融合)
        pos_probs = self.build_position_probs(window)

        # Step 2: 紫薇调制(五行能量增强)
        modulated = self.apply_ziwei_modulation(pos_probs, ziwei, date)

        # Step 3: 从位置候选生成组合
        top_combos = self.generate_combos_from_positions(modulated, top_n=8)

        # Step 4: 深度评分选择top5
        final_combos = self.score_combos_v206(top_combos, window, ziwei, back_pairs, back_scores)

        # 构建票证
        tickets = []
        for i, combo in enumerate(final_combos[:5]):
            bp = back_pairs[i] if i < len(back_pairs) else back_pairs[-1]
            tickets.append({'front': sorted(combo), 'back': bp, 'strategy': f'V206-位置概率#{i+1}'})

        # 检查前区重复
        seen_fronts = set()
        for i, t in enumerate(tickets):
            ft = tuple(t['front'])
            if ft in seen_fronts:
                alt_idx = (i + 5) % len(back_pairs)
                tickets[i]['back'] = back_pairs[alt_idx]
                tickets[i]['strategy'] = f'V206-备选#{alt_idx}'
            seen_fronts.add(tuple(t['front']))

        return {
            'period': period, 'date': list(date), 'model': 'V206',
            'hexagram': hi['hexagram'],
            'changing_hexagram': hi['changing_gua']['hexagram'],
            'ti_yong_rel': hi['ti_yong_rel'],
            'yong_shen': hi['yong_shen'],
            'ziwei_ming_palace': ziwei['ming_palace'],
            'ziwei_sihua': ziwei['sihua'],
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
    p=DltV206(); p.load(draws)
    print("\n"+"="*70)
    print("V206 = 位置概率驱动·多窗口融合·紫薇调制")
    print("="*70)
    print("核心创新: 位置概率驱动, 多窗口[20,30,40,50]融合, 紫薇五行调制")
    print("位置优先: 对每个位置构建概率分布, 从位置候选生成组合")
    print("紫薇调制: 用紫薇斗数五行能量调制位置概率(最大1.5x提升)")
    print("组合评分: 位置置信度(30%) + 紫薇五行匹配(25%)")
    print("          + 历史共现(20%) + 后区适配(15%) + 非连续惩罚(10%)")
    print("="*70)
    print("策略A(1注): 位置概率#1 + 后区top1")
    print("策略B(1注): 位置概率#2 + 后区top2")
    print("策略C(1注): 位置概率#3 + 后区top3")
    print("策略D(1注): 位置概率#4 + 后区top4")
    print("策略E(1注): 位置概率#5 + 后区top5")
    print("5注/期 — 位置概率驱动! 多窗口融合! 紫薇调制! 五星冲奖!")
    print("="*70)
    r=p.backtest_5sets()
    with open('/workspace/batch_v206_5sets_results.json','w',encoding='utf-8') as f: json.dump(r,f,ensure_ascii=False,indent=2)
    s=r['summary']
    print("\n"+"="*70); print("V206 关键指标"); print("="*70)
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
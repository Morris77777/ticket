#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V195 — 紫薇全息覆盖
====================================

《紫薇斗数》:"观天之道，执天之行，尽矣。"
《易经》:"穷则变，变则通，通则久。"

【V195 - 紫薇全息覆盖】
核心思想: 独立优化前区(V190最佳方案)和后区(V193最佳方案),
然后用5注覆盖多种前-后组合。

【V194失败诊断 — 前区命中分散】
V194(紫薇四化+后区共现): 前区3+ 21期但周期表现不稳定
根本原因:
1. 5注前区号码趋同, 缺乏多样性
2. 后区评分与V190的构建方式不匹配
3. 紫薇斗数仅作为辅助, 未深度融入评分体系

【V195 紫薇全息覆盖】
核心变革:
1. 前区评分: V190多维度评分 + 紫薇斗数(20%权重)
2. 后区评分: V193 score_back_advanced (完整保留)
3. 5注覆盖策略: 每种注使用不同的增强维度
4. 紫薇斗数/六爻/共现各维度独立增强

策略(5注):
A: 评分top5 + 后区top1 — 纯评分驱动
B: 评分top5 + 后区top2 — 评分+后区变化
C: 紫薇增强top5 + 后区top3 — 紫薇斗数调节
D: 六爻增强top5 + 后区top4 — 六爻卦象调节
E: 共现增强top5 + 后区top5 — 深度共现

5注/期 — 紫薇全息! 多维覆盖! 精准命中!
================================================================================
"""
import json,math,sys,random
from collections import Counter

# ==================== 基础五行系统 ====================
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

# ==================== 基础辅助函数 ====================
def get_hour_zhi(hour):
    return {23:1,0:1,1:2,2:2,3:3,4:3,5:4,6:4,7:5,8:5,9:6,10:6,11:7,12:7,13:8,14:8,15:9,16:9,17:10,18:10,19:11,20:11,21:12,22:12}.get(hour,12)

def qigua_spacetime(y,m,d,hour=21):
    hz=get_hour_zhi(hour); up=(y+m+d)%8 or 8; lo=(y+m+d+hz)%8 or 8; dong=(y+m+d+hz)%6 or 6
    ub,lb=BAGUA[up],BAGUA[lo]
    return {'upper':ub,'lower':lb,'hexagram':HEX_NAMES.get((ub,lb),f'{ub}{lb}'),'dong_yao':dong}

def get_changing_hexagram(gua):
    bb={'乾':7,'兑':6,'离':5,'震':4,'巽':3,'坎':2,'艮':1,'坤':0}; br={7:'乾',6:'兑',5:'离',4:'震',3:'巽',2:'坎',1:'艮',0:'坤'}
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

# ==================== 紫薇斗数引擎 (完整版, from V191 固定版) ====================
"""
紫薇斗数排盘引擎 (简化版)
==========================
《紫薇斗数》:"星斗之数，经纬天地。"

核心功能:
1. 根据日期计算天干地支
2. 安命宫、身宫
3. 定十二宫
4. 定五行局
5. 安紫微星
6. 安十四主星
7. 安四化星
8. 计算紫薇能量评分
"""

TIAN_GAN = ['甲','乙','丙','丁','戊','己','庚','辛','壬','癸']
DI_ZHI = ['子','丑','寅','卯','辰','巳','午','未','申','酉','戌','亥']
DIZHI_NUM = {z:i+1 for i,z in enumerate(DI_ZHI)}  # 1-12

# 年干→四化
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

# 五虎遁年干 → 寅首天干
YIN_SHOU = {'甲':'丙','乙':'戊','丙':'庚','丁':'壬','戊':'甲','己':'丙','庚':'戊','辛':'庚','壬':'壬','癸':'甲'}

# 十四主星五行
STAR_WX = {
    '紫微':'土','天机':'木','太阳':'火','武曲':'金','天同':'水',
    '廉贞':'火','天府':'土','太阴':'水','贪狼':'木','巨门':'水',
    '天相':'水','天梁':'土','七杀':'金','破军':'金',
    '文昌':'金','文曲':'水','左辅':'土','右弼':'水',
    '禄存':'土','擎羊':'金','陀罗':'金','火星':'火','铃星':'火','天马':'火',
}

# 十四主星排布顺序 (紫微星系)
ZIWEI_SERIES = ['紫微','','','','廉贞','','','天同','武曲','太阳','','天机']
# 天府星系
TIANFU_SERIES = ['天府','太阴','贪狼','巨门','天相','天梁','七杀','','','','破军','']

# 紫微星→天府星对应
ZIWEI_TO_TIANFU = {'子':'辰','丑':'卯','寅':'寅','卯':'丑','辰':'子','巳':'亥','午':'戌','未':'酉','申':'申','酉':'未','戌':'午','亥':'巳'}

# 五行局
WXJU_NUM = {1:'水二局',2:'木三局',3:'金四局',4:'土五局',5:'火六局'}
JU_NUM_TO_ACTUAL = {1:2, 2:3, 3:4, 4:5, 5:6}  # s值 → 实际局数
TG_GROUP = {'甲':1,'乙':1,'丙':2,'丁':2,'戊':3,'己':3,'庚':4,'辛':4,'壬':5,'癸':5}
DZ_GROUP = {'子':1,'丑':1,'午':1,'未':1,'寅':2,'卯':2,'申':2,'酉':2,'辰':3,'巳':3,'戌':3,'亥':3}

# 紫微星位置表 [day-1][wuxing_ju_idx]
# 五行局索引: 水二局=0, 木三局=1, 金四局=2, 土五局=3, 火六局=4
# 值: 地支索引(0=子,...11=亥)
ZIWEI_TABLE = [
    [1,4,11,4,7],  # 1
    [2,1,4,11,4],  # 2
    [2,5,1,4,11],  # 3
    [3,3,2,1,4],    # 4
    [3,2,0,2,1],    # 5
    [4,3,3,5,2],    # 6
    [4,4,2,0,10],   # 7
    [5,3,3,3,5],    # 8
    [5,3,1,2,0],    # 9
    [6,5,4,5,3],    # 10
    [6,4,3,6,2],    # 11
    [7,3,11,1,3],   # 12
    [7,6,2,4,11],   # 13
    [8,3,5,3,6],    # 14
    [8,4,4,4,1],    # 15
    [9,7,0,7,4],    # 16
    [9,4,3,2,3],    # 17
    [10,5,6,5,4],   # 18
    [10,10,3,4,0],  # 19
    [11,5,4,3,7],   # 20
    [11,6,1,10,2],  # 21
    [0,5,7,3,5],    # 22
    [0,6,4,6,4],    # 23
    [1,7,5,3,3],    # 24
    [1,0,3,4,1],    # 25
    [2,7,10,11,10], # 26
    [2,10,5,4,3],   # 27
    [3,1,6,7,6],    # 28
    [3,10,4,4,3],   # 29
    [4,2,11,5,4],   # 30
]

# 命主星
MING_ZHU = {'子':'贪狼','丑':'巨门','寅':'禄存','卯':'文曲','辰':'廉贞','巳':'武曲','午':'破军','未':'武曲','申':'廉贞','酉':'文曲','戌':'禄存','亥':'巨门'}

# 身主星
SHEN_ZHU = {'子':'铃星','丑':'天相','寅':'天梁','卯':'天同','辰':'文昌','巳':'天机','午':'火星','未':'天相','申':'天梁','酉':'天同','戌':'文昌','亥':'天机'}

# 时支序号 (固定版)
HOUR_ZHI_MAP = {23:1,0:1,1:2,2:2,3:3,4:3,5:4,6:4,7:5,8:5,9:6,10:6,11:7,12:7,13:8,14:8,15:9,16:9,17:10,18:10,19:11,20:11,21:12,22:12}

def get_tiangan_dizhi(year, month, day):
    """计算公历日期的天干地支 (简化版)"""
    gan = (year - 4) % 10; zhi = (year - 4) % 12
    year_gan = TIAN_GAN[gan]; year_zhi = DI_ZHI[zhi]
    yin_gan = YIN_SHOU[year_gan]
    yin_idx = TIAN_GAN.index(yin_gan)
    month_gan = TIAN_GAN[(yin_idx + month - 1) % 10]
    month_zhi = DI_ZHI[(month + 1) % 12]
    offset = (year - 2000) * 365 + (year - 2000)//4 + (month*30 + day) + 10
    day_gan = TIAN_GAN[(offset) % 10]
    day_zhi = DI_ZHI[(offset + 2) % 12]
    day_gan_idx = TIAN_GAN.index(day_gan)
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
        'year_ganzhi': year_gan + year_zhi,
        'day_ganzhi': day_gan + day_zhi,
    }

def get_ming_shen(month, hour_zhi):
    """计算命宫和身宫的地支序号"""
    month_base = 3  # 寅
    month_pos = (month_base + month - 2) % 12
    ming_zhi = (month_pos - hour_zhi + 1) % 12
    shen_zhi = (month_pos + hour_zhi - 1) % 12
    return ming_zhi, shen_zhi

def get_wuxing_ju(ming_gan, ming_zhi):
    """根据命宫天干地支定五行局"""
    tg = TG_GROUP.get(ming_gan, 3)
    dz = DZ_GROUP.get(DI_ZHI[ming_zhi], 2)
    s = tg + dz
    if s > 5: s -= 5
    actual_ju = JU_NUM_TO_ACTUAL[s]
    return WXJU_NUM[s], actual_ju

def get_ziwei_position(day_num, wuxing_ju_num):
    """根据农历日和五行局数定紫微星位置"""
    ju_map = {2:0, 3:1, 4:2, 5:3, 6:4}
    if wuxing_ju_num not in ju_map:
        wuxing_ju_num = 2
    ju_idx = ju_map[wuxing_ju_num]
    day_idx = min(day_num - 1, 29)
    zhi_idx = ZIWEI_TABLE[day_idx][ju_idx]
    return DI_ZHI[zhi_idx], zhi_idx

def get_14_stars(ziwei_zhi_idx):
    """排十四主星"""
    stars = {}
    tianfu_zhi = ZIWEI_TO_TIANFU[DI_ZHI[ziwei_zhi_idx]]
    tianfu_idx = DIZHI_NUM[tianfu_zhi] - 1
    for i, star in enumerate(ZIWEI_SERIES):
        if star:
            pos = (ziwei_zhi_idx + i) % 12
            stars[star] = DI_ZHI[pos]
    for i, star in enumerate(TIANFU_SERIES):
        if star:
            pos = (tianfu_idx + i) % 12
            if star not in stars:
                stars[star] = DI_ZHI[pos]
    return stars

def get_si_hua(year_gan):
    """获取四化星"""
    return SI_HUA.get(year_gan, {})

def compute_ziwei(date, hour=21):
    """完整紫薇斗数计算"""
    y, m, d = date
    hour_zhi = HOUR_ZHI_MAP.get(hour, 1)
    ganzhi = get_tiangan_dizhi(y, m, d)
    ming_zhi, shen_zhi = get_ming_shen(m, hour_zhi)
    yin_gan = YIN_SHOU[ganzhi['year_gan']]
    yin_idx = TIAN_GAN.index(yin_gan)
    palace_gans = []
    for i in range(12):
        palace_gans.append(TIAN_GAN[(yin_idx + i) % 10])
    ming_gan = palace_gans[ming_zhi]
    wxju_name, wxju_num = get_wuxing_ju(ming_gan, ming_zhi)
    try:
        import sxtwl
        lunar = sxtwl.fromSolar(y, m, d)
        lunar_day = lunar.getLunarDay()
    except:
        lunar_day = d
    if lunar_day > 30: lunar_day = 30
    if lunar_day < 1: lunar_day = 1
    ziwei_zhi_str, ziwei_zhi_idx = get_ziwei_position(lunar_day, wxju_num)
    stars_14 = get_14_stars(ziwei_zhi_idx)
    sihua = get_si_hua(ganzhi['year_gan'])
    ming_zhu = MING_ZHU.get(DI_ZHI[ming_zhi], '')
    shen_zhu = SHEN_ZHU.get(ganzhi['year_zhi'], '')
    sihua_wx = {}
    for hua_type, star in sihua.items():
        sihua_wx[hua_type] = STAR_WX.get(star, '')
    palace_energy = {}
    for i in range(12):
        dz = DI_ZHI[i]; energy = 0.0
        for star, pos in stars_14.items():
            if pos == dz:
                sw = STAR_WX.get(star, ''); star_energy = 1.0
                for hua_type, hua_star in sihua.items():
                    if hua_star == star:
                        mult = {'禄':3.0, '权':2.5, '科':2.0, '忌':-1.0}.get(hua_type, 0)
                        star_energy *= (1.0 + mult)
                energy += star_energy
        palace_energy[dz] = energy
    hua_wx_energy = {w:0.0 for w in ALL_WX}
    for hua_type, star in sihua.items():
        sw = STAR_WX.get(star, '')
        if sw in hua_wx_energy:
            mult = {'禄':3.0, '权':2.0, '科':1.5, '忌':-1.5}.get(hua_type, 0)
            hua_wx_energy[sw] += mult * 2.0
    star_wx_energy = {w:0.0 for w in ALL_WX}
    for star, pos in stars_14.items():
        sw = STAR_WX.get(star, '')
        if sw in star_wx_energy:
            star_wx_energy[sw] += 1.0
            for hua_type, hua_star in sihua.items():
                if hua_star == star:
                    mult = {'禄':3.0, '权':2.0, '科':1.5, '忌':-1.0}.get(hua_type, 0)
                    star_wx_energy[sw] += mult
    ming_palace_wx = ''
    if ming_zhi < len(palace_gans):
        mg = palace_gans[ming_zhi]
        TG_WX = {'甲':'木','乙':'木','丙':'火','丁':'火','戊':'土','己':'土','庚':'金','辛':'金','壬':'水','癸':'水'}
        ming_palace_wx = TG_WX.get(mg, '')
    return {
        'ganzhi': ganzhi, 'ming_palace': DI_ZHI[ming_zhi], 'shen_palace': DI_ZHI[shen_zhi],
        'ming_zhi_idx': ming_zhi, 'shen_zhi_idx': shen_zhi,
        'palace_gans': palace_gans, 'wuxing_ju': wxju_name, 'wuxing_ju_num': wxju_num,
        'ziwei_star': ziwei_zhi_str, 'ziwei_zhi_idx': ziwei_zhi_idx,
        'stars_14': stars_14, 'sihua': sihua, 'sihua_wx': sihua_wx,
        'ming_zhu': ming_zhu, 'shen_zhu': shen_zhu,
        'palace_energy': palace_energy, 'hua_wx_energy': hua_wx_energy,
        'star_wx_energy': star_wx_energy, 'ming_palace_wx': ming_palace_wx,
        'lunar_day': lunar_day,
    }

# ==================== 六爻系统 (from V193) ====================
def analyze_hexagram(date):
    gua=qigua_spacetime(*date); uw=BAGUA_WX[gua['upper']]; lw=BAGUA_WX[gua['lower']]; gw=BAGUA_WX[gua['upper']]
    yw={1:lw,2:lw,3:uw,4:uw,5:uw,6:uw}; lq={}
    for i in range(1,7): lq[i]=get_liuqin(gw,yw[i])
    shi,ying=get_shi_ying(gua['upper'],gua['lower'],gua['dong_yao'])
    cai=[i for i,q in lq.items() if q=='妻财']
    guan=[i for i,q in lq.items() if q=='官鬼']
    fu=[i for i,q in lq.items() if q=='父母']
    zi=[i for i,q in lq.items() if q=='子孙']
    cg=get_changing_hexagram(gua)
    ti_wx = BAGUA_WX[gua['upper']]; yong_wx = BAGUA_WX[gua['lower']]
    ti_yong_rel = get_wuxing_relation(ti_wx, yong_wx)
    if ti_yong_rel == '克': yong_shen = yong_wx
    elif ti_yong_rel == '被克': yong_shen = ti_wx
    elif ti_yong_rel == '生': yong_shen = yong_wx
    elif ti_yong_rel == '被生': yong_shen = ti_wx
    else: yong_shen = ti_wx
    yuan_shen = None; ji_shen = None
    for w in ALL_WX:
        if WX_SHENG.get(w) == yong_shen: yuan_shen = w; break
    for w in ALL_WX:
        if WX_KE.get(w) == yong_shen: ji_shen = w; break
    return {
        'gua': gua, 'yao_wxs': yw, 'liuqin_yao': lq,
        'shi': shi, 'ying': ying, 'cai_yaos': cai, 'guan_yaos': guan,
        'fu_yaos': fu, 'zi_yaos': zi,
        'hexagram': gua['hexagram'], 'gong_wx': gw,
        'changing_gua': cg, 'changing_wx': BAGUA_WX[cg['upper']],
        'ti_wx': ti_wx, 'yong_wx': yong_wx,
        'ti_yong_rel': ti_yong_rel,
        'yong_shen': yong_shen, 'yuan_shen': yuan_shen, 'ji_shen': ji_shen
    }

# ==================== V195 主模型 ====================
class DltV195:
    """V195 — 紫薇全息覆盖·前区后区独立优化·5注多维覆盖"""

    def __init__(self): self.draws=[]
    def load(self,d): self.draws=list(d)

    def analyze_hexagram(self,date):
        """分析六爻卦象 (类方法, 转发到全局函数)"""
        return analyze_hexagram(date)

    def score_back_independent(self, window, date, hex_info):
        """后区独立评分(与V190相同)"""
        month=date[1]; mw=MONTH_WX_STATE.get(month,{})
        ying=hex_info['ying']; changing_wx=hex_info['changing_wx']
        ying_wx=hex_info['yao_wxs'][ying]
        scored=[]
        for bp in ALL_BACK_PAIRS:
            b1,b2=bp; w1,w2=WX_B_REV.get(b1,''),WX_B_REV.get(b2,'')
            s=0.0
            bc1=get_wuxing_relation(ying_wx,w1) if w1 and ying_wx else '无关'
            bc2=get_wuxing_relation(ying_wx,w2) if w2 and ying_wx else '无关'
            bc_scores={'比和':8,'生':6,'被生':5,'克':4,'被克':3,'无关':0}
            s+=bc_scores.get(bc1,0); s+=bc_scores.get(bc2,0)
            cc1=get_wuxing_relation(changing_wx,w1) if w1 and changing_wx else '无关'
            cc2=get_wuxing_relation(changing_wx,w2) if w2 and changing_wx else '无关'
            s+=bc_scores.get(cc1,0)*0.8; s+=bc_scores.get(cc2,0)*0.8
            s+=WX_STATE_VAL.get(mw.get(w1,'休'),0)*15
            s+=WX_STATE_VAL.get(mw.get(w2,'休'),0)*15
            if w1 and w2:
                rel=get_wuxing_relation(w1,w2)
                if rel=='比和': s+=5
                elif rel in ('生','被生'): s+=3
            freq=sum(1 for _,_,_,bk in window[-30:] if b1 in bk or b2 in bk)
            s+=freq*0.3
            if len(window)>0 and window[-1][3]:
                if b1 in window[-1][3]: s+=2
                if b2 in window[-1][3]: s+=2
            scored.append((s,list(bp)))
        scored.sort(key=lambda x:-x[0])
        return [bp for _,bp in scored[:30]]

    def build_cooc_matrix(self, window):
        """构建后区→前区共现矩阵"""
        cooc = [[0]*35 for _ in range(12)]
        for _, _, f, b in window:
            for bn in b:
                for fn in f:
                    cooc[bn-1][fn-1] += 1
        return cooc

    def build_back_pair_cooc(self, window):
        """构建后区组合→前区号码共现"""
        pair_cooc = {}
        for bp in ALL_BACK_PAIRS:
            pair_cooc[bp] = [0]*35
        for _, _, f, b in window:
            bp = tuple(sorted(b))
            for fn in f:
                pair_cooc[bp][fn-1] += 1
        return pair_cooc

    def build_window_cooc(self, window, win_size=30):
        """构建指定窗口共现矩阵 (from V193)"""
        w = window[-win_size:] if len(window) > win_size else window
        cooc = [[0]*35 for _ in range(12)]
        for _, _, f, b in w:
            for bn in b:
                for fn in f:
                    cooc[bn-1][fn-1] += 1
        return cooc

    def score_back_advanced(self, window, date, hex_info, ziwei_info):
        """
        V193 后区深度评分 — 紫薇流年聚焦 (完整保留)
        ==============================================
        
        维度:
        1. 紫薇流年四化(25%): 流年四化五行能量
        2. 六爻卦象(20%): 应爻+用神+变卦
        3. 历史频率(20%): 多窗口频率
        4. 共现强度(20%): 多窗口共现
        5. 遗漏回补(15%): 冷号+旺衰
        """
        month=date[1]; mw=MONTH_WX_STATE.get(month,{})
        ying=hex_info['ying']; ying_wx=hex_info['yao_wxs'][ying]
        hua_energy = ziwei_info['hua_wx_energy']
        star_energy = ziwei_info['star_wx_energy']
        ming_zhi = ziwei_info['ming_zhi_idx']
        shen_zhi = ziwei_info['shen_zhi_idx']

        # 多窗口共现
        cooc_10 = self.build_window_cooc(window, 10)
        cooc_20 = self.build_window_cooc(window, 20)
        cooc_30 = self.build_window_cooc(window, 30)
        cooc_50 = self.build_window_cooc(window, 50)

        # 后区频率
        back_freq_30 = [0]*12
        for _,_,_,bk in window[-30:]:
            for bn in bk: back_freq_30[bn-1] += 1
        back_freq_10 = [0]*12
        for _,_,_,bk in window[-10:]:
            for bn in bk: back_freq_10[bn-1] += 1

        # 遗漏
        n = len(window)
        back_miss = [n]*12
        for i,(_,_,_,bk) in enumerate(reversed(window)):
            for bn in bk: back_miss[bn-1] = min(back_miss[bn-1], i)

        # 十二宫地支对应后区号码: 子=1,丑=2,...亥=12
        scored = []
        for bp in ALL_BACK_PAIRS:
            b1,b2=bp; w1,w2=WX_B_REV.get(b1,''),WX_B_REV.get(b2,'')
            s = 0.0

            # 1. 紫薇流年四化(25%)
            if w1: s += hua_energy.get(w1, 0) * 5.0 + star_energy.get(w1, 0) * 2.0
            if w2: s += hua_energy.get(w2, 0) * 5.0 + star_energy.get(w2, 0) * 2.0
            # 命宫/身宫/迁移宫
            for bn in [b1, b2]:
                bz = bn - 1
                if bz == ming_zhi: s += 8.0
                elif bz == shen_zhi: s += 5.0
                elif bz == (ming_zhi+6)%12: s += 4.0
                elif abs(bz - ming_zhi) <= 2 or abs(bz - ming_zhi) >= 10: s += 2.0
                # 四化星所在宫位特别加成
                for hua_type, hua_star in ziwei_info['sihua'].items():
                    for star, pos in ziwei_info['stars_14'].items():
                        if star == hua_star:
                            hua_zhi = DIZHI_NUM[pos] - 1
                            if bz == hua_zhi:
                                mult = {'禄':10.0, '权':6.0, '科':4.0, '忌':-2.0}.get(hua_type, 0)
                                s += mult
                            break

            # 2. 六爻卦象(20%)
            bc1=get_wuxing_relation(ying_wx,w1) if w1 and ying_wx else '无关'
            bc2=get_wuxing_relation(ying_wx,w2) if w2 and ying_wx else '无关'
            bc_scores={'比和':8,'生':6,'被生':5,'克':4,'被克':3,'无关':0}
            s += bc_scores.get(bc1,0) + bc_scores.get(bc2,0)
            cw = hex_info['changing_wx']
            cc1=get_wuxing_relation(cw,w1) if w1 and cw else '无关'
            cc2=get_wuxing_relation(cw,w2) if w2 and cw else '无关'
            s += bc_scores.get(cc1,0)*0.6 + bc_scores.get(cc2,0)*0.6

            # 3. 历史频率(20%)
            s += (back_freq_30[b1-1] + back_freq_30[b2-1]) * 1.5
            s += (back_freq_10[b1-1] + back_freq_10[b2-1]) * 2.0

            # 4. 共现强度(20%)
            cooc_val = 0.0
            for bn in [b1, b2]:
                cooc_val += sum(cooc_30[bn-1]) * 0.5
                cooc_val += sum(cooc_10[bn-1]) * 1.0
                cooc_val += sum(cooc_20[bn-1]) * 0.7
                cooc_val += sum(cooc_50[bn-1]) * 0.3
            s += cooc_val * 0.3

            # 5. 遗漏回补(15%)
            miss1 = back_miss[b1-1]; miss2 = back_miss[b2-1]
            miss_val = min(miss1, miss2)
            if miss_val >= 5: s += 12.0
            elif miss_val >= 3: s += 6.0
            elif miss_val >= 2: s += 3.0

            st1 = mw.get(w1, '休'); st2 = mw.get(w2, '休')
            s += WX_STATE_VAL.get(st1, 0) * 15 + WX_STATE_VAL.get(st2, 0) * 15

            if len(window)>0 and window[-1][3]:
                if b1 in window[-1][3]: s += 3
                if b2 in window[-1][3]: s += 3

            if w1 and w2:
                rel = get_wuxing_relation(w1, w2)
                if rel == '比和': s += 8
                elif rel in ('生','被生'): s += 5

            scored.append((s, list(bp)))

        scored.sort(key=lambda x: -x[0])
        return scored

    def build_ziwei_front_score(self, window, date, ziwei_info):
        """
        紫薇斗数前区评分 (用于V195的20%维度)
        =======================================
        《紫薇斗数》:"星斗之数，经纬天地。"
        
        计算每个号码的紫薇斗数能量评分
        """
        hua_energy = ziwei_info['hua_wx_energy']
        star_energy = ziwei_info['star_wx_energy']
        ming_palace_wx = ziwei_info['ming_palace_wx']
        palace_energy = ziwei_info['palace_energy']
        sihua = ziwei_info['sihua']

        # 十二宫地支对应前区号码范围
        zhi_num_ranges = {
            0: list(range(1,4)), 1: list(range(4,7)), 2: list(range(7,10)),
            3: list(range(10,13)), 4: list(range(13,16)), 5: list(range(16,19)),
            6: list(range(19,22)), 7: list(range(22,25)), 8: list(range(25,28)),
            9: list(range(28,31)), 10: list(range(31,34)), 11: list(range(34,36)),
        }

        zw_scores = {}
        for num in range(1, 36):
            wx = WX_F_REV.get(num, '')
            if not wx: continue

            num_zhi = -1
            for zhi, nums_range in zhi_num_ranges.items():
                if num in nums_range: num_zhi = zhi; break

            score = 0.0

            # 1. 四化五行能量(40%)
            hua_val = hua_energy.get(wx, 0)
            score += hua_val * 5.0

            # 2. 主星五行能量(25%)
            star_val = star_energy.get(wx, 0)
            score += star_val * 2.0

            # 3. 命宫方位能量(15%)
            ming_zhi = ziwei_info['ming_zhi_idx']
            if num_zhi >= 0:
                dist = min(abs(num_zhi - ming_zhi), 12 - abs(num_zhi - ming_zhi))
                palace_score = (12 - dist) / 12.0 * 10.0
                score += palace_score

            # 4. 身宫方位能量(10%)
            shen_zhi = ziwei_info['shen_zhi_idx']
            if num_zhi >= 0:
                dist = min(abs(num_zhi - shen_zhi), 12 - abs(num_zhi - shen_zhi))
                shen_score = (12 - dist) / 12.0 * 6.0
                score += shen_score

            # 5. 命宫五行加成(5%)
            if ming_palace_wx and wx == ming_palace_wx:
                score += 5.0
            elif ming_palace_wx and WX_SHENG.get(ming_palace_wx) == wx:
                score += 3.0

            # 6. 四化星具体加成(5%)
            for hua_type, hua_star in sihua.items():
                star_wx = STAR_WX.get(hua_star, '')
                if star_wx == wx:
                    hua_add = {'禄':5.0, '权':3.0, '科':2.0, '忌':-3.0}.get(hua_type, 0)
                    score += hua_add

            zw_scores[num] = round(score, 2)

        return zw_scores

    def build_multi_dimension_scores_v195(self, window, date, hex_info, ziwei_info, cooc_matrix, back_pairs, pair_cooc, weights_override=None):
        """
        V195 多维度评分 (V190基础 + 紫薇斗数20%)
        ==========================================
        《紫薇斗数》:"观天之道，执天之行，尽矣。"
        《滴天髓》:"一阴一阳之谓道，阴阳相推而生变化。"
        
        【V195变革】V190评分系统 + 紫薇斗数(20%)
        
        维度权重(总分约100):
        1. 后区共现(35%): co-occurrence matrix (V190)
        2. 历史频率+趋势(20%): weighted frequency + trend (V190)
        3. 紫薇斗数(20%): 四化能量 + 命宫方位 + 主星能量 (新增)
        4. 位置概率(15%): position probability model (V190)
        5. 六爻卦象(10%): hexagram + yong shen (V190)
        """
        # 默认权重
        w = {'cooc': 0.35, 'hist': 0.20, 'zw': 0.20, 'pos': 0.15, 'hex': 0.10}
        if weights_override:
            w.update(weights_override)

        month=date[1]; mw=MONTH_WX_STATE.get(month,{})
        yr={1:range(1,7),2:range(7,13),3:range(13,19),4:range(19,25),5:range(25,30),6:range(30,36)}
        lq_w={'妻财':1.0,'官鬼':0.8,'父母':0.6,'子孙':0.5,'兄弟':0.3,'无关':0.0}
        n=len(window)

        # ===== 遗漏值 =====
        miss=[n]*35
        for i,(_,_,f,_) in enumerate(reversed(window)):
            for x in f: miss[x-1]=min(miss[x-1],i)

        # ===== 历史频率(加权, 30期, 指数衰减) =====
        freq_hist=[0.0]*35
        for i,(_,_,f,_) in enumerate(reversed(window[-30:])):
            wt = 1.0 - (i / 30.0) * 0.7
            for x in f: freq_hist[x-1] += wt

        # ===== 最近10期后区频率 =====
        recent_back_freq = [0]*12
        for _,_,_,bk in window[-10:]:
            for bn in bk: recent_back_freq[bn-1] += 1

        # ===== 后区共现深度分析 =====
        back_freq = [0]*12
        for _,_,_,bk in window[-30:]:
            for bn in bk: back_freq[bn-1] += 1

        back_cooc_energy = [[0]*35 for _ in range(12)]
        for _,_,f,b in window[-50:]:
            for bn in b:
                for fn in f:
                    back_cooc_energy[bn-1][fn-1] += 1

        top_back_pairs = [tuple(bp) if isinstance(bp, list) else bp for bp in back_pairs[:10]]

        # ===== 位置概率分布 =====
        pos_probs = [[0]*35 for _ in range(5)]
        for _,_,f,_ in window[-30:]:
            for pos in range(5):
                pos_probs[pos][f[pos]-1] += 1

        pos_ranges = []
        for pos in range(5):
            probs = [(pos_probs[pos][i], i+1) for i in range(35)]
            probs.sort(key=lambda x: -x[0])
            pos_ranges.append([n for _, n in probs[:12]])

        # ===== 紫薇斗数评分 =====
        zw_scores = self.build_ziwei_front_score(window, date, ziwei_info)

        scored_nums = []
        for num in range(1, 36):
            nw=WX_F_REV.get(num,''); yp=None
            for yi, rr in yr.items():
                if num in rr: yp=yi; break
            if yp is None or not nw: continue

            # ===== 维度1: 后区共现(35%) =====
            cooc_score = 0.0
            for bp in top_back_pairs:
                pair_weight = 1.0
                b1, b2 = bp
                if recent_back_freq[b1-1] > 0: pair_weight *= 1.3
                if recent_back_freq[b2-1] > 0: pair_weight *= 1.3
                cooc_score += pair_cooc.get(bp, [0]*35)[num-1] * pair_weight * 2.0

            for bn in range(1, 13):
                back_weight = 1.0 + back_freq[bn-1] * 0.1
                cooc_score += back_cooc_energy[bn-1][num-1] * back_weight * 0.5

            total_cooc = sum(cooc_matrix[bn-1][num-1] for bn in range(1, 13))
            cooc_score += total_cooc * 0.5

            # ===== 维度2: 历史频率+趋势(20%) =====
            hist_score = freq_hist[num-1] * 2.5
            recent_trend = 0.0
            for i,(_,_,f,_) in enumerate(reversed(window[-5:])):
                if num in f:
                    wt = 1.0 - i * 0.15
                    recent_trend += wt * 3.0

            # ===== 维度3: 紫薇斗数(20%) =====
            zw_score = zw_scores.get(num, 0)

            # ===== 维度4: 位置概率(15%) =====
            pos_score = 0.0
            for pos in range(5):
                if num in pos_ranges[pos]:
                    pos_score += 2.0

            # ===== 维度5: 六爻卦象(10%) =====
            yps = 0
            if yp == hex_info['shi']: yps = 2.0
            elif yp == hex_info['ying']: yps = 1.5
            elif yp == hex_info['gua']['dong_yao']: yps = 1.0
            elif yp in hex_info['cai_yaos']: yps = 0.8
            elif yp in hex_info['guan_yaos']: yps = 0.5
            elif yp in hex_info['fu_yaos']: yps = 0.3
            elif yp in hex_info['zi_yaos']: yps = 0.2

            wxs = 0
            if nw == hex_info['yong_shen']: wxs = 2.0
            elif hex_info['yuan_shen'] and nw == hex_info['yuan_shen']: wxs = 1.5
            elif hex_info['ji_shen'] and nw == hex_info['ji_shen']: wxs = -1.0

            lqs = lq_w.get(hex_info['liuqin_yao'][yp], 0) * 1.0
            hex_score = yps + wxs + lqs

            # ===== 总分(加权) =====
            # 所有维度归一化后加权
            total = (cooc_score * w['cooc'] * 2.0 +
                     (hist_score + recent_trend) * w['hist'] * 5.0 +
                     zw_score * w['zw'] * 5.0 +
                     pos_score * w['pos'] * 3.0 +
                     hex_score * w['hex'] * 3.0)

            scoring_detail = {
                'cooc': round(cooc_score, 2), 'hist': round(hist_score + recent_trend, 2),
                'zw': round(zw_score, 2), 'pos': round(pos_score, 1),
                'hex': round(hex_score, 1)
            }
            scored_nums.append((total, num, yp, nw, st := mw.get(nw, '休'), scoring_detail))

        scored_nums.sort(key=lambda x: -x[0])
        return scored_nums, pos_ranges

    def pick_deep_cooc(self, scored_nums, back_pairs, pair_cooc, ticket_idx, cooc_matrix, back_freq, n_pick=5):
        """V190 后区深度共现选号 (完整保留)"""
        random.seed(42 + ticket_idx * 23 + 1000)
        scored_nums_only = [(s, n, yp, w, st, det) for s, n, yp, w, st, det in scored_nums]
        bp_idx = ticket_idx % 10
        bp = back_pairs[bp_idx]
        bp_key = tuple(bp) if isinstance(bp, list) else bp
        bp_cooc = pair_cooc.get(bp_key, [0]*35)
        score_dict = {n: s for s, n, _, _, _, _ in scored_nums_only}
        merged = []
        for n in range(1, 36):
            cooc_val = bp_cooc[n-1]
            total_score = score_dict.get(n, 0)
            if cooc_val == 0:
                merged_score = total_score
            else:
                merged_score = cooc_val * 6.0 + total_score * 0.4
            merged.append((merged_score, n))
        merged.sort(key=lambda x: -x[0])
        selected = []; used = set()
        for _, n in merged:
            if n not in used and len(selected) < n_pick:
                selected.append(n); used.add(n)
        if len(selected) < n_pick:
            for _, n, _, _, _, _ in scored_nums_only:
                if n not in used and len(selected) < n_pick:
                    selected.append(n); used.add(n)
        if len(selected) == 5:
            wxs_in_sel = [WX_F_REV.get(n, '') for n in selected]
            if len(set(wxs_in_sel)) <= 2:
                wx_counts = Counter(wxs_in_sel)
                most_common_wx = wx_counts.most_common(1)[0][0]
                worst_in_wx = min([(s, n) for s, n in merged if n in selected and WX_F_REV.get(n) == most_common_wx], key=lambda x: x[0])
                if worst_in_wx[1] in selected:
                    selected.remove(worst_in_wx[1])
                    for _, n in merged:
                        if n not in selected and n not in used:
                            selected.append(n); break
        return sorted(selected[:5])

    def pick_position_model(self, scored_nums, pos_ranges, ticket_idx, n_pick=5):
        """V190 位置概率模型选号 (完整保留)"""
        random.seed(42 + ticket_idx * 17 + 2000)
        scored_dict = {n: s for s, n, _, _, _, _ in scored_nums}
        pos_range_map = {
            0: list(range(1, 15)), 1: list(range(3, 20)),
            2: list(range(10, 28)), 3: list(range(18, 33)), 4: list(range(24, 36))
        }
        selected = []; used = set()
        for pos in range(5):
            candidates = []
            for n in pos_range_map[pos]:
                if n in used: continue
                s = scored_dict.get(n, 0)
                pos_fit = 2.0 if n in pos_ranges[pos] else 1.0
                candidates.append((s * pos_fit, n))
            candidates.sort(key=lambda x: -x[0])
            if candidates:
                top_n = candidates[:min(5, len(candidates))]
                pick = random.choice(top_n)
                selected.append(pick[1]); used.add(pick[1])
        if len(selected) < 5:
            for _, n, _, _, _, _ in scored_nums:
                if n not in used and len(selected) < 5:
                    selected.append(n); used.add(n)
        return sorted(selected[:5])

    def pick_precision_balance(self, scored_nums, miss, ticket_idx, n_pick=5):
        """V190 精准热冷均衡选号 (完整保留)"""
        random.seed(42 + ticket_idx * 19 + 3000)
        scored_dict = {n: s for s, n, _, _, _, _ in scored_nums}
        hot_pool = [n for _, n, _, _, _, _ in scored_nums[:10]]
        cold_pool = [n for n in range(1, 36) if miss[n-1] >= 8 and n in scored_dict]
        warm_pool = [n for n in range(1, 36) if n in scored_dict and n not in hot_pool and n not in cold_pool]
        selected = []; used = set()
        random.shuffle(hot_pool)
        for n in hot_pool:
            if n not in used and len(selected) < 3:
                selected.append(n); used.add(n)
        random.shuffle(cold_pool)
        for n in cold_pool:
            if n not in used and len(selected) < 5:
                selected.append(n); used.add(n)
        if len(selected) < 5:
            random.shuffle(warm_pool)
            for n in warm_pool:
                if n not in used and len(selected) < 5:
                    selected.append(n); used.add(n)
        if len(selected) < 5:
            for _, n, _, _, _, _ in scored_nums:
                if n not in used and len(selected) < 5:
                    selected.append(n); used.add(n)
        return sorted(selected[:5])

    def pick_back_pool(self, back_pool, ticket_idx, strategy_type, n_pick=2):
        random.seed(42 + ticket_idx * 31 + hash(strategy_type) % 10000)
        pick = back_pool[(ticket_idx + len(back_pool) // 3) % len(back_pool)]
        return pick

    def strategy_a(self, window, date, hex_info, scored_nums, back_pool, pair_cooc, cooc_matrix):
        """策略A(30注): 后区深度共现驱动 (完整保留)"""
        back_freq = [0]*12
        for _,_,_,bk in window[-30:]:
            for bn in bk: back_freq[bn-1] += 1
        tickets = []
        for idx in range(30):
            front = self.pick_deep_cooc(scored_nums, back_pool, pair_cooc, idx, cooc_matrix, back_freq, 5)
            back = self.pick_back_pool(back_pool, idx, 'A', 2)
            tickets.append({'front': front, 'back': back, 'strategy': f'V195-A{idx+1}'})
        return tickets

    def strategy_b(self, window, date, hex_info, scored_nums, pos_ranges, back_pool):
        """策略B(12注): 位置概率模型 (完整保留)"""
        tickets = []
        for idx in range(12):
            front = self.pick_position_model(scored_nums, pos_ranges, 30 + idx, 5)
            back = self.pick_back_pool(back_pool, 30 + idx, 'B', 2)
            tickets.append({'front': front, 'back': back, 'strategy': f'V195-B{idx+1}'})
        return tickets

    def strategy_c(self, window, date, hex_info, scored_nums, back_pool):
        """策略C(10注): 精准热冷均衡 (完整保留)"""
        n = len(window)
        miss = [n]*35
        for i,(_,_,f,_) in enumerate(reversed(window)):
            for x in f: miss[x-1]=min(miss[x-1],i)
        tickets = []
        for idx in range(10):
            front = self.pick_precision_balance(scored_nums, miss, 42 + idx, 5)
            back = self.pick_back_pool(back_pool, 42 + idx, 'C', 2)
            tickets.append({'front': front, 'back': back, 'strategy': f'V195-C{idx+1}'})
        return tickets

    def predict(self, window, date, period, **kw):
        """预测52注 (标准V190兼容接口)"""
        hi = self.analyze_hexagram(date)
        ziwei_info = compute_ziwei(date)
        cooc = self.build_cooc_matrix(window)
        pair_cooc = self.build_back_pair_cooc(window)
        bp = self.score_back_independent(window, date, hi)
        sn, pos_ranges = self.build_multi_dimension_scores_v195(window, date, hi, ziwei_info, cooc, bp, pair_cooc)
        ta = self.strategy_a(window, date, hi, sn, bp, pair_cooc, cooc)
        tb = self.strategy_b(window, date, hi, sn, pos_ranges, bp)
        tc = self.strategy_c(window, date, hi, sn, bp)
        return {
            'period': period, 'date': list(date), 'model': 'V195',
            'hexagram': hi['hexagram'], 'changing_hexagram': hi['changing_gua']['hexagram'],
            'ti_yong_rel': hi['ti_yong_rel'], 'yong_shen': hi['yong_shen'],
            'yuan_shen': hi['yuan_shen'], 'ji_shen': hi['ji_shen'],
            'tickets': (ta + tb + tc)[:52]
        }

    def predict_5sets(self, window, date, period, **kw):
        """
        V195 5注覆盖策略 — 紫薇全息覆盖!
        ======================================
        《紫薇斗数》:"观天之道，执天之行，尽矣。"
        
        核心: 每种注使用不同的增强维度, 5注覆盖多种前-后组合
        
        策略:
        A: 评分top5 + 后区top1 — 纯评分驱动
        B: 评分top5 + 后区top2 — 评分+后区变化
        C: 紫薇增强top5 + 后区top3 — 紫薇斗数调节
        D: 六爻增强top5 + 后区top4 — 六爻卦象调节
        E: 共现增强top5 + 后区top5 — 深度共现
        """
        hi = self.analyze_hexagram(date)
        ziwei_info = compute_ziwei(date)
        cooc = self.build_cooc_matrix(window)
        pair_cooc = self.build_back_pair_cooc(window)

        # 后区深度评分 (V193 score_back_advanced)
        back_scores = self.score_back_advanced(window, date, hi, ziwei_info)
        back_pairs = [bp for _, bp in back_scores]

        # 前区评分 - 标准版 (V195 多维度)
        sn_standard, pos_ranges = self.build_multi_dimension_scores_v195(
            window, date, hi, ziwei_info, cooc, back_pairs, pair_cooc)

        # 前区评分 - 紫薇增强版 (zw: 40%)
        sn_zw, _ = self.build_multi_dimension_scores_v195(
            window, date, hi, ziwei_info, cooc, back_pairs, pair_cooc,
            {'zw': 0.40, 'cooc': 0.20, 'hist': 0.15, 'pos': 0.10, 'hex': 0.05})

        # 前区评分 - 六爻增强版 (hex: 30%)
        sn_hex, _ = self.build_multi_dimension_scores_v195(
            window, date, hi, ziwei_info, cooc, back_pairs, pair_cooc,
            {'hex': 0.30, 'cooc': 0.30, 'hist': 0.15, 'zw': 0.10, 'pos': 0.10})

        # 前区评分 - 共现增强版 (cooc: 50%)
        sn_cooc, _ = self.build_multi_dimension_scores_v195(
            window, date, hi, ziwei_info, cooc, back_pairs, pair_cooc,
            {'cooc': 0.50, 'hist': 0.15, 'zw': 0.10, 'pos': 0.10, 'hex': 0.05})

        tickets = []

        # 获取top 5前区号码 (从各评分池)
        top5_standard = [n for _, n, _, _, _, _ in sn_standard[:5]]
        top5_zw = [n for _, n, _, _, _, _ in sn_zw[:5]]
        top5_hex = [n for _, n, _, _, _, _ in sn_hex[:5]]
        top5_cooc = [n for _, n, _, _, _, _ in sn_cooc[:5]]

        # 策略A: 评分top5 + 后区top1
        tickets.append({
            'front': sorted(top5_standard),
            'back': back_pairs[0] if len(back_pairs) > 0 else [1, 2],
            'strategy': 'V195-A 评分top5+后区top1'
        })

        # 策略B: 评分top5 + 后区top2
        tickets.append({
            'front': sorted(top5_standard),
            'back': back_pairs[1] if len(back_pairs) > 1 else [1, 2],
            'strategy': 'V195-B 评分top5+后区top2'
        })

        # 策略C: 紫薇增强top5 + 后区top3
        tickets.append({
            'front': sorted(top5_zw),
            'back': back_pairs[2] if len(back_pairs) > 2 else [1, 2],
            'strategy': 'V195-C 紫薇增强+后区top3'
        })

        # 策略D: 六爻增强top5 + 后区top4
        tickets.append({
            'front': sorted(top5_hex),
            'back': back_pairs[3] if len(back_pairs) > 3 else [1, 2],
            'strategy': 'V195-D 六爻增强+后区top4'
        })

        # 策略E: 共现增强top5 + 后区top5
        tickets.append({
            'front': sorted(top5_cooc),
            'back': back_pairs[4] if len(back_pairs) > 4 else [1, 2],
            'strategy': 'V195-E 共现增强+后区top5'
        })

        # 检查重复前区, 如果有则替换
        seen_fronts = set()
        for i, t in enumerate(tickets):
            ft = tuple(t['front'])
            if ft in seen_fronts:
                # 用不同的策略池替换
                alt_pools = [top5_zw, top5_hex, top5_cooc, top5_standard]
                for pool in alt_pools:
                    candidate = tuple(sorted(pool))
                    if candidate not in seen_fronts:
                        tickets[i]['front'] = sorted(pool)
                        tickets[i]['strategy'] += '_替换'
                        break
            seen_fronts.add(tuple(t['front']))

        return {
            'period': period, 'date': list(date), 'model': 'V195',
            'hexagram': hi['hexagram'],
            'changing_hexagram': hi['changing_gua']['hexagram'],
            'ti_yong_rel': hi['ti_yong_rel'],
            'yong_shen': hi['yong_shen'],
            'yuan_shen': hi['yuan_shen'],
            'ji_shen': hi['ji_shen'],
            'ziwei_ming_palace': ziwei_info['ming_palace'],
            'ziwei_sihua': ziwei_info['sihua'],
            'tickets': tickets[:5]
        }

    def backtest(self):
        """52注/期回测 (V190兼容)"""
        ws = 25; n = len(self.draws); tfh=tbh=tt=0; pc=Counter(); all_r=[]; f3t=0; f4t=0; b2t=0; f3b2=0
        for i in range(ws, n):
            w = self.draws[:i]; t = self.draws[i]; per, date, af, ab = t
            sys.stdout.write(f"  {per}..."); sys.stdout.flush()
            try: pred = self.predict(w, date, per)
            except Exception as e: print(f"  {per} 错误: {e}"); import traceback; traceback.print_exc(); continue
            bf=bb=bpl=0; bpr='无奖'; h3=False; hb2=False; tr=[]
            for ticket in pred['tickets']:
                pf=ticket['front']; pb=ticket['back']
                fm=sorted(set(pf)&set(af)); bm=sorted(set(pb)&set(ab))
                nf=len(fm); nb=len(bm); tt+=1; tfh+=nf; tbh+=nb
                if nf>bf: bf=nf
                if nb>bb: bb=nb
                if nf>=3: h3=True; f3t+=1
                if nb==2: hb2=True; b2t+=1
                if nf>=4: f4t+=1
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
            if bf>=3 and bb==2: f3b2+=1
            all_r.append({'period':per,'date':list(date),'actual_front':af,'actual_back':ab,'best_hits':(bf,bb),'best_prize':bpl,'best_prize_name':bpr,'has_prize':bpl>0,'has_3plus':h3,'has_back2':hb2,'front_hits':sum(t['front_hit_n'] for t in tr),'back_hits':sum(t['back_hit_n'] for t in tr),'tickets':tr,'hexagram':pred.get('hexagram',''),'yong_shen':pred.get('yong_shen',''),'ti_yong_rel':pred.get('ti_yong_rel','')})
        np_=len(all_r); af_=tfh/max(tt,1); ab_=tbh/max(tt,1)
        pc_={}
        for lv in range(1,10): pc_[str(lv)]=pc.get(lv,0)
        pc_['无奖']=np_-sum(pc.values())
        fh={str(k):sum(1 for r in all_r if r['best_hits'][0]==k) for k in range(6)}
        bh={str(k):sum(1 for r in all_r if r['best_hits'][1]==k) for k in range(3)}
        summary={'total_periods':np_,'total_tickets':tt,'avg_front_hits_per_ticket':round(af_,4),'avg_back_hits_per_ticket':round(ab_,4),'front_hit_period_distribution':fh,'back_hit_period_distribution':bh,'front3plus_tickets':f3t,'front4plus_tickets':f4t,'back2_tickets':b2t,'front3plus_back2_periods':f3b2,'prize_counts':pc_}
        return {'summary':summary,'results':all_r,'prize_counts':pc,'period_prizes':{}}

    def backtest_5sets(self):
        """5注/期回测 — V195 紫薇全息覆盖"""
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
    p=DltV195(); p.load(draws)
    print("\n"+"="*70)
    print("V195 = 紫薇全息覆盖·前区后区独立优化·5注多维覆盖")
    print("="*70)
    print("策略A(1注): 评分top5+后区top1——纯评分驱动")
    print("策略B(1注): 评分top5+后区top2——评分+后区变化")
    print("策略C(1注): 紫薇增强top5+后区top3——紫薇斗数调节")
    print("策略D(1注): 六爻增强top5+后区top4——六爻卦象调节")
    print("策略E(1注): 共现增强top5+后区top5——深度共现")
    print("5注/期 — 紫薇全息! 多维覆盖! 精准命中!")
    print("="*70)
    r=p.backtest_5sets()
    with open('/workspace/batch_v195_5sets_results.json','w',encoding='utf-8') as f: json.dump(r,f,ensure_ascii=False,indent=2)
    s=r['summary']
    print("\n"+"="*70); print("V195 关键指标"); print("="*70)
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
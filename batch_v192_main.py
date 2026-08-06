#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V192 — 后区先行·紫薇深度调节·共现驱动·六星冲奖
=========================================================

【V191失败诊断 — 紫薇斗数权重过高稀释历史数据】
《紫薇斗数》:"观天之道，执天之行，尽矣。"
《易经》:"穷则变，变则通，通则久。"

V191(紫薇四化驱动): 前区3+仅13期(3.9%)，前区4+仅1期
根本原因:
1. 紫薇斗数权重过高(35-40%)，稀释了有效历史共现数据
2. 5注策略过于相似，全部基于紫薇同一维度
3. 后区选号与V190相同，无实质提升
4. 前区选号缺乏历史共现支撑

【V192 后区先行·紫薇深度调节·共现驱动】
《滴天髓》:"道法自然，阴阳相推。"
《紫薇斗数》:"斗数之数，日月星辰之数也。"

核心变革:
1. 后区先行! 先确定2个后区号码，再驱动前区5个号码
2. 紫薇深度调节! 紫薇斗数作为调节层(15-20%)调节历史数据权重
3. 共现矩阵强化! 后区→前区深度共现(50%)
4. 六星策略! 6种完全不同的选号策略，每期5注轮换
5. 多窗口集成! 10/20/30/50期多窗口投票

策略(5注):
A: 后区共现驱动 — 后区2个→前区5个共现最强
B: 紫薇命宫共现 — 命宫方向+共现矩阵
C: 紫薇四化共现 — 四化能量+共现矩阵
D: 紫薇主星方位 — 十四主星宫位+历史频率
E: 紫薇六爻融合 — 双重验证+深度共现
F: 热冷轮转 — 历史热号+冷号回补(备选)

5注/期 — 后区先行! 紫薇深度调节! 共现驱动!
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


# ==================== 紫薇斗数引擎 (from V191, 已修复) ====================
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

# 小行星(吉星/煞星)
AUSPICIOUS_STARS = ['文昌','文曲','左辅','右弼','禄存','天马']
MALEVOLENT_STARS = ['擎羊','陀罗','火星','铃星']

def get_tiangan_dizhi(year, month, day):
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
    month_base = 3
    month_pos = (month_base + month - 2) % 12
    ming_zhi = (month_pos - hour_zhi + 1) % 12
    shen_zhi = (month_pos + hour_zhi - 1) % 12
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
    ju_idx = ju_map[wuxing_ju_num]
    day_idx = min(day_num - 1, 29)
    zhi_idx = ZIWEI_TABLE[day_idx][ju_idx]
    return DI_ZHI[zhi_idx], zhi_idx

def get_14_stars(ziwei_zhi_idx):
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
    return SI_HUA.get(year_gan, {})

def get_liunian_sihua(year_gan):
    """流年四化 — 用于年度能量调整"""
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


# ==================== 六爻系统 ====================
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


# ==================== V192 主模型 ====================
class DltV192:
    """V192 — 后区先行·紫薇深度调节·共现驱动·六星冲奖模型"""
    
    def __init__(self): self.draws=[]
    def load(self,d): self.draws=list(d)
    
    def build_cooc_matrix(self, window):
        """后区→前区共现矩阵"""
        cooc = [[0]*35 for _ in range(12)]
        for _, _, f, b in window:
            for bn in b:
                for fn in f:
                    cooc[bn-1][fn-1] += 1
        return cooc
    
    def build_window_cooc(self, window, win_size=30):
        """指定窗口的共现矩阵"""
        w = window[-win_size:] if len(window) > win_size else window
        cooc = [[0]*35 for _ in range(12)]
        for _, _, f, b in w:
            for bn in b:
                for fn in f:
                    cooc[bn-1][fn-1] += 1
        return cooc
    
    def build_back_pair_cooc(self, window):
        """后区组合→前区共现"""
        pair_cooc = {}
        for bp in ALL_BACK_PAIRS:
            pair_cooc[bp] = [0]*35
        for _, _, f, b in window:
            bp = tuple(sorted(b))
            for fn in f:
                pair_cooc[bp][fn-1] += 1
        return pair_cooc
    
    def score_back_deep(self, window, date, hex_info, ziwei_info):
        """
        V192 后区深度评分
        =================
        后区先行! 先确定2个后区号码!
        
        维度:
        1. 六爻卦象(25%): 应爻五行+用神+变卦
        2. 紫薇斗数(20%): 四化能量+命宫方位+主星能量
        3. 历史频率(25%): 30期加权频率+最近趋势
        4. 共现强度(20%): 后区组合的共现能量
        5. 遗漏回补(10%): 冷号回补+旺衰平衡
        """
        month=date[1]; mw=MONTH_WX_STATE.get(month,{})
        ying=hex_info['ying']; ying_wx=hex_info['yao_wxs'][ying]
        hua_energy = ziwei_info['hua_wx_energy']
        star_energy = ziwei_info['star_wx_energy']
        ming_zhi = ziwei_info['ming_zhi_idx']
        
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
        
        # 最近遗漏
        n = len(window)
        back_miss = [n]*12
        for i,(_,_,_,bk) in enumerate(reversed(window)):
            for bn in bk: back_miss[bn-1] = min(back_miss[bn-1], i)
        
        scored = []
        for bp in ALL_BACK_PAIRS:
            b1,b2=bp; w1,w2=WX_B_REV.get(b1,''),WX_B_REV.get(b2,'')
            s = 0.0
            
            # 1. 六爻卦象(25%)
            bc1=get_wuxing_relation(ying_wx,w1) if w1 and ying_wx else '无关'
            bc2=get_wuxing_relation(ying_wx,w2) if w2 and ying_wx else '无关'
            bc_scores={'比和':8,'生':6,'被生':5,'克':4,'被克':3,'无关':0}
            s += bc_scores.get(bc1,0) + bc_scores.get(bc2,0)
            # 变卦五行
            cw = hex_info['changing_wx']
            cc1=get_wuxing_relation(cw,w1) if w1 and cw else '无关'
            cc2=get_wuxing_relation(cw,w2) if w2 and cw else '无关'
            s += bc_scores.get(cc1,0)*0.6 + bc_scores.get(cc2,0)*0.6
            
            # 2. 紫薇斗数(20%)
            if w1: s += hua_energy.get(w1, 0) * 3.0 + star_energy.get(w1, 0) * 1.0
            if w2: s += hua_energy.get(w2, 0) * 3.0 + star_energy.get(w2, 0) * 1.0
            # 命宫方位
            for bn in [b1, b2]:
                if (bn-1) == ming_zhi or (bn-1) == (ming_zhi+6)%12:
                    s += 5.0
                elif (bn-1) == ziwei_info['shen_zhi_idx']:
                    s += 3.0
            
            # 3. 历史频率(25%)
            freq30 = back_freq_30[b1-1] + back_freq_30[b2-1]
            s += freq30 * 1.5
            freq10 = back_freq_10[b1-1] + back_freq_10[b2-1]
            s += freq10 * 2.0  # 近期高频加成
            
            # 4. 共现强度(20%) - 多窗口共现
            cooc_val = 0.0
            for bn in [b1, b2]:
                cooc_val += sum(cooc_30[bn-1]) * 0.5
                cooc_val += sum(cooc_10[bn-1]) * 1.0  # 近期更高权重
                cooc_val += sum(cooc_20[bn-1]) * 0.7
                cooc_val += sum(cooc_50[bn-1]) * 0.3
            s += cooc_val * 0.3
            
            # 5. 遗漏回补(10%)
            miss1 = back_miss[b1-1]; miss2 = back_miss[b2-1]
            miss_val = min(miss1, miss2)
            if miss_val >= 5: s += 10.0  # 冷号回补
            elif miss_val >= 3: s += 5.0
            
            # 旺相休囚死
            st1 = mw.get(w1, '休'); st2 = mw.get(w2, '休')
            s += WX_STATE_VAL.get(st1, 0) * 15 + WX_STATE_VAL.get(st2, 0) * 15
            
            # 上一期后区出现
            if len(window)>0 and window[-1][3]:
                if b1 in window[-1][3]: s += 3
                if b2 in window[-1][3]: s += 3
            
            # 后区五行关系
            if w1 and w2:
                rel = get_wuxing_relation(w1, w2)
                if rel == '比和': s += 8
                elif rel in ('生','被生'): s += 5
            
            scored.append((s, list(bp)))
        
        scored.sort(key=lambda x: -x[0])
        return scored
    
    def build_front_scores_deep(self, window, date, hex_info, ziwei_info, back_pairs, pair_cooc):
        """
        V192 前区深度评分
        =================
        后区先行! 用后区组合驱动前区!
        
        维度(总分100):
        1. 后区共现驱动(40%): 多窗口后区→前区共现
        2. 历史频率+趋势(25%): 加权频率+近期趋势+位置概率
        3. 紫薇斗数调节(15%): 四化能量+命宫方位+主星能量
        4. 六爻卦象(10%): 用神+爻位+六亲
        5. 遗漏回补(10%): 冷号回补+旺衰平衡
        """
        month=date[1]; mw=MONTH_WX_STATE.get(month,{})
        yr={1:range(1,7),2:range(7,13),3:range(13,19),4:range(19,25),5:range(25,30),6:range(30,36)}
        n=len(window)
        
        # 多窗口共现
        cooc_10 = self.build_window_cooc(window, 10)
        cooc_20 = self.build_window_cooc(window, 20)
        cooc_30 = self.build_window_cooc(window, 30)
        cooc_50 = self.build_window_cooc(window, 50)
        
        # 遗漏值
        miss=[n]*35
        for i,(_,_,f,_) in enumerate(reversed(window)):
            for x in f: miss[x-1]=min(miss[x-1],i)
        
        # 历史频率(多窗口)
        freq_hist_30=[0.0]*35
        for i,(_,_,f,_) in enumerate(reversed(window[-30:])):
            wt = 1.0 - (i / 30.0) * 0.7
            for x in f: freq_hist_30[x-1] += wt
        
        freq_hist_50=[0.0]*35
        for i,(_,_,f,_) in enumerate(reversed(window[-50:])):
            wt = 1.0 - (i / 50.0) * 0.5
            for x in f: freq_hist_50[x-1] += wt
        
        # 位置概率
        pos_probs = [[0]*35 for _ in range(5)]
        for _,_,f,_ in window[-30:]:
            for pos in range(5):
                pos_probs[pos][f[pos]-1] += 1
        
        # 后区频率
        back_freq_30 = [0]*12
        for _,_,_,bk in window[-30:]:
            for bn in bk: back_freq_30[bn-1] += 1
        
        # 紫薇能量
        hua_energy = ziwei_info['hua_wx_energy']
        star_energy = ziwei_info['star_wx_energy']
        ming_zhi = ziwei_info['ming_zhi_idx']
        shen_zhi = ziwei_info['shen_zhi_idx']
        
        # 后区top组合(共现驱动)
        top_pairs = [tuple(bp) if isinstance(bp, list) else bp for bp in back_pairs[:15]]
        
        # 号码范围映射到地支
        zhi_num_ranges = {
            0: list(range(1,4)), 1: list(range(4,7)), 2: list(range(7,10)),
            3: list(range(10,13)), 4: list(range(13,16)), 5: list(range(16,19)),
            6: list(range(19,22)), 7: list(range(22,25)), 8: list(range(25,28)),
            9: list(range(28,31)), 10: list(range(31,34)), 11: list(range(34,36)),
        }
        
        scored_nums = []
        for num in range(1, 36):
            nw=WX_F_REV.get(num,''); yp=None
            for yi, rr in yr.items():
                if num in rr: yp=yi; break
            if yp is None or not nw: continue
            
            # ===== 1. 后区共现驱动(40%) =====
            cooc_score = 0.0
            
            # 1a. top后区组合共现
            for bp in top_pairs:
                b1, b2 = bp
                weight = 1.0 + back_freq_30[b1-1] * 0.1 + back_freq_30[b2-1] * 0.1
                cooc_val = pair_cooc.get(bp, [0]*35)[num-1]
                cooc_score += cooc_val * weight * 3.0
            
            # 1b. 多窗口独立共现
            for bn in range(1, 13):
                bw = 1.0 + back_freq_30[bn-1] * 0.1
                cooc_score += cooc_30[bn-1][num-1] * bw * 0.8
                cooc_score += cooc_10[bn-1][num-1] * bw * 1.2
                cooc_score += cooc_20[bn-1][num-1] * bw * 1.0
                cooc_score += cooc_50[bn-1][num-1] * bw * 0.4
            
            # 1c. 综合共现
            total_cooc = sum(cooc_30[bn-1][num-1] for bn in range(1, 13))
            cooc_score += total_cooc * 0.5
            
            # ===== 2. 历史频率+趋势(25%) =====
            hist_score = freq_hist_30[num-1] * 3.0 + freq_hist_50[num-1] * 1.0
            
            # 最近5期趋势
            recent_trend = 0.0
            for i,(_,_,f,_) in enumerate(reversed(window[-5:])):
                if num in f:
                    wt = 1.0 - i * 0.15
                    recent_trend += wt * 4.0
            
            # 位置概率
            pos_score = 0.0
            for pos in range(5):
                if pos_probs[pos][num-1] > 0:
                    pos_score += min(3.0, pos_probs[pos][num-1] * 1.5)
            
            # ===== 3. 紫薇斗数调节(15%) =====
            zw_score = 0.0
            
            # 3a. 四化能量
            zw_score += hua_energy.get(nw, 0) * 4.0
            
            # 3b. 主星能量
            zw_score += star_energy.get(nw, 0) * 2.0
            
            # 3c. 命宫/身宫方位
            num_zhi = -1
            for zhi, nums_range in zhi_num_ranges.items():
                if num in nums_range: num_zhi = zhi; break
            if num_zhi >= 0:
                ming_dist = min(abs(num_zhi - ming_zhi), 12 - abs(num_zhi - ming_zhi))
                zw_score += (12 - ming_dist) / 12.0 * 8.0
                shen_dist = min(abs(num_zhi - shen_zhi), 12 - abs(num_zhi - shen_zhi))
                zw_score += (12 - shen_dist) / 12.0 * 4.0
            
            # 3d. 命宫五行
            if ziwei_info['ming_palace_wx'] and nw == ziwei_info['ming_palace_wx']:
                zw_score += 5.0
            elif ziwei_info['ming_palace_wx'] and WX_SHENG.get(ziwei_info['ming_palace_wx']) == nw:
                zw_score += 3.0
            
            # ===== 4. 六爻卦象(10%) =====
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
            
            lq_w={'妻财':1.0,'官鬼':0.8,'父母':0.6,'子孙':0.5,'兄弟':0.3,'无关':0.0}
            lqs = lq_w.get(hex_info['liuqin_yao'][yp], 0) * 0.8
            hex_score = yps + wxs + lqs
            
            # ===== 5. 遗漏回补(10%) =====
            miss_val = miss[num-1]
            miss_score = min(5.0, miss_val / 3.0)  # 更积极的回补
            
            # 旺相休囚死
            st = mw.get(nw, '休')
            sw = WX_STATE_VAL.get(st, 0) * 5.0
            
            # ===== 总分 =====
            total = cooc_score * 0.40 + (hist_score + recent_trend + pos_score) * 0.25 + zw_score * 0.15 + hex_score * 0.10 + (miss_score + sw) * 0.10
            
            scored_nums.append((total, num, yp, nw, st))
        
        scored_nums.sort(key=lambda x: -x[0])
        return scored_nums
    
    # ===== 策略A: 后区共现驱动 =====
    def pick_A_cooc_driven(self, scored_nums, back_pairs, ticket_idx):
        """策略A: 后区共现驱动 — 用后区top组合的共现矩阵选前区"""
        random.seed(42 + ticket_idx * 13 + 1000)
        bp_idx = ticket_idx % len(back_pairs)
        bp = back_pairs[bp_idx]
        bp_key = tuple(bp) if isinstance(bp, list) else bp
        
        # 用后区组合的共现数据选前区
        selected = [n for _, n, _, _, _ in scored_nums[:5]]
        
        # 多样化
        wx_set = set(WX_F_REV.get(n, '') for n in selected)
        if len(wx_set) <= 2:
            for _, n, _, w, _ in scored_nums:
                if w not in wx_set and n not in selected:
                    selected[-1] = n
                    break
        
        return sorted(selected[:5])
    
    # ===== 策略B: 紫薇命宫共现 =====
    def pick_B_ming_palace(self, scored_nums, ziwei_info, back_pairs, ticket_idx):
        """策略B: 紫薇命宫共现 — 命宫方向+共现矩阵"""
        random.seed(42 + ticket_idx * 17 + 2000)
        
        ming_zhi = ziwei_info['ming_zhi_idx']
        shen_zhi = ziwei_info['shen_zhi_idx']
        hua_energy = ziwei_info['hua_wx_energy']
        
        zhi_num_ranges = {
            0: list(range(1,4)), 1: list(range(4,7)), 2: list(range(7,10)),
            3: list(range(10,13)), 4: list(range(13,16)), 5: list(range(16,19)),
            6: list(range(19,22)), 7: list(range(22,25)), 8: list(range(25,28)),
            9: list(range(28,31)), 10: list(range(31,34)), 11: list(range(34,36)),
        }
        
        # 命宫/身宫/迁移宫优先
        priority_zhi = [ming_zhi, shen_zhi, (ming_zhi+6)%12, (ming_zhi+1)%12, (ming_zhi-1)%12]
        priority_nums = set()
        for z in priority_zhi:
            priority_nums.update(zhi_num_ranges[z])
        
        # 从全局评分中优先选区
        candidates = []
        for s, n, yp, w, st in scored_nums:
            bonus = 0.0
            if n in priority_nums:
                bonus += 15.0
            # 紫薇能量加成
            bonus += hua_energy.get(w, 0) * 5.0
            candidates.append((s + bonus, n))
        
        candidates.sort(key=lambda x: -x[0])
        selected = [n for _, n in candidates[:5]]
        
        # 多样化
        wxs = [WX_F_REV.get(n, '') for n in selected]
        if len(set(wxs)) <= 2:
            for _, n in candidates:
                if n not in selected:
                    w = WX_F_REV.get(n, '')
                    if w and w not in set(wxs):
                        selected[-1] = n
                        break
        
        return sorted(selected[:5])
    
    # ===== 策略C: 紫薇四化共现 =====
    def pick_C_sihua_cooc(self, scored_nums, ziwei_info, back_pairs, ticket_idx):
        """策略C: 紫薇四化共现 — 四化能量+共现矩阵"""
        random.seed(42 + ticket_idx * 19 + 3000)
        
        hua_energy = ziwei_info['hua_wx_energy']
        sihua = ziwei_info['sihua']
        ming_zhi = ziwei_info['ming_zhi_idx']
        palace_energy = ziwei_info['palace_energy']
        
        zhi_num_ranges = {
            0: list(range(1,4)), 1: list(range(4,7)), 2: list(range(7,10)),
            3: list(range(10,13)), 4: list(range(13,16)), 5: list(range(16,19)),
            6: list(range(19,22)), 7: list(range(22,25)), 8: list(range(25,28)),
            9: list(range(28,31)), 10: list(range(31,34)), 11: list(range(34,36)),
        }
        
        # 四化聚焦: 化禄/化权/化科的五行
        focus_wxs = set()
        for hua_type, star in sihua.items():
            if hua_type in ('禄','权','科'):
                sw = STAR_WX.get(star, '')
                if sw: focus_wxs.add(sw)
        
        # 四化能量最强的宫位
        best_palaces = sorted(palace_energy.items(), key=lambda x: -x[1])[:3]
        best_zhi = [DIZHI_NUM[dz]-1 for dz, _ in best_palaces]
        
        candidates = []
        for s, n, yp, w, st in scored_nums:
            bonus = 0.0
            # 四化五行加成
            if w in focus_wxs:
                bonus += 20.0
            # 四化能量
            bonus += hua_energy.get(w, 0) * 8.0
            # 强能量宫位
            for z in best_zhi:
                if n in zhi_num_ranges[z]:
                    bonus += 10.0
                    break
            candidates.append((s + bonus, n))
        
        candidates.sort(key=lambda x: -x[0])
        selected = [n for _, n in candidates[:5]]
        
        # 多样化
        wxs = [WX_F_REV.get(n, '') for n in selected]
        if len(set(wxs)) <= 2:
            for _, n in candidates:
                if n not in selected:
                    w = WX_F_REV.get(n, '')
                    if w and w not in set(wxs):
                        selected[-1] = n
                        break
        
        return sorted(selected[:5])
    
    # ===== 策略D: 紫薇主星方位 =====
    def pick_D_star_palace(self, scored_nums, ziwei_info, back_pairs, ticket_idx):
        """策略D: 紫薇主星方位 — 十四主星宫位+历史频率"""
        random.seed(42 + ticket_idx * 23 + 4000)
        
        stars_14 = ziwei_info['stars_14']
        palace_energy = ziwei_info['palace_energy']
        hua_energy = ziwei_info['hua_wx_energy']
        sihua = ziwei_info['sihua']
        
        zhi_num_ranges = {
            0: list(range(1,4)), 1: list(range(4,7)), 2: list(range(7,10)),
            3: list(range(10,13)), 4: list(range(13,16)), 5: list(range(16,19)),
            6: list(range(19,22)), 7: list(range(22,25)), 8: list(range(25,28)),
            9: list(range(28,31)), 10: list(range(31,34)), 11: list(range(34,36)),
        }
        
        # 计算每个宫位的星力
        palace_power = {}
        for zhi in range(12):
            dz = DI_ZHI[zhi]; power = 0.0
            for star, pos in stars_14.items():
                if pos == dz:
                    bp = 1.0
                    for hua_type, hua_star in sihua.items():
                        if hua_star == star:
                            bp *= {'禄':3.0, '权':2.0, '科':1.5, '忌':0.5}.get(hua_type, 1.0)
                    power += bp
            palace_power[dz] = power
        
        # 最强星力宫位
        sorted_palaces = sorted(palace_power.items(), key=lambda x: -x[1])[:4]
        strong_zhi = [DIZHI_NUM[dz]-1 for dz, _ in sorted_palaces]
        
        candidates = []
        for s, n, yp, w, st in scored_nums:
            bonus = 0.0
            # 星力强宫位
            for z in strong_zhi:
                if n in zhi_num_ranges[z]:
                    bonus += palace_power[DI_ZHI[z]] * 5.0
                    break
            # 紫薇星所在宫位特别加成
            ziwei_zhi = ziwei_info['ziwei_zhi_idx']
            if n in zhi_num_ranges[ziwei_zhi]:
                bonus += 15.0
            candidates.append((s + bonus, n))
        
        candidates.sort(key=lambda x: -x[0])
        selected = [n for _, n in candidates[:5]]
        
        # 多样化
        wxs = [WX_F_REV.get(n, '') for n in selected]
        if len(set(wxs)) <= 2:
            for _, n in candidates:
                if n not in selected:
                    w = WX_F_REV.get(n, '')
                    if w and w not in set(wxs):
                        selected[-1] = n
                        break
        
        return sorted(selected[:5])
    
    # ===== 策略E: 紫薇六爻融合 =====
    def pick_E_ziwei_liuyao(self, scored_nums, ziwei_info, hex_info, back_pairs, ticket_idx):
        """策略E: 紫薇六爻融合 — 双重验证+深度共现"""
        random.seed(42 + ticket_idx * 29 + 5000)
        
        hua_energy = ziwei_info['hua_wx_energy']
        yong_shen = hex_info['yong_shen']
        ti_yong_rel = hex_info['ti_yong_rel']
        
        candidates = []
        for s, n, yp, w, st in scored_nums:
            bonus = 0.0
            
            # 六爻验证
            if w == yong_shen: bonus += 10.0
            elif hex_info['yuan_shen'] and w == hex_info['yuan_shen']: bonus += 6.0
            elif hex_info['ji_shen'] and w == hex_info['ji_shen']: bonus -= 4.0
            
            # 体用生克
            if ti_yong_rel == '生': bonus += 6.0
            elif ti_yong_rel == '被生': bonus += 4.0
            elif ti_yong_rel == '比和': bonus += 2.0
            
            # 紫薇能量
            bonus += hua_energy.get(w, 0) * 6.0
            
            # 双重验证加分
            if hua_energy.get(w, 0) > 0 and (w == yong_shen or (hex_info['yuan_shen'] and w == hex_info['yuan_shen'])):
                bonus += 12.0  # 紫薇+六爻同时指向
            
            candidates.append((s + bonus, n))
        
        candidates.sort(key=lambda x: -x[0])
        selected = [n for _, n in candidates[:5]]
        
        # 多样化
        wxs = [WX_F_REV.get(n, '') for n in selected]
        if len(set(wxs)) <= 2:
            for _, n in candidates:
                if n not in selected:
                    w = WX_F_REV.get(n, '')
                    if w and w not in set(wxs):
                        selected[-1] = n
                        break
        
        return sorted(selected[:5])
    
    # ===== 策略F: 热冷轮转 =====
    def pick_F_hot_cold(self, window, scored_nums, back_pairs, ticket_idx):
        """策略F: 热冷轮转 — 历史热号+冷号回补"""
        random.seed(42 + ticket_idx * 31 + 6000)
        
        # 热号(最近30期高频)
        freq_30 = [0]*35
        for _,_,f,_ in window[-30:]:
            for x in f: freq_30[x-1] += 1
        
        hot_nums = sorted([(freq_30[i], i+1) for i in range(35)], key=lambda x: -x[0])
        
        # 冷号(遗漏最久)
        n = len(window)
        miss = [n]*35
        for i,(_,_,f,_) in enumerate(reversed(window)):
            for x in f: miss[x-1] = min(miss[x-1], i)
        cold_nums = sorted([(miss[i], i+1) for i in range(35)], key=lambda x: -x[0])
        
        # 融合: 热号优先, 冷号回补
        selected = []
        # 前3个热号
        for _, n in hot_nums[:5]:
            if n not in selected and len(selected) < 3:
                selected.append(n)
        # 后2个冷号
        for _, n in cold_nums[:8]:
            if n not in selected and len(selected) < 5:
                selected.append(n)
        
        # 如果不够, 从评分补
        if len(selected) < 5:
            for _, n, _, _, _ in scored_nums:
                if n not in selected and len(selected) < 5:
                    selected.append(n)
        
        return sorted(selected[:5])
    
    def pick_back_from_scores(self, back_scores, ticket_idx, strategy_type):
        """从后区评分池中选后区"""
        seed = 42 + ticket_idx * 37 + hash(strategy_type) % 10000
        random.seed(seed)
        
        # 取top 5中的一组
        idx = (ticket_idx + len(back_scores) // 5) % min(5, len(back_scores))
        bp = back_scores[idx][1]
        return list(bp)
    
    def predict_5sets(self, window, date, period, **kw):
        """预测5注 — 后区先行! 六星策略轮换!"""
        hex_info = analyze_hexagram(date)
        ziwei_info = compute_ziwei(date)
        pair_cooc = self.build_back_pair_cooc(window)
        
        # 后区深度评分
        back_scores = self.score_back_deep(window, date, hex_info, ziwei_info)
        back_pairs = [bp for _, bp in back_scores]
        
        # 前区深度评分
        scored_nums = self.build_front_scores_deep(window, date, hex_info, ziwei_info, back_pairs, pair_cooc)
        
        # 6种策略, 取前5注
        tickets = []
        
        # A: 后区共现驱动
        back_a = self.pick_back_from_scores(back_scores, 0, 'A')
        front_a = self.pick_A_cooc_driven(scored_nums, back_pairs, 0)
        tickets.append({'front': front_a, 'back': back_a, 'strategy': 'V192-A 后区共现'})
        
        # B: 紫薇命宫共现
        back_b = self.pick_back_from_scores(back_scores, 1, 'B')
        front_b = self.pick_B_ming_palace(scored_nums, ziwei_info, back_pairs, 1)
        tickets.append({'front': front_b, 'back': back_b, 'strategy': 'V192-B 命宫共现'})
        
        # C: 紫薇四化共现
        back_c = self.pick_back_from_scores(back_scores, 2, 'C')
        front_c = self.pick_C_sihua_cooc(scored_nums, ziwei_info, back_pairs, 2)
        tickets.append({'front': front_c, 'back': back_c, 'strategy': 'V192-C 四化共现'})
        
        # D: 紫薇主星方位
        back_d = self.pick_back_from_scores(back_scores, 3, 'D')
        front_d = self.pick_D_star_palace(scored_nums, ziwei_info, back_pairs, 3)
        tickets.append({'front': front_d, 'back': back_d, 'strategy': 'V192-D 主星方位'})
        
        # E: 紫薇六爻融合
        back_e = self.pick_back_from_scores(back_scores, 4, 'E')
        front_e = self.pick_E_ziwei_liuyao(scored_nums, ziwei_info, hex_info, back_pairs, 4)
        tickets.append({'front': front_e, 'back': back_e, 'strategy': 'V192-E 紫薇六爻'})
        
        # 检查重复
        seen_fronts = set()
        for i, t in enumerate(tickets):
            ft = tuple(t['front'])
            if ft in seen_fronts:
                # 用策略F替换
                front_f = self.pick_F_hot_cold(window, scored_nums, back_pairs, 10 + i)
                back_f = self.pick_back_from_scores(back_scores, 5 + i, 'F')
                t['front'] = front_f
                t['back'] = back_f
                t['strategy'] = 'V192-F 热冷轮转'
            seen_fronts.add(tuple(t['front']))
        
        return {
            'period': period, 'date': list(date), 'model': 'V192',
            'hexagram': hex_info['hexagram'],
            'changing_hexagram': hex_info['changing_gua']['hexagram'],
            'ti_yong_rel': hex_info['ti_yong_rel'],
            'yong_shen': hex_info['yong_shen'],
            'ziwei_ming_palace': ziwei_info['ming_palace'],
            'ziwei_sihua': ziwei_info['sihua'],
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
    p=DltV192(); p.load(draws)
    print("\n"+"="*70)
    print("V192 = 后区先行·紫薇深度调节·共现驱动·六星冲奖")
    print("="*70)
    print("策略A(1注): 后区共现驱动——后区2个→前区5个共现最强")
    print("策略B(1注): 紫薇命宫共现——命宫方向+共现矩阵")
    print("策略C(1注): 紫薇四化共现——四化能量+共现矩阵")
    print("策略D(1注): 紫薇主星方位——十四主星宫位+历史频率")
    print("策略E(1注): 紫薇六爻融合——双重验证+深度共现")
    print("5注/期 — 后区先行! 紫薇深度调节! 共现驱动!")
    print("="*70)
    r=p.backtest_5sets()
    with open('/workspace/batch_v192_5sets_results.json','w',encoding='utf-8') as f: json.dump(r,f,ensure_ascii=False,indent=2)
    s=r['summary']
    print("\n"+"="*70); print("V192 关键指标"); print("="*70)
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
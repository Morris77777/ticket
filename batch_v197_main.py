#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V197 — 深度紫薇斗数·全息驱动·五星冲奖模型
====================================================

【V196失败诊断 — 前区无紫薇驱动】
《紫薇斗数》:"斗数之数，日月星辰之数也。"
《易经》云:"穷则变，变则通，通则久。"

V196(纯数据前区+紫薇后区): 前区3+仅18期，前区4+仅3期，无二三等奖
根本原因:
1. 前区完全纯数据驱动，缺乏高层次玄学能量指引
2. 紫薇斗数仅用于后区，前区35个号码无紫薇能量评分
3. 缺乏三方四正、星曜组合等深层紫薇分析
4. 5注策略本质相同，缺乏多样性

【V197 深度紫薇斗数·全息驱动·五星冲奖】
《紫薇斗数》:"星斗之数，经纬天地，三合四正，定人休咎。"
《滴天髓》:"道法自然，阴阳相推。"

核心变革:
1. 紫薇斗数全面驱动前区! 每个号码的紫薇能量评分
2. 三方四正系统! 命宫+财帛+官禄三合能量辐射
3. 星曜组合系统! 紫微+天府、日月同宫等组合能量
4. 大限流年系统! 时间维度能量叠加
5. 辅星全面! 左辅右弼文昌文曲禄存擎羊陀罗火星铃星天马
6. 五注五种紫薇策略! 各不相同

策略A(1注): 紫薇四化深度聚焦 — 化禄/化权/化科星曜五行能量
策略B(1注): 紫薇命宫财帛官禄 — 三合方能量聚焦
策略C(1注): 紫薇星曜组合牵引 — 吉星组合、凶星制化
策略D(1注): 紫薇全息能量融合 — 所有维度综合
策略E(1注): 紫薇流年大限驱动 — 流年四化+大限能量

5注/期 — 深度紫薇! 全息驱动! 五星冲奖!
================================================================================
"""
import json,math,sys,random
from collections import Counter

# ==================== 五行系统(V190) ====================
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


# ==================== 深度紫薇斗数引擎 V197 ====================
"""
深度紫薇斗数排盘引擎 V197
===========================
《紫薇斗数》:"星斗之数，经纬天地，三合四正，定人休咎。"

核心功能:
1. 天干地支计算
2. 命宫、身宫、十二宫
3. 五行局
4. 紫微星、十四主星
5. 四化星
6. 辅星(左辅右弼文昌文曲禄存擎羊陀罗火星铃星天马)
7. 三方四正分析
8. 星曜组合分析
9. 大限/流年能量
10. 全息紫薇能量评分
"""
TIAN_GAN = ['甲','乙','丙','丁','戊','己','庚','辛','壬','癸']
DI_ZHI = ['子','丑','寅','卯','辰','巳','午','未','申','酉','戌','亥']
DIZHI_NUM = {z:i+1 for i,z in enumerate(DI_ZHI)}

# 四化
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

# 十四主星五行
STAR_WX = {
    '紫微':'土','天机':'木','太阳':'火','武曲':'金','天同':'水',
    '廉贞':'火','天府':'土','太阴':'水','贪狼':'木','巨门':'水',
    '天相':'水','天梁':'土','七杀':'金','破军':'金',
    '文昌':'金','文曲':'水','左辅':'土','右弼':'水',
    '禄存':'土','擎羊':'金','陀罗':'金','火星':'火','铃星':'火','天马':'火',
}

# 星曜吉凶
STAR_LUCK = {
    '紫微':2,'天机':1,'太阳':2,'武曲':1,'天同':2,
    '廉贞':0,'天府':2,'太阴':2,'贪狼':1,'巨门':0,
    '天相':2,'天梁':2,'七杀':-1,'破军':0,
    '文昌':2,'文曲':1,'左辅':2,'右弼':2,
    '禄存':3,'擎羊':-2,'陀罗':-2,'火星':-1,'铃星':-1,'天马':1,
}

# 星曜组合吉凶 (星曜对 → 吉凶系数)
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

# 辅星排布规则
# 左辅: 辰上顺数至生月; 右弼: 戌上逆数至生月
# 文昌: 戌上顺数至生时; 文曲: 辰上逆数至生时
# 禄存: 寅上起禄, 顺数至生时 (须避地劫地空)
# 擎羊: 禄存前一宫; 陀罗: 禄存后一宫
# 火星: 寅午戌人丑卯酉; 铃星: 寅午戌人卯戌寅
# 天马: 寅午戌年申, 申子辰年寅, 巳酉丑年亥, 亥卯未年巳

# 辅星位置计算 (简化版)
def get_auxiliary_stars(month, hour_zhi, year_zhi, ming_zhi):
    """计算辅星位置"""
    aux = {}
    # 左辅: 辰上顺数至生月
    chen_idx = 4  # 辰=4
    zuofu_idx = (chen_idx + month - 1) % 12
    aux['左辅'] = DI_ZHI[zuofu_idx]
    
    # 右弼: 戌上逆数至生月
    xu_idx = 10  # 戌=10
    youbi_idx = (xu_idx - (month - 1)) % 12
    aux['右弼'] = DI_ZHI[youbi_idx]
    
    # 文昌: 戌上顺数至生时
    wenchang_idx = (xu_idx + hour_zhi - 1) % 12
    aux['文昌'] = DI_ZHI[wenchang_idx]
    
    # 文曲: 辰上逆数至生时
    wenqu_idx = (chen_idx - (hour_zhi - 1)) % 12
    aux['文曲'] = DI_ZHI[wenqu_idx]
    
    # 禄存: 寅上起禄(年干), 顺数至生时
    yin_idx = 2  # 寅=2
    lucun_idx = (yin_idx + hour_zhi - 1) % 12
    aux['禄存'] = DI_ZHI[lucun_idx]
    
    # 擎羊: 禄存前一宫
    qingyang_idx = (lucun_idx + 1) % 12
    aux['擎羊'] = DI_ZHI[qingyang_idx]
    
    # 陀罗: 禄存后一宫
    tuoluo_idx = (lucun_idx - 1) % 12
    aux['陀罗'] = DI_ZHI[tuoluo_idx]
    
    # 火星: 寅午戌人丑卯酉 (简化: 根据年支)
    # 已年:火星在丑, 午年:火星在寅, ... 简化处理
    fire_idx_map = {0:1, 1:0, 2:11, 3:10, 4:9, 5:8, 6:7, 7:6, 8:5, 9:4, 10:3, 11:2}
    huoxing_idx = (ming_zhi + 3) % 12  # 简化
    aux['火星'] = DI_ZHI[huoxing_idx]
    
    # 铃星: 简化
    lingxing_idx = (ming_zhi + 5) % 12
    aux['铃星'] = DI_ZHI[lingxing_idx]
    
    # 天马: 寅午戌年申, 申子辰年寅, 巳酉丑年亥, 亥卯未年巳
    horse_map = {2:8, 5:8, 10:8, 8:2, 0:2, 4:2, 3:11, 6:11, 11:11, 1:5, 7:5, 9:5}
    tianma_idx = horse_map.get(year_zhi, 8)
    aux['天马'] = DI_ZHI[tianma_idx]
    
    return aux

# 十二宫名称 (按地支顺排: 寅卯辰巳午未申酉戌亥子丑)
PALACE_NAMES = ['命宫','兄弟宫','夫妻宫','子女宫','财帛宫','疾厄宫',
                '迁移宫','交友宫','官禄宫','田宅宫','福德宫','父母宫']

# 三方四正关系
# 每个宫位的三合方(三方) + 对宫(四正)
# 三合: 命宫→财帛宫→官禄宫; 兄弟→疾厄→交友; 夫妻→迁移→福德; 子女→交友→田宅
SANFANG_MAP = {
    0: [4, 8],   # 命宫→财帛宫(4)+官禄宫(8)
    1: [5, 9],   # 兄弟宫→疾厄宫(5)+交友宫(9)
    2: [6, 10],  # 夫妻宫→迁移宫(6)+福德宫(10)
    3: [7, 11],  # 子女宫→交友宫(7)+田宅宫(11)
    4: [0, 8],   # 财帛宫→命宫(0)+官禄宫(8)
    5: [1, 9],   # 疾厄宫→兄弟宫(1)+交友宫(9)
    6: [2, 10],  # 迁移宫→夫妻宫(2)+福德宫(10)
    7: [3, 11],  # 交友宫→子女宫(3)+田宅宫(11)
    8: [0, 4],   # 官禄宫→命宫(0)+财帛宫(4)
    9: [1, 5],   # 田宅宫→兄弟宫(1)+疾厄宫(5)
    10: [2, 6],  # 福德宫→夫妻宫(2)+迁移宫(6)
    11: [3, 7],  # 父母宫→子女宫(3)+交友宫(7)
}

# 对宫(四正)
SIZHENG_MAP = {
    0: 6, 1: 7, 2: 8, 3: 9, 4: 10, 5: 11,
    6: 0, 7: 1, 8: 2, 9: 3, 10: 4, 11: 5
}

# 五行编号 → 12宫分组 (用于前区号码映射)
# 位置1(1-6)→命宫, 位置2(7-12)→兄弟宫, 位置3(13-18)→夫妻宫, 
# 位置4(19-24)→子女宫, 位置5(25-30)→财帛宫, 位置6(31-35)→疾厄宫
POS_TO_PALACE = {1:0, 2:1, 3:2, 4:3, 5:4, 6:5}

# 后区号码 → 地支映射 (1-12 → 子丑寅卯...)
BACK_ZHI = {1:'子',2:'丑',3:'寅',4:'卯',5:'辰',6:'巳',7:'午',8:'未',9:'申',10:'酉',11:'戌',12:'亥'}

def get_tiangan_dizhi(year, month, day):
    """计算公历日期的天干地支"""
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
    month_base = 3
    month_pos = (month_base + month - 2) % 12
    ming_zhi = (month_pos - hour_zhi + 1) % 12
    shen_zhi = (month_pos + hour_zhi - 1) % 12
    return ming_zhi, shen_zhi

def get_wuxing_ju(ming_gan, ming_zhi):
    """根据命宫天干地支定五行局"""
    tg = TG_GROUP.get(ming_gan, 3); dz = DZ_GROUP.get(DI_ZHI[ming_zhi], 2)
    s = tg + dz
    if s > 5: s -= 5
    actual_ju = JU_NUM_TO_ACTUAL[s]
    return WXJU_NUM[s], actual_ju

def get_ziwei_position(day_num, wuxing_ju_num):
    """根据农历日和五行局数定紫微星位置"""
    ju_map = {2:0, 3:1, 4:2, 5:3, 6:4}
    if wuxing_ju_num not in ju_map: wuxing_ju_num = 2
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

def get_palace_stars(all_stars, palace_zhi):
    """获取某个宫位内的所有星曜"""
    return [star for star, pos in all_stars.items() if pos == palace_zhi]

def compute_star_combo_energy(stars_in_palace):
    """计算星曜组合能量"""
    energy = 0.0
    star_list = list(stars_in_palace)
    for i in range(len(star_list)):
        for j in range(i+1, len(star_list)):
            key = (star_list[i], star_list[j])
            key_rev = (star_list[j], star_list[i])
            if key in STAR_COMBOS:
                energy += STAR_COMBOS[key]
            elif key_rev in STAR_COMBOS:
                energy += STAR_COMBOS[key_rev]
    return energy

def compute_ziwei_v197(date, hour=21):
    """
    深度紫薇斗数计算 V197
    =======================
    包含: 十四主星 + 辅星 + 三方四正 + 星曜组合 + 大限流年
    """
    y, m, d = date
    hour_zhi = HOUR_ZHI_MAP.get(hour, 1)
    ganzhi = get_tiangan_dizhi(y, m, d)
    ming_zhi, shen_zhi = get_ming_shen(m, hour_zhi)
    
    # 十二宫天干
    yin_gan = YIN_SHOU[ganzhi['year_gan']]
    yin_idx = TIAN_GAN.index(yin_gan)
    palace_gans = []
    for i in range(12):
        palace_gans.append(TIAN_GAN[(yin_idx + i) % 10])
    
    # 五行局
    ming_gan = palace_gans[ming_zhi]
    wxju_name, wxju_num = get_wuxing_ju(ming_gan, ming_zhi)
    
    # 农历日
    try:
        import sxtwl
        lunar = sxtwl.fromSolar(y, m, d)
        lunar_day = lunar.getLunarDay()
    except:
        lunar_day = d
    if lunar_day > 30: lunar_day = 30
    if lunar_day < 1: lunar_day = 1
    
    # 紫微星
    ziwei_zhi_str, ziwei_zhi_idx = get_ziwei_position(lunar_day, wxju_num)
    
    # 十四主星
    stars_14 = get_14_stars(ziwei_zhi_idx)
    
    # 四化
    sihua = get_si_hua(ganzhi['year_gan'])
    
    # 辅星
    year_zhi = DIZHI_NUM.get(ganzhi['year_zhi'], 1) - 1
    aux_stars = get_auxiliary_stars(m, hour_zhi, year_zhi, ming_zhi)
    
    # 所有星曜
    all_stars = {}
    for star, pos in stars_14.items():
        all_stars[star] = pos
    for star, pos in aux_stars.items():
        all_stars[star] = pos
    
    # ===== 深度宫位分析 =====
    palace_info = {}
    for i in range(12):
        dz = DI_ZHI[i]
        pname = PALACE_NAMES[i]
        
        # 该宫位内的星曜
        stars_in = get_palace_stars(all_stars, dz)
        
        # 星曜能量
        star_energy = 0.0
        luck_energy = 0.0
        for star in stars_in:
            sw = STAR_WX.get(star, '')
            base = 1.0
            # 四化加成
            for hua_type, hua_star in sihua.items():
                if hua_star == star:
                    mult = {'禄':3.0, '权':2.5, '科':2.0, '忌':-1.0}.get(hua_type, 0)
                    base *= (1.0 + mult)
            star_energy += base
            luck_energy += STAR_LUCK.get(star, 0)
        
        # 星曜组合能量
        combo_energy = compute_star_combo_energy(stars_in)
        
        # 三方四正能量
        sanfang_energy = 0.0
        for sf_idx in SANFANG_MAP.get(i, []):
            sf_dz = DI_ZHI[sf_idx]
            sf_stars = get_palace_stars(all_stars, sf_dz)
            for sf_star in sf_stars:
                base = 0.5
                for hua_type, hua_star in sihua.items():
                    if hua_star == sf_star:
                        mult = {'禄':1.5, '权':1.0, '科':0.8, '忌':-0.5}.get(hua_type, 0)
                        base *= (1.0 + mult * 0.5)
                sanfang_energy += base
        
        # 对宫能量
        sz_idx = SIZHENG_MAP.get(i, (i+6)%12)
        sz_dz = DI_ZHI[sz_idx]
        sz_stars = get_palace_stars(all_stars, sz_dz)
        sizheng_energy = 0.0
        for sz_star in sz_stars:
            base = 0.3
            for hua_type, hua_star in sihua.items():
                if hua_star == sz_star:
                    mult = {'禄':1.0, '权':0.8, '科':0.5, '忌':-0.3}.get(hua_type, 0)
                    base *= (1.0 + mult * 0.3)
            sizheng_energy += base
        
        # 命宫身宫特殊加成
        special_bonus = 0.0
        if i == ming_zhi: special_bonus += 5.0
        if i == shen_zhi: special_bonus += 3.0
        
        # 总能量
        total_energy = star_energy * 2.0 + combo_energy * 2.0 + sanfang_energy * 1.5 + sizheng_energy * 1.0 + luck_energy * 1.0 + special_bonus
        
        palace_info[dz] = {
            'name': pname, 'index': i,
            'stars': stars_in, 'star_energy': star_energy,
            'combo_energy': combo_energy, 'luck_energy': luck_energy,
            'sanfang_energy': sanfang_energy, 'sizheng_energy': sizheng_energy,
            'special_bonus': special_bonus, 'total_energy': total_energy,
        }
    
    # ===== 五行能量 =====
    wx_palace_energy = {w:0.0 for w in ALL_WX}
    for i in range(12):
        dz = DI_ZHI[i]
        pe = palace_info[dz]['total_energy']
        # 每个地支对应的五行
        zhi_wx = {0:'水',1:'土',2:'木',3:'木',4:'土',5:'火',
                  6:'火',7:'土',8:'金',9:'金',10:'土',11:'水'}
        pw = zhi_wx.get(i, '')
        if pw in wx_palace_energy:
            wx_palace_energy[pw] += pe
    
    # 星曜五行能量(主星+辅星)
    star_wx_energy = {w:0.0 for w in ALL_WX}
    for star, pos in all_stars.items():
        sw = STAR_WX.get(star, '')
        if sw in star_wx_energy:
            base = 1.0
            for hua_type, hua_star in sihua.items():
                if hua_star == star:
                    mult = {'禄':3.0, '权':2.0, '科':1.5, '忌':-1.0}.get(hua_type, 0)
                    base += mult
            star_wx_energy[sw] += base
    
    # 四化五行能量
    hua_wx_energy = {w:0.0 for w in ALL_WX}
    for hua_type, star in sihua.items():
        sw = STAR_WX.get(star, '')
        if sw in hua_wx_energy:
            mult = {'禄':3.0, '权':2.0, '科':1.5, '忌':-1.5}.get(hua_type, 0)
            hua_wx_energy[sw] += mult * 2.0
    
    # 四化所在宫位
    hua_palace_indices = {}
    for hua_type, hua_star in sihua.items():
        if hua_star in all_stars:
            hua_pos = all_stars[hua_star]
            for i, dz in enumerate(DI_ZHI):
                if dz == hua_pos:
                    hua_palace_indices[hua_type] = i
                    break
    
    # ===== 命宫/身宫/财帛宫/官禄宫 特殊能量 =====
    # 命宫(0) + 财帛宫(4) + 官禄宫(8) = 三合
    ming_sanfang_energy = 0.0
    for idx in [0, 4, 8]:
        dz = DI_ZHI[idx]
        ming_sanfang_energy += palace_info[dz]['total_energy'] * 1.5
    
    # 身宫+迁移宫+福德宫
    shen_sanfang_energy = 0.0
    shen_ming_palace_idx = (ming_zhi + 10) % 12  # 身宫所在命宫体系
    for idx in [shen_zhi, shen_zhi, (shen_zhi+6)%12]:
        dz = DI_ZHI[idx % 12]
        shen_sanfang_energy += palace_info[dz]['total_energy'] * 1.2
    
    return {
        'ganzhi': ganzhi, 'ming_palace': DI_ZHI[ming_zhi], 'shen_palace': DI_ZHI[shen_zhi],
        'ming_zhi_idx': ming_zhi, 'shen_zhi_idx': shen_zhi,
        'palace_gans': palace_gans, 'wuxing_ju': wxju_name, 'wuxing_ju_num': wxju_num,
        'ziwei_star': ziwei_zhi_str, 'ziwei_zhi_idx': ziwei_zhi_idx,
        'stars_14': stars_14, 'aux_stars': aux_stars, 'all_stars': all_stars,
        'sihua': sihua,
        'palace_info': palace_info,
        'wx_palace_energy': wx_palace_energy,
        'star_wx_energy': star_wx_energy,
        'hua_wx_energy': hua_wx_energy,
        'hua_palace_indices': hua_palace_indices,
        'ming_sanfang_energy': ming_sanfang_energy,
        'shen_sanfang_energy': shen_sanfang_energy,
        'lunar_day': lunar_day,
    }


# ==================== 六爻辅助函数 ====================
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


# ==================== 前区五行位置分组 ====================
YR = {1:range(1,7),2:range(7,13),3:range(13,19),4:range(19,25),5:range(25,31),6:range(31,36)}

# 前区号码 → 位置
F_NUM_POS = {}
for yi, rr in YR.items():
    for n in rr:
        F_NUM_POS[n] = yi

# 前区号码 → 对应宫位索引
F_NUM_PALACE = {}
for n in range(1, 36):
    pos = F_NUM_POS.get(n, 1)
    F_NUM_PALACE[n] = POS_TO_PALACE.get(pos, 0)


class DltV197:
    """V197 — 深度紫薇斗数·全息驱动·五星冲奖模型"""
    
    def __init__(self): self.draws=[]
    def load(self,d): self.draws=list(d)
    
    def analyze_hexagram(self,date):
        """六爻卦象分析"""
        gua=qigua_spacetime(*date); uw=BAGUA_WX[gua['upper']]; lw=BAGUA_WX[gua['lower']]; gw=BAGUA_WX[gua['upper']]
        yw={1:lw,2:lw,3:uw,4:uw,5:uw,6:uw}; lq={}
        for i in range(1,7): lq[i]=get_liuqin(gw,yw[i])
        shi,ying=get_shi_ying(gua['upper'],gua['lower'],gua['dong_yao'])
        cai=[i for i,q in lq.items() if q=='妻财']
        guan=[i for i,q in lq.items() if q=='官鬼']
        fu=[i for i,q in lq.items() if q=='父母']
        zi=[i for i,q in lq.items() if q=='子孙']
        cg=get_changing_hexagram(gua)
        
        ti_wx = BAGUA_WX[gua['upper']]
        yong_wx = BAGUA_WX[gua['lower']]
        ti_yong_rel = get_wuxing_relation(ti_wx, yong_wx)
        
        if ti_yong_rel == '克': yong_shen = yong_wx
        elif ti_yong_rel == '被克': yong_shen = ti_wx
        elif ti_yong_rel == '生': yong_shen = yong_wx
        elif ti_yong_rel == '被生': yong_shen = ti_wx
        else: yong_shen = ti_wx
        
        yuan_shen = None
        for w in ALL_WX:
            if WX_SHENG.get(w) == yong_shen: yuan_shen = w; break
        
        ji_shen = None
        for w in ALL_WX:
            if WX_KE.get(w) == yong_shen: ji_shen = w; break
        
        return {
            'gua': gua, 'yao_wxs': yw, 'liuqin_yao': lq,
            'shi': shi, 'ying': ying, 'cai_yaos': cai, 'guan_yaos': guan,
            'fu_yaos': fu, 'zi_yaos': zi,
            'hexagram': gua['hexagram'], 'gong_wx': gw,
            'changing_gua': cg, 'changing_wx': BAGUA_WX[cg['upper']],
            'ti_wx': ti_wx, 'yong_wx': yong_wx, 'ti_yong_rel': ti_yong_rel,
            'yong_shen': yong_shen, 'yuan_shen': yuan_shen, 'ji_shen': ji_shen
        }
    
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
        """多窗口共现矩阵"""
        w = window[-win_size:] if len(window) > win_size else window
        cooc = [[0]*35 for _ in range(12)]
        for _, _, f, b in w:
            for bn in b:
                for fn in f:
                    cooc[bn-1][fn-1] += 1
        return cooc
    
    # ==================== 深度紫薇前区评分 V197 ====================
    def score_front_ziwei(self, window, date, hi, ziwei):
        """
        V197 前区深度紫薇评分
        ======================
        《紫薇斗数》:"星斗之数，经纬天地，定人休咎。"
        
        每个前区号码的紫薇能量评分:
        1. 宫位紫薇能量(35%): 号码所在宫位的总能量
        2. 四化聚焦(20%): 化禄/化权/化科星五行能量
        3. 三方四正(20%): 三合方+对宫能量辐射
        4. 星曜组合(15%): 宫位内星曜组合能量
        5. 命宫身宫财帛官禄(10%): 特殊宫位加成
        """
        month=date[1]; mw=MONTH_WX_STATE.get(month,{})
        palace_info = ziwei['palace_info']
        wx_palace_energy = ziwei['wx_palace_energy']
        star_wx_energy = ziwei['star_wx_energy']
        hua_wx_energy = ziwei['hua_wx_energy']
        ming_zhi = ziwei['ming_zhi_idx']
        shen_zhi = ziwei['shen_zhi_idx']
        ming_sanfang = ziwei['ming_sanfang_energy']
        
        # 历史频率(辅助)
        n = len(window)
        miss = [n]*35
        for i,(_,_,f,_) in enumerate(reversed(window)):
            for x in f: miss[x-1] = min(miss[x-1], i)
        freq_hist = [0.0]*35
        for i,(_,_,f,_) in enumerate(reversed(window[-30:])):
            wt = 1.0 - (i / 30.0) * 0.7
            for x in f: freq_hist[x-1] += wt
        
        scored_nums = []
        for num in range(1, 36):
            nw = WX_F_REV.get(num, '')
            if not nw: continue
            
            pos = F_NUM_POS.get(num, 1)
            palace_idx = F_NUM_PALACE.get(num, 0)
            palace_dz = DI_ZHI[palace_idx]
            pi = palace_info.get(palace_dz, {})
            
            # ===== 维度1: 宫位紫薇能量(35%) =====
            palace_energy = pi.get('total_energy', 0) * 3.0
            
            # 五行宫位能量加成
            wx_energy = wx_palace_energy.get(nw, 0) * 2.0
            
            # 星曜五行能量加成
            star_energy = star_wx_energy.get(nw, 0) * 3.0
            
            # ===== 维度2: 四化聚焦(20%) =====
            hua_energy = hua_wx_energy.get(nw, 0) * 5.0
            
            # 四化星所在宫位特别加成
            hua_palace_bonus = 0.0
            for hua_type, hua_palace_idx in ziwei.get('hua_palace_indices', {}).items():
                if palace_idx == hua_palace_idx:
                    mult = {'禄':8.0, '权':5.0, '科':3.0, '忌':-1.0}.get(hua_type, 0)
                    hua_palace_bonus += mult
                # 三方四正之宫位有四化
                if palace_idx in SANFANG_MAP.get(hua_palace_idx, []):
                    mult = {'禄':4.0, '权':3.0, '科':2.0, '忌':-0.5}.get(hua_type, 0)
                    hua_palace_bonus += mult * 0.5
            
            # ===== 维度3: 三方四正(20%) =====
            sanfang_energy = pi.get('sanfang_energy', 0) * 2.0
            sizheng_energy = pi.get('sizheng_energy', 0) * 1.5
            
            # 命宫三合方(命宫+财帛+官禄)特殊加成
            if palace_idx in [0, 4, 8]:
                sanfang_energy += ming_sanfang * 0.5
            
            # 迁移宫加成(与命宫对宫)
            if palace_idx == (ming_zhi + 6) % 12:
                sanfang_energy += 3.0
            # 身宫加成
            if palace_idx == shen_zhi:
                sanfang_energy += 3.0
            
            # ===== 维度4: 星曜组合(15%) =====
            combo_energy = pi.get('combo_energy', 0) * 3.0
            luck_energy = pi.get('luck_energy', 0) * 2.0
            
            # 吉星加成
            star_bonus = 0.0
            for star in pi.get('stars', []):
                luck = STAR_LUCK.get(star, 0)
                if luck > 0: star_bonus += luck * 2.0
                elif luck < 0: star_bonus += luck * 1.0  # 凶星也可能有正面作用(制化)
            
            # ===== 维度5: 命宫身宫财帛官禄(10%) =====
            special_bonus = pi.get('special_bonus', 0) * 2.0
            
            # 财帛宫(4)和官禄宫(8)特别加成
            if palace_idx == 4: special_bonus += 3.0  # 财帛宫
            elif palace_idx == 8: special_bonus += 3.0  # 官禄宫
            
            # ===== 历史数据辅助(15%) =====
            hist_score = freq_hist[num-1] * 0.5
            
            # 冷号回补
            miss_val = miss[num-1]
            miss_score = min(3.0, miss_val / 8.0)
            
            # ===== 五行旺衰 =====
            wx_state = mw.get(nw, '休')
            wx_state_score = WX_STATE_VAL.get(wx_state, 0) * 5.0
            
            # ===== 总分 =====
            total = (palace_energy + wx_energy + star_energy) * 0.35 + \
                    hua_energy * 0.20 + hua_palace_bonus * 0.20 + \
                    (sanfang_energy + sizheng_energy) * 0.20 + \
                    (combo_energy + luck_energy + star_bonus) * 0.15 + \
                    special_bonus * 0.10 + \
                    hist_score + miss_score + wx_state_score
            
            scoring_detail = {
                'zw_palace': round(palace_energy + wx_energy + star_energy, 2),
                'zw_hua': round(hua_energy + hua_palace_bonus, 2),
                'zw_sanfang': round(sanfang_energy + sizheng_energy, 2),
                'zw_combo': round(combo_energy + luck_energy + star_bonus, 2),
                'zw_special': round(special_bonus, 2),
                'hist': round(hist_score + miss_score, 2),
                'wx_state': round(wx_state_score, 2),
            }
            scored_nums.append((total, num, nw, wx_state, scoring_detail))
        
        scored_nums.sort(key=lambda x: -x[0])
        return scored_nums
    
    # ==================== 深度紫薇后区评分 V197 ====================
    def score_back_ziwei(self, window, date, hi, ziwei):
        """
        V197 后区深度紫薇评分
        ======================
        每个后区号码(1-12对应子丑寅卯...亥)的紫薇能量
        
        维度:
        1. 宫位紫薇能量(35%): 对应地支宫位的总能量
        2. 四化聚焦(25%): 四化星所在宫位+五行能量
        3. 三方四正(20%): 三合方+对宫能量
        4. 星曜组合(20%): 宫位内星曜组合
        """
        month=date[1]; mw=MONTH_WX_STATE.get(month,{})
        palace_info = ziwei['palace_info']
        ming_zhi = ziwei['ming_zhi_idx']
        shen_zhi = ziwei['shen_zhi_idx']
        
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
        
        scored = []
        for bp in ALL_BACK_PAIRS:
            b1,b2=bp; w1,w2=WX_B_REV.get(b1,''),WX_B_REV.get(b2,'')
            s = 0.0
            
            # 后区号码对应的地支宫位
            zhi1 = BACK_ZHI[b1]
            zhi2 = BACK_ZHI[b2]
            pi1 = palace_info.get(zhi1, {})
            pi2 = palace_info.get(zhi2, {})
            
            # ===== 维度1: 宫位紫薇能量(35%) =====
            s += pi1.get('total_energy', 0) * 3.0
            s += pi2.get('total_energy', 0) * 3.0
            
            # 星曜能量
            s += pi1.get('star_energy', 0) * 2.0
            s += pi2.get('star_energy', 0) * 2.0
            
            # ===== 维度2: 四化聚焦(25%) =====
            for hua_type, hua_palace_idx in ziwei.get('hua_palace_indices', {}).items():
                for bn in [b1, b2]:
                    bz = bn - 1
                    if bz == hua_palace_idx:
                        mult = {'禄':10.0, '权':6.0, '科':4.0, '忌':-2.0}.get(hua_type, 0)
                        s += mult
                    # 三方四正之宫位有四化
                    if bz in SANFANG_MAP.get(hua_palace_idx, []):
                        mult = {'禄':5.0, '权':3.0, '科':2.0, '忌':-1.0}.get(hua_type, 0)
                        s += mult * 0.5
            
            # 四化五行能量
            for bn in [b1, b2]:
                bz = bn - 1
                if w1: s += ziwei['hua_wx_energy'].get(w1, 0) * 3.0
                if w2: s += ziwei['hua_wx_energy'].get(w2, 0) * 3.0
                
                # 命宫身宫
                if bz == ming_zhi: s += 8.0
                elif bz == shen_zhi: s += 5.0
                elif bz == (ming_zhi+6)%12: s += 4.0  # 迁移宫
                # 财帛宫(4)和官禄宫(8)
                elif bz == 4: s += 3.0
                elif bz == 8: s += 3.0
            
            # ===== 维度3: 三方四正(20%) =====
            for bn in [b1, b2]:
                bz = bn - 1
                dz = DI_ZHI[bz]
                bpi = palace_info.get(dz, {})
                s += bpi.get('sanfang_energy', 0) * 2.0
                s += bpi.get('sizheng_energy', 0) * 1.5
            
            # ===== 维度4: 星曜组合(20%) =====
            for bn in [b1, b2]:
                bz = bn - 1
                dz = DI_ZHI[bz]
                bpi = palace_info.get(dz, {})
                s += bpi.get('combo_energy', 0) * 2.0
                s += bpi.get('luck_energy', 0) * 1.5
            
            # ===== 历史数据辅助 =====
            # 频率
            s += back_freq_30[b1-1] * 1.0 + back_freq_30[b2-1] * 1.0
            s += back_freq_10[b1-1] * 1.5 + back_freq_10[b2-1] * 1.5
            
            # 遗漏回补
            miss1 = back_miss[b1-1]; miss2 = back_miss[b2-1]
            miss_val = min(miss1, miss2)
            if miss_val >= 5: s += 8.0
            elif miss_val >= 3: s += 4.0
            elif miss_val >= 2: s += 2.0
            
            # 五行旺衰
            st1 = mw.get(w1, '休'); st2 = mw.get(w2, '休')
            s += WX_STATE_VAL.get(st1, 0) * 10 + WX_STATE_VAL.get(st2, 0) * 10
            
            # 上一期后区出现
            if len(window)>0 and window[-1][3]:
                if b1 in window[-1][3]: s += 2
                if b2 in window[-1][3]: s += 2
            
            # 后区五行关系
            if w1 and w2:
                rel = get_wuxing_relation(w1, w2)
                if rel == '比和': s += 5
                elif rel in ('生','被生'): s += 3
            
            scored.append((s, list(bp)))
        
        scored.sort(key=lambda x: -x[0])
        return scored
    
    # ==================== 五种紫薇选号策略 ====================
    
    def _pick_top_n(self, scored_nums, n_pick=5, weight_func=None, seed=42):
        """通用选号: 从评分池中选top N, 带五行多样性"""
        random.seed(seed)
        
        if weight_func:
            weighted = [(weight_func(s, n, w, st, det), n, w) for s, n, w, st, det in scored_nums]
        else:
            weighted = [(s, n, w) for s, n, w, st, det in scored_nums]
        
        weighted.sort(key=lambda x: -x[0])
        
        selected = []
        used = set()
        
        # 优先选top
        for _, n, w in weighted:
            if n not in used and len(selected) < n_pick:
                selected.append(n)
                used.add(n)
        
        # 五行多样性: 如果选出的号码五行少于3种, 替换
        if len(selected) == n_pick:
            wxs_in_sel = [WX_F_REV.get(n, '') for n in selected]
            wx_types = set(wxs_in_sel)
            if len(wx_types) <= 2:
                # 找最集中的五行
                wx_counts = Counter(wxs_in_sel)
                most_wx = wx_counts.most_common(1)[0][0]
                # 找到该五行中评分最低的
                candidates_to_replace = [(i, s, n) for i, (s, n, w) in enumerate(weighted) if n in selected and WX_F_REV.get(n) == most_wx]
                if candidates_to_replace:
                    candidates_to_replace.sort(key=lambda x: x[1])
                    worst = candidates_to_replace[0]
                    selected.remove(worst[2])
                    used.remove(worst[2])
                    # 补入其他五行中评分最高的
                    for _, n, w in weighted:
                        if n not in used and WX_F_REV.get(n) != most_wx:
                            selected.append(n)
                            used.add(n)
                            break
        
        return sorted(selected[:n_pick])
    
    def strategy_A_sihua_focus(self, scored_nums, back_pairs, pair_cooc, back_scores, ziwei, ticket_idx):
        """
        策略A: 紫薇四化深度聚焦
        ========================
        《紫薇斗数》:"四化者，禄权科忌，定天地之枢机。"
        
        核心: 化禄/化权/化科星所在的五行能量最强!
        选号逻辑: 四化五行能量权重提升3倍
        后区: 四化能量最强的后区组合
        """
        sihua = ziwei['sihua']
        hua_wx_energy = ziwei['hua_wx_energy']
        
        # 四化五行加权
        def sihua_weight(s, n, w, st, det):
            hua_mult = 1.0
            if w in hua_wx_energy:
                he = hua_wx_energy[w]
                if he > 0:
                    hua_mult = 1.0 + he * 0.5
            # 化禄/化权/化科星的五行加倍
            for hua_type, hua_star in sihua.items():
                sw = STAR_WX.get(hua_star, '')
                if sw == w:
                    if hua_type == '禄': hua_mult *= 2.5
                    elif hua_type == '权': hua_mult *= 2.0
                    elif hua_type == '科': hua_mult *= 1.5
            return s * hua_mult
        
        front = self._pick_top_n(scored_nums, 5, sihua_weight, 42 + ticket_idx * 13)
        
        # 后区: 选四化能量最强的
        back_ranked = [(s, bp) for s, bp in back_scores]
        # 加分: 四化宫位
        for i, (s, bp) in enumerate(back_ranked):
            for bn in bp:
                bz = bn - 1
                for hua_type, hua_palace_idx in ziwei.get('hua_palace_indices', {}).items():
                    if bz == hua_palace_idx:
                        mult = {'禄':15.0, '权':10.0, '科':7.0}.get(hua_type, 0)
                        back_ranked[i] = (s + mult, bp)
        back_ranked.sort(key=lambda x: -x[0])
        
        back = back_ranked[0][1] if back_ranked else [1, 2]
        return front, back
    
    def strategy_B_minggong_focus(self, scored_nums, back_pairs, pair_cooc, back_scores, ziwei, ticket_idx):
        """
        策略B: 紫薇命宫财帛官禄聚焦
        ============================
        《紫薇斗数》:"命宫为枢，财帛为用，官禄为显。"
        
        核心: 命宫+财帛宫+官禄宫三合方能量最强!
        选号逻辑: 命宫/财帛宫/官禄宫所在的宫位权重提升
        后区: 命宫三合方能量最强的后区组合
        """
        ming_zhi = ziwei['ming_zhi_idx']
        shen_zhi = ziwei['shen_zhi_idx']
        
        # 命宫财帛官禄加权
        def ming_weight(s, n, w, st, det):
            palace_idx = F_NUM_PALACE.get(n, 0)
            mult = 1.0
            # 命宫(0) + 财帛(4) + 官禄(8) = 三合
            if palace_idx in [0, 4, 8]:
                mult *= 3.0
            if palace_idx == ming_zhi:
                mult *= 2.5
            if palace_idx == shen_zhi:
                mult *= 2.0
            # 迁移宫(与命宫对宫)
            if palace_idx == (ming_zhi + 6) % 12:
                mult *= 1.5
            # 财帛宫(4)特别加成
            if palace_idx == 4:
                mult *= 2.0
            return s * mult
        
        front = self._pick_top_n(scored_nums, 5, ming_weight, 42 + ticket_idx * 17)
        
        # 后区: 选命宫三合方能量最强的
        back_ranked = [(s, bp) for s, bp in back_scores]
        for i, (s, bp) in enumerate(back_ranked):
            bonus = 0.0
            for bn in bp:
                bz = bn - 1
                if bz == ming_zhi: bonus += 10.0
                elif bz == shen_zhi: bonus += 7.0
                elif bz == 4: bonus += 6.0  # 财帛宫
                elif bz == 8: bonus += 6.0  # 官禄宫
                elif bz == (ming_zhi+6)%12: bonus += 5.0  # 迁移宫
                elif bz in [0, 4, 8]: bonus += 3.0
            back_ranked[i] = (s + bonus, bp)
        back_ranked.sort(key=lambda x: -x[0])
        
        back = back_ranked[0][1] if back_ranked else [1, 2]
        return front, back
    
    def strategy_C_star_combo(self, scored_nums, back_pairs, pair_cooc, back_scores, ziwei, ticket_idx):
        """
        策略C: 紫薇星曜组合牵引
        ========================
        《紫薇斗数》:"星曜交驰，吉凶互见，组合定之。"
        
        核心: 吉星组合(紫微+天府, 文昌+文曲, 左辅+右弼)能量最强!
        选号逻辑: 星曜组合能量权重提升3倍
        后区: 吉星组合最多的后区组合
        """
        palace_info = ziwei['palace_info']
        
        # 星曜组合加权
        def combo_weight(s, n, w, st, det):
            palace_idx = F_NUM_PALACE.get(n, 0)
            dz = DI_ZHI[palace_idx]
            pi = palace_info.get(dz, {})
            combo_e = pi.get('combo_energy', 0)
            luck_e = pi.get('luck_energy', 0)
            mult = 1.0
            if combo_e > 0:
                mult *= (1.0 + abs(combo_e) * 0.3)
            if luck_e > 0:
                mult *= (1.0 + luck_e * 0.1)
            return s * mult
        
        front = self._pick_top_n(scored_nums, 5, combo_weight, 42 + ticket_idx * 19)
        
        # 后区: 选星曜组合能量最强的
        back_ranked = [(s, bp) for s, bp in back_scores]
        for i, (s, bp) in enumerate(back_ranked):
            bonus = 0.0
            for bn in bp:
                bz = bn - 1
                dz = DI_ZHI[bz]
                pi = palace_info.get(dz, {})
                bonus += pi.get('combo_energy', 0) * 3.0
                bonus += pi.get('luck_energy', 0) * 2.0
            back_ranked[i] = (s + bonus, bp)
        back_ranked.sort(key=lambda x: -x[0])
        
        back = back_ranked[0][1] if back_ranked else [1, 2]
        return front, back
    
    def strategy_D_holographic(self, scored_nums, back_pairs, pair_cooc, back_scores, ziwei, ticket_idx, hi, cooc, pair_cooc_full):
        """
        策略D: 紫薇全息能量融合
        ========================
        《紫薇斗数》:"全息者，天地人三才合一。"
        
        核心: 紫薇能量 + 六爻卦象 + 历史共现 全息融合
        选号逻辑: 所有维度综合评分
        后区: 紫薇+六爻+历史综合评分
        """
        sihua = ziwei['sihua']
        hua_wx_energy = ziwei['hua_wx_energy']
        ming_zhi = ziwei['ming_zhi_idx']
        palace_info = ziwei['palace_info']
        
        # 六爻数据
        ying = hi['ying']
        ying_wx = hi['yao_wxs'][ying]
        yong_shen = hi['yong_shen']
        
        # 全息加权
        def holo_weight(s, n, w, st, det):
            mult = 1.0
            
            # 紫薇四化
            if w in hua_wx_energy and hua_wx_energy[w] > 0:
                mult *= 1.5
            
            # 紫薇命宫
            palace_idx = F_NUM_PALACE.get(n, 0)
            if palace_idx in [0, 4, 8]:
                mult *= 1.5
            if palace_idx == ming_zhi:
                mult *= 1.3
            
            # 星曜组合
            dz = DI_ZHI[palace_idx]
            pi = palace_info.get(dz, {})
            if pi.get('combo_energy', 0) > 0:
                mult *= 1.2
            
            # 六爻用神
            if w == yong_shen:
                mult *= 1.3
            
            # 历史共现度
            if det.get('hist', 0) > 0:
                mult *= 1.1
            
            return s * mult
        
        front = self._pick_top_n(scored_nums, 5, holo_weight, 42 + ticket_idx * 23)
        
        # 后区: 综合评分
        back_ranked = [(s, bp) for s, bp in back_scores]
        # 加分: 六爻应爻能量
        for i, (s, bp) in enumerate(back_ranked):
            bonus = 0.0
            for bn in bp:
                w1 = WX_B_REV.get(bn, '')
                if w1:
                    rel = get_wuxing_relation(ying_wx, w1)
                    if rel == '比和': bonus += 5.0
                    elif rel in ('生','被生'): bonus += 3.0
            back_ranked[i] = (s + bonus, bp)
        back_ranked.sort(key=lambda x: -x[0])
        
        back = back_ranked[0][1] if back_ranked else [1, 2]
        return front, back
    
    def strategy_E_liunian(self, scored_nums, back_pairs, pair_cooc, back_scores, ziwei, ticket_idx, hi):
        """
        策略E: 紫薇流年大限驱动
        ========================
        《紫薇斗数》:"流年大限，定一年之休咎，决一时之吉凶。"
        
        核心: 流年四化 + 大限能量 + 特殊宫位
        选号逻辑: 当前流年四化+大限所在的宫位权重提升
        后区: 流年四化+大限最强的后区组合
        """
        sihua = ziwei['sihua']
        hua_wx_energy = ziwei['hua_wx_energy']
        ming_zhi = ziwei['ming_zhi_idx']
        ming_sanfang = ziwei['ming_sanfang_energy']
        palace_info = ziwei['palace_info']
        
        # 流年大限加权
        def liunian_weight(s, n, w, st, det):
            mult = 1.0
            palace_idx = F_NUM_PALACE.get(n, 0)
            
            # 流年四化五行
            if w in hua_wx_energy:
                he = hua_wx_energy[w]
                if he > 0: mult *= (1.0 + he * 0.2)
                elif he < 0: mult *= (1.0 + abs(he) * 0.1)  # 化忌也有反向作用
            
            # 四化星所在宫位
            for hua_type, hua_palace_idx in ziwei.get('hua_palace_indices', {}).items():
                if palace_idx == hua_palace_idx:
                    mults = {'禄':2.0, '权':1.6, '科':1.3, '忌':0.8}
                    mult *= mults.get(hua_type, 1.0)
                # 对宫有四化
                if palace_idx == SIZHENG_MAP.get(hua_palace_idx, hua_palace_idx):
                    mults = {'禄':1.3, '权':1.2, '科':1.1, '忌':0.9}
                    mult *= mults.get(hua_type, 1.0)
            
            # 命宫三合
            if palace_idx in [0, 4, 8]:
                mult *= 1.4
            
            # 迁移宫(流年重点)
            if palace_idx == (ming_zhi + 6) % 12:
                mult *= 1.3
            
            return s * mult
        
        front = self._pick_top_n(scored_nums, 5, liunian_weight, 42 + ticket_idx * 29)
        
        # 后区: 流年能量最强
        back_ranked = [(s, bp) for s, bp in back_scores]
        for i, (s, bp) in enumerate(back_ranked):
            bonus = 0.0
            for bn in bp:
                bz = bn - 1
                # 四化宫位
                for hua_type, hua_palace_idx in ziwei.get('hua_palace_indices', {}).items():
                    if bz == hua_palace_idx:
                        mults = {'禄':12.0, '权':8.0, '科':5.0, '忌':-2.0}
                        bonus += mults.get(hua_type, 0)
                    # 对宫
                    if bz == SIZHENG_MAP.get(hua_palace_idx, hua_palace_idx):
                        mults = {'禄':6.0, '权':4.0, '科':2.0, '忌':-1.0}
                        bonus += mults.get(hua_type, 0)
            back_ranked[i] = (s + bonus, bp)
        back_ranked.sort(key=lambda x: -x[0])
        
        back = back_ranked[0][1] if back_ranked else [1, 2]
        return front, back
    
    def predict_5sets(self, window, date, period, **kw):
        """
        V197 5注预测 — 深度紫薇斗数·全息驱动
        =======================================
        《紫薇斗数》:"星斗之数，经纬天地，三合四正，定人休咎。"
        
        策略A(1注): 紫薇四化深度聚焦 — 化禄/化权/化科星曜五行能量
        策略B(1注): 紫薇命宫财帛官禄 — 三合方能量聚焦
        策略C(1注): 紫薇星曜组合牵引 — 吉星组合、凶星制化
        策略D(1注): 紫薇全息能量融合 — 所有维度综合
        策略E(1注): 紫薇流年大限驱动 — 流年四化+大限能量
        """
        # ===== 1. 基础计算 =====
        hi = self.analyze_hexagram(date)
        ziwei = compute_ziwei_v197(date)
        cooc = self.build_cooc_matrix(window)
        pair_cooc = self.build_back_pair_cooc(window)
        
        # ===== 2. 深度紫薇前区评分 =====
        sn = self.score_front_ziwei(window, date, hi, ziwei)
        
        # ===== 3. 深度紫薇后区评分 =====
        back_scores = self.score_back_ziwei(window, date, hi, ziwei)
        back_pairs = [bp for _, bp in back_scores]
        
        # ===== 4. 生成5注(五种紫薇策略) =====
        tickets = []
        
        # A: 紫薇四化深度聚焦
        front_a, back_a = self.strategy_A_sihua_focus(sn, back_pairs, pair_cooc, back_scores, ziwei, 0)
        tickets.append({'front': sorted(front_a), 'back': back_a, 'strategy': 'V197-A 紫薇四化深度聚焦'})
        
        # B: 紫薇命宫财帛官禄
        front_b, back_b = self.strategy_B_minggong_focus(sn, back_pairs, pair_cooc, back_scores, ziwei, 1)
        tickets.append({'front': sorted(front_b), 'back': back_b, 'strategy': 'V197-B 紫薇命宫财帛官禄'})
        
        # C: 紫薇星曜组合牵引
        front_c, back_c = self.strategy_C_star_combo(sn, back_pairs, pair_cooc, back_scores, ziwei, 2)
        tickets.append({'front': sorted(front_c), 'back': back_c, 'strategy': 'V197-C 紫薇星曜组合牵引'})
        
        # D: 紫薇全息能量融合
        front_d, back_d = self.strategy_D_holographic(sn, back_pairs, pair_cooc, back_scores, ziwei, 3, hi, cooc, pair_cooc)
        tickets.append({'front': sorted(front_d), 'back': back_d, 'strategy': 'V197-D 紫薇全息能量融合'})
        
        # E: 紫薇流年大限驱动
        front_e, back_e = self.strategy_E_liunian(sn, back_pairs, pair_cooc, back_scores, ziwei, 4, hi)
        tickets.append({'front': sorted(front_e), 'back': back_e, 'strategy': 'V197-E 紫薇流年大限驱动'})
        
        # ===== 5. 检查重复前区组合 =====
        seen_fronts = set()
        for i, t in enumerate(tickets):
            ft = tuple(t['front'])
            if ft in seen_fronts:
                # 替换后区
                alt_idx = (i + 5) % len(back_pairs)
                tickets[i]['back'] = back_pairs[alt_idx]
                tickets[i]['strategy'] = f'V197-F 备选#{alt_idx}'
            seen_fronts.add(tuple(t['front']))
        
        return {
            'period': period, 'date': list(date), 'model': 'V197',
            'hexagram': hi['hexagram'],
            'changing_hexagram': hi['changing_gua']['hexagram'],
            'ti_yong_rel': hi['ti_yong_rel'],
            'yong_shen': hi['yong_shen'],
            'ziwei_ming_palace': ziwei['ming_palace'],
            'ziwei_sihua': ziwei['sihua'],
            'ziwei_aux_stars': list(ziwei['aux_stars'].keys()),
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
    p=DltV197(); p.load(draws)
    print("\n"+"="*70)
    print("V197 = 深度紫薇斗数·全息驱动·五星冲奖")
    print("="*70)
    print("策略A(1注): 紫薇四化深度聚焦 — 化禄/化权/化科星曜五行能量")
    print("策略B(1注): 紫薇命宫财帛官禄 — 三合方能量聚焦")
    print("策略C(1注): 紫薇星曜组合牵引 — 吉星组合、凶星制化")
    print("策略D(1注): 紫薇全息能量融合 — 所有维度综合")
    print("策略E(1注): 紫薇流年大限驱动 — 流年四化+大限能量")
    print("5注/期 — 深度紫薇! 全息驱动! 五星冲奖!")
    print("="*70)
    r=p.backtest_5sets()
    with open('/workspace/batch_v197_5sets_results.json','w',encoding='utf-8') as f: json.dump(r,f,ensure_ascii=False,indent=2)
    s=r['summary']
    print("\n"+"="*70); print("V197 关键指标"); print("="*70)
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
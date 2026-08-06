#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V164 — 变卦链式·后区联动·12独立策略模型
===================================================

【国学第一性原理突破】

V163瓶颈分析(180期):
  前区4+ = 1次 || 前区3+后区2 = 2期 || 三四等奖 = 0
  根源: 12注共享核心号码 → 相关性过高 → 多样性不足
  后区与前区独立预测 → 无法同时命中

【V164 三大核心变革】

变革一: 卦象链式演化 (《易经》"生生之谓易")
  不再用时空起卦(每期独立), 改用上一期实际号码起卦
  上一期号码 → 五行 → 八卦 → 本卦 → 变卦(未来趋势)
  体卦(当前状态) ↔ 用卦(未来趋势) 生克关系决定能量场

变革二: 后区驱动 (《滴天髓》"先定根基,后论生克")
  先预测后区(12个独立策略 × 1个后区)
  每个后区组合匹配最兼容的前区号码
  兼容性: 历史共现 + 五行生克 + 体用关系 + 变卦共振

变革三: 12独立策略 (《孙子兵法》"兵无常势,水无常形")
  12注各自独立选择后区+前区
  每注覆盖不同维度: 变卦链/后区驱动/五行中和/混合驱动
  保证真正的多样性

【12策略设计】
  策略A(3注): 变卦链·体用生克 (卦象演化主导)
  策略B(3注): 后区驱动·历史共现 (后区优先匹配)
  策略C(3注): 五行中和·能量平衡 (五行分布约束)
  策略D(3注): 混合驱动·综合评分 (全信号融合)

【预期突破】
  前区3+后区2 → 5+/180期 → 六等奖/四等奖突破
  前区4+ → 3+/180期 → 七等奖/五等奖突破
  前区3+后区2+ ≥ 1期 → 四等奖突破
  前区5 → 0期 → 三等奖待突破

================================================================================
"""
import json, math, sys, random
from collections import Counter

WX_SHENG = {'金':'水','水':'木','木':'火','火':'土','土':'金'}
WX_KE    = {'金':'木','木':'土','土':'水','水':'火','火':'金'}
ALL_WX   = ['金','木','水','火','土']

BAGUA = {1:'乾',2:'兑',3:'离',4:'震',5:'巽',6:'坎',7:'艮',8:'坤'}
BAGUA_WX = {'乾':'金','兑':'金','离':'火','震':'木','巽':'木','坎':'水','艮':'土','坤':'土'}

WX_F = {
    '金':[7,8,17,18,27,28],'木':[1,2,11,12,21,22,31,32],
    '水':[9,10,19,20,29,30],'火':[3,4,13,14,23,24,33,34],'土':[5,6,15,16,25,26,35]
}
WX_F_REV = {}
for w, nums in WX_F.items():
    for n in nums: WX_F_REV[n] = w

WX_B = {'金':[7,8],'木':[1,2,11,12],'水':[9,10],'火':[3,4],'土':[5,6]}
WX_B_REV = {}
for w, nums in WX_B.items():
    for n in nums: WX_B_REV[n] = w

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

SHI_YING_MAP = {1: 4, 2: 5, 3: 6, 4: 1, 5: 2, 6: 3}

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


def get_hour_zhi(hour):
    hour_map = {
        23:1, 0:1, 1:2, 2:2, 3:3, 4:3, 5:4, 6:4,
        7:5, 8:5, 9:6, 10:6, 11:7, 12:7, 13:8, 14:8,
        15:9, 16:9, 17:10, 18:10, 19:11, 20:11, 21:12, 22:12,
    }
    return hour_map.get(hour, 12)


def qigua_spacetime(year, month, day, hour=21):
    """时空起卦(备用)"""
    hz = get_hour_zhi(hour)
    up_val = (year + month + day) % 8
    up = up_val if up_val != 0 else 8
    lo_val = (year + month + day + hz) % 8
    lo = lo_val if lo_val != 0 else 8
    dong_val = (year + month + day + hz) % 6
    dong = dong_val if dong_val != 0 else 6
    u_bg, l_bg = BAGUA[up], BAGUA[lo]
    hex_name = HEX_NAMES.get((u_bg, l_bg), f'{u_bg}{l_bg}')
    return {'upper': u_bg, 'lower': l_bg, 'hexagram': hex_name, 'dong_yao': dong}


def qigua_from_numbers(numbers):
    """
    从号码起卦 —— 核心创新！
    将7个号码(前5后2)映射到八卦
    前3号 → 上卦, 后4号(前2+后2) → 下卦
    """
    sorted_nums = sorted(numbers)
    # 上卦: 前3个号码的五行值之和 mod 8
    up_sum = 0
    for n in sorted_nums[:3]:
        w = WX_F_REV.get(n, '土')
        up_sum += {'金':1,'木':2,'水':3,'火':4,'土':5}.get(w, 3)
    up_val = up_sum % 8
    up = up_val if up_val != 0 else 8
    
    # 下卦: 后4个号码的五行值之和 mod 8
    lo_sum = 0
    for n in sorted_nums[3:]:
        w = WX_F_REV.get(n, '土')
        lo_sum += {'金':1,'木':2,'水':3,'火':4,'土':5}.get(w, 3)
    lo_val = lo_sum % 8
    lo = lo_val if lo_val != 0 else 8
    
    # 动爻: 所有号码之和 mod 6
    total = sum(sorted_nums)
    dong = total % 6
    dong = dong if dong != 0 else 6
    
    u_bg, l_bg = BAGUA[up], BAGUA[lo]
    hex_name = HEX_NAMES.get((u_bg, l_bg), f'{u_bg}{l_bg}')
    return {'upper': u_bg, 'lower': l_bg, 'hexagram': hex_name, 'dong_yao': dong}


def get_changing_hexagram(gua):
    """从本卦得变卦"""
    upper = gua['upper']
    lower = gua['lower']
    dong = gua['dong_yao']
    # 八卦的二进制映射(1=阳,0=阴)
    bagua_bin = {'乾':7,'兑':6,'离':5,'震':4,'巽':3,'坎':2,'艮':1,'坤':0}
    bin_rev = {7:'乾',6:'兑',5:'离',4:'震',3:'巽',2:'坎',1:'艮',0:'坤'}
    
    u_bin = bagua_bin[upper]
    l_bin = bagua_bin[lower]
    
    # 上卦3爻(6-4), 下卦3爻(3-1)
    # 动爻位置: 1-3为下卦, 4-6为上卦
    if dong <= 3:
        # 下卦的某爻变动
        mask = 1 << (dong - 1)
        l_bin ^= mask
    else:
        # 上卦的某爻变动
        mask = 1 << (dong - 4)
        u_bin ^= mask
    
    new_upper = bin_rev[u_bin]
    new_lower = bin_rev[l_bin]
    new_name = HEX_NAMES.get((new_upper, new_lower), f'{new_upper}{new_lower}')
    return {'upper': new_upper, 'lower': new_lower, 'hexagram': new_name}


def get_liuqin(gong_wx, yao_wx):
    if not gong_wx or not yao_wx: return '无关'
    if gong_wx == yao_wx: return '兄弟'
    if WX_SHENG.get(yao_wx) == gong_wx: return '父母'
    if WX_SHENG.get(gong_wx) == yao_wx: return '子孙'
    if WX_KE.get(yao_wx) == gong_wx: return '官鬼'
    if WX_KE.get(gong_wx) == yao_wx: return '妻财'
    return '无关'


def get_shi_ying(upper, lower, dong):
    if upper == lower: return 6, 3
    return dong, SHI_YING_MAP[dong]


def get_wuxing_relation(wx1, wx2):
    """返回两个五行之间的关系: 生/克/比和"""
    if wx1 == wx2: return '比和'
    if WX_SHENG.get(wx1) == wx2: return '生'
    if WX_KE.get(wx1) == wx2: return '克'
    if WX_SHENG.get(wx2) == wx1: return '被生'
    if WX_KE.get(wx2) == wx1: return '被克'
    return '无关'


# ============================
# V164 主模型
# ============================

class DltV164:
    """V164 — 变卦链式·后区联动·12独立策略"""

    def __init__(self):
        self.draws = []

    def load(self, draws):
        self.draws = list(draws)

    def analyze_hexagram_chain(self, prev_draw):
        """
        从上一期号码起卦, 形成卦象链
        prev_draw: (period, date, front, back) 或 None
        """
        if prev_draw is None:
            return None
        _, _, front, back = prev_draw
        all_nums = sorted(front + back)
        body_gua = qigua_from_numbers(all_nums)
        changing_gua = get_changing_hexagram(body_gua)
        
        body_wx = BAGUA_WX[body_gua['upper']]  # 上卦为体卦五行
        use_wx = BAGUA_WX[changing_gua['upper']]  # 变卦上卦为用卦五行
        
        body_use_rel = get_wuxing_relation(body_wx, use_wx)
        
        return {
            'body_gua': body_gua,
            'changing_gua': changing_gua,
            'body_wx': body_wx,
            'use_wx': use_wx,
            'body_use_rel': body_use_rel,
            'prev_front': front,
            'prev_back': back,
        }

    def score_by_chain(self, hex_chain, month):
        """
        用卦象链评分全部35个前区号码
        """
        if hex_chain is None:
            return []
        
        body_gua = hex_chain['body_gua']
        changing_gua = hex_chain['changing_gua']
        body_wx = hex_chain['body_wx']
        use_wx = hex_chain['use_wx']
        rel = hex_chain['body_use_rel']
        prev_front = hex_chain['prev_front']
        prev_back = hex_chain['prev_back']
        
        month_wx = MONTH_WX_STATE.get(month, {})
        
        # 确定体用生克权重
        rel_weights = {'比和': 1.0, '生': 0.8, '被生': 0.6, '克': 0.4, '被克': 0.2, '无关': 0.0}
        
        scored = []
        for n in range(1, 36):
            n_wx = WX_F_REV.get(n, '')
            score = 0.0
            
            # 1. 体用生克基础分
            score += rel_weights.get(rel, 0) * 3.0
            
            # 2. 与体卦五行的关系
            body_rel = get_wuxing_relation(body_wx, n_wx)
            body_rel_scores = {'比和': 3.0, '生': 2.0, '被生': 1.5, '克': 1.0, '被克': 0.5, '无关': 0.0}
            score += body_rel_scores.get(body_rel, 0)
            
            # 3. 与用卦五行的关系
            use_rel = get_wuxing_relation(use_wx, n_wx)
            score += body_rel_scores.get(use_rel, 0) * 0.8
            
            # 4. 与上一期号码的关联
            if n in prev_front:
                score += 1.5  # 上期前区号码
            if n in prev_back:
                score += 2.0  # 上期后区号码(重复可能)
            
            # 5. 月令旺衰
            state = month_wx.get(n_wx, '休')
            score += WX_STATE_VAL.get(state, 0) * 5.0
            
            # 6. 历史频率
            scored.append((score, n, n_wx))
        
        scored.sort(key=lambda x: -x[0])
        return scored

    def predict_back_by_chain(self, hex_chain, month, window):
        """
        用卦象链预测后区
        """
        if hex_chain is None:
            return self._predict_back_stats(window, month)
        
        changing_gua = hex_chain['changing_gua']
        use_wx = hex_chain['use_wx']
        body_wx = hex_chain['body_wx']
        rel = hex_chain['body_use_rel']
        prev_back = hex_chain['prev_back']
        
        month_wx = MONTH_WX_STATE.get(month, {})
        
        scored = []
        for bp in ALL_BACK_PAIRS:
            b1, b2 = bp
            w1, w2 = WX_B_REV.get(b1, ''), WX_B_REV.get(b2, '')
            score = 0
            
            # 1. 体用生克关系
            body_rel1 = get_wuxing_relation(body_wx, w1)
            body_rel2 = get_wuxing_relation(body_wx, w2)
            use_rel1 = get_wuxing_relation(use_wx, w1)
            use_rel2 = get_wuxing_relation(use_wx, w2)
            
            body_scores = {'比和': 10, '生': 8, '被生': 6, '克': 4, '被克': 2, '无关': 0}
            score += body_scores.get(body_rel1, 0)
            score += body_scores.get(body_rel2, 0)
            score += body_scores.get(use_rel1, 0) * 0.7
            score += body_scores.get(use_rel2, 0) * 0.7
            
            # 2. 月令旺衰
            score += WX_STATE_VAL.get(month_wx.get(w1, '休'), 0) * 10
            score += WX_STATE_VAL.get(month_wx.get(w2, '休'), 0) * 10
            
            # 3. 历史频率
            freq = sum(1 for _, _, _, back in window[-30:] if b1 in back or b2 in back)
            score += freq * 0.5
            
            # 4. 上期后区延续
            if b1 in prev_back: score += 5
            if b2 in prev_back: score += 5
            
            scored.append((score, list(bp)))
        
        scored.sort(key=lambda x: -x[0])
        return [bp for _, bp in scored[:12]]

    def _predict_back_stats(self, window, month):
        """纯统计后区预测(备用)"""
        month_wx = MONTH_WX_STATE.get(month, {})
        scored = []
        for bp in ALL_BACK_PAIRS:
            b1, b2 = bp
            w1, w2 = WX_B_REV.get(b1, ''), WX_B_REV.get(b2, '')
            score = 0
            score += WX_STATE_VAL.get(month_wx.get(w1, '休'), 0) * 10
            score += WX_STATE_VAL.get(month_wx.get(w2, '休'), 0) * 10
            freq = sum(1 for _, _, _, back in window[-30:] if b1 in back or b2 in back)
            score += freq * 0.5
            scored.append((score, list(bp)))
        scored.sort(key=lambda x: -x[0])
        return [bp for _, bp in scored[:12]]

    def pick_from_scored(self, scored, exclude=set(), n_pick=1):
        """从评分列表中选前N个"""
        result = []
        for s, n, w in scored:
            if n not in exclude:
                result.append(n)
                exclude.add(n)
                if len(result) >= n_pick:
                    break
        return result

    def pick_from_wx(self, wx, scored, exclude=set(), n_pick=1):
        """从指定五行中选评分最高的"""
        candidates = [n for s, n, w in scored if w == wx and n not in exclude]
        cand_scores = {n: s for s, n, w in scored if n in candidates}
        candidates.sort(key=lambda x: -cand_scores.get(x, 0))
        result = []
        for n in candidates:
            if n not in exclude:
                result.append(n)
                exclude.add(n)
                if len(result) >= n_pick: break
        return result

    # ==================================================================
    # 策略A: 变卦链·体用生克 (3注)
    # ==================================================================

    def strategy_a(self, hex_chain, scored, back_pool, month):
        """策略A: 体用生克主导 → 3注"""
        tickets = []
        used = set()
        
        for idx in range(3):
            exclude = set()
            front = []
            
            # 体卦五行为核心
            if hex_chain:
                body_wx = hex_chain['body_wx']
                use_wx = hex_chain['use_wx']
                # 核心: 体卦比和 + 用卦比和
                candidates = [n for s, n, w in scored if w == body_wx and n not in exclude]
                if candidates:
                    chosen = [n for s, n, w in scored if w == body_wx][:2]
                    for n in chosen:
                        if n not in exclude:
                            front.append(n); exclude.add(n)
                
                # 用卦
                candidates2 = [n for s, n, w in scored if w == use_wx and n not in exclude]
                if candidates2:
                    chosen2 = candidates2[:1]
                    for n in chosen2:
                        if n not in exclude:
                            front.append(n); exclude.add(n)
            
            # 补足到5个
            remaining = 5 - len(front)
            if remaining > 0:
                if idx == 0:
                    # 从旺相五行中选
                    month_wx = MONTH_WX_STATE.get(month, {})
                    wang_wxs = [wx for wx, st in month_wx.items() if st in ('旺', '相')]
                    for wx in wang_wxs:
                        picked = self.pick_from_wx(wx, scored, exclude, 1)
                        if picked: front.extend(picked)
                        if len(front) >= 5: break
                elif idx == 1:
                    # 从生体卦的五行中选
                    if hex_chain:
                        sheng_body = [wx for wx in ALL_WX if WX_SHENG.get(wx) == hex_chain['body_wx']]
                        for wx in sheng_body:
                            picked = self.pick_from_wx(wx, scored, exclude, 1)
                            if picked: front.extend(picked)
                            if len(front) >= 5: break
                else:
                    # 从克体卦的五行中选(反者道之动)
                    if hex_chain:
                        ke_body = [wx for wx in ALL_WX if WX_KE.get(wx) == hex_chain['body_wx']]
                        for wx in ke_body:
                            picked = self.pick_from_wx(wx, scored, exclude, 1)
                            if picked: front.extend(picked)
                            if len(front) >= 5: break
            
            # 补足
            while len(front) < 5:
                for s, n, w in scored:
                    if n not in exclude:
                        front.append(n); exclude.add(n)
                        if len(front) >= 5: break
            
            front = sorted(front[:5])
            back = back_pool[idx % len(back_pool)]
            key = (tuple(front), tuple(back))
            if key not in used:
                used.add(key)
                tickets.append({'front': front, 'back': back, 'strategy': f'V164-A{idx+1}'})
        
        return tickets

    # ==================================================================
    # 策略B: 后区驱动·历史共现 (3注)
    # ==================================================================

    def _build_cooccurrence(self, window):
        """构建后区与前区的历史共现矩阵"""
        co = {}
        for _, _, front, back in window:
            bp = tuple(sorted(back))
            if bp not in co:
                co[bp] = Counter()
            for n in front:
                co[bp][n] += 1
        return co

    def strategy_b(self, hex_chain, scored, back_pool, window, month):
        """策略B: 后区驱动 → 3注"""
        co = self._build_cooccurrence(window[-50:])  # 最近50期
        
        tickets = []
        used = set()
        
        for idx in range(3):
            # 选择后区
            if idx == 0:
                bp = back_pool[3 % len(back_pool)]
            elif idx == 1:
                bp = back_pool[4 % len(back_pool)]
            else:
                bp = back_pool[5 % len(back_pool)]
            
            # 从共现矩阵中选前区
            bp_key = tuple(bp)
            bp_co = co.get(bp_key, Counter())
            
            if bp_co:
                # 按共现频率排序
                co_ranked = [n for n, _ in bp_co.most_common(35)]
                front = []
                for n in co_ranked:
                    if n not in front:
                        front.append(n)
                        if len(front) >= 5: break
            else:
                # 没有历史共现数据, 用评分
                front = [n for s, n, w in scored[:5]]
            
            if len(front) < 5:
                for s, n, w in scored:
                    if n not in front:
                        front.append(n)
                        if len(front) >= 5: break
            
            front = sorted(front[:5])
            key = (tuple(front), tuple(bp))
            if key not in used:
                used.add(key)
                tickets.append({'front': front, 'back': bp, 'strategy': f'V164-B{idx+1}'})
        
        return tickets

    # ==================================================================
    # 策略C: 五行中和·能量平衡 (3注)
    # ==================================================================

    def strategy_c(self, hex_chain, scored, back_pool, window, month):
        """策略C: 五行能量平衡 → 3注"""
        tickets = []
        used = set()
        
        month_wx = MONTH_WX_STATE.get(month, {})
        
        # 分析五行分布
        wx_freq = Counter()
        for _, _, f, _ in window[-20:]:
            for n in f:
                w = WX_F_REV.get(n, '')
                if w: wx_freq[w] += 1
        total = sum(wx_freq.values()) or 1
        wx_ratio = {w: wx_freq.get(w, 0) / total for w in ALL_WX}
        
        for idx in range(3):
            exclude = set()
            front = []
            
            # 五行配额: 5 = 每行至少1, 最多2
            # 优先选旺相且比例低的五行
            wx_priority = []
            for wx in ALL_WX:
                state = month_wx.get(wx, '休')
                state_val = WX_STATE_VAL.get(state, 0)
                ratio = wx_ratio.get(wx, 0.2)
                # 优先级 = 旺相值 - 历史比例(避免过热)
                priority = state_val - ratio * 0.3
                wx_priority.append((priority, wx))
            wx_priority.sort(key=lambda x: -x[0])
            
            # 从不同五行中选号
            if idx == 0:
                target_wxs = [wx_priority[0][1], wx_priority[1][1], wx_priority[2][1], wx_priority[0][1], wx_priority[3][1]]
            elif idx == 1:
                target_wxs = [wx_priority[1][1], wx_priority[2][1], wx_priority[3][1], wx_priority[0][1], wx_priority[4][1] if len(wx_priority) > 4 else wx_priority[0][1]]
            else:
                target_wxs = [wx_priority[2][1], wx_priority[3][1], wx_priority[0][1], wx_priority[1][1], wx_priority[4][1] if len(wx_priority) > 4 else wx_priority[0][1]]
            
            for wx in target_wxs:
                picked = self.pick_from_wx(wx, scored, exclude, 1)
                if picked: front.extend(picked)
                if len(front) >= 5: break
            
            # 补足
            while len(front) < 5:
                for s, n, w in scored:
                    if n not in exclude:
                        front.append(n); exclude.add(n)
                        if len(front) >= 5: break
            
            front = sorted(front[:5])
            back = back_pool[(6 + idx) % len(back_pool)]
            key = (tuple(front), tuple(back))
            if key not in used:
                used.add(key)
                tickets.append({'front': front, 'back': back, 'strategy': f'V164-C{idx+1}'})
        
        return tickets

    # ==================================================================
    # 策略D: 混合驱动·综合评分 (3注)
    # ==================================================================

    def strategy_d(self, hex_chain, scored, back_pool, window, month):
        """策略D: 全信号融合 → 3注"""
        tickets = []
        used = set()
        
        month_wx = MONTH_WX_STATE.get(month, {})
        
        # 遗漏值
        n = len(window)
        miss = [n] * 35
        for i, (_, _, f, _) in enumerate(reversed(window)):
            for x in f: miss[x-1] = min(miss[x-1], i)
        miss_scores = {}
        for i in range(35):
            mv = miss[i]
            ms = 7.0 if mv <= 3 else 5.0 if mv <= 8 else 3.0 if mv <= 15 else 1.5 if mv <= 25 else 0.5
            miss_scores[i+1] = ms
        
        # 热号分数
        hot = [0.0] * 35
        for i, (_, _, f, _) in enumerate(reversed(window)):
            w = 1.0 - i / max(n, 1)
            for x in f: hot[x-1] += w * 2
        
        # 综合评分
        combined = []
        for s, num, wx in scored:
            cs = s * 1.5  # 卦象链评分(权重1.5)
            cs += miss_scores.get(num, 0) * 0.5  # 遗漏(权重0.5)
            cs += hot[num-1] * 0.3  # 热号(权重0.3)
            state = month_wx.get(wx, '休')
            cs += WX_STATE_VAL.get(state, 0) * 3.0
            combined.append((cs, num, wx))
        combined.sort(key=lambda x: -x[0])
        
        for idx in range(3):
            exclude = set()
            front = []
            
            # 从综合评分前15中选, 但保证五行多样性
            top15 = combined[:15]
            target_wxs = []
            for cs, num, wx in top15:
                if wx not in target_wxs:
                    target_wxs.append(wx)
            
            if idx == 0:
                order = [0, 1, 2, 3, 4]
            elif idx == 1:
                order = [1, 2, 3, 4, 0]
            else:
                order = [2, 3, 4, 0, 1]
            
            for oi in order:
                if oi < len(target_wxs):
                    picked = self.pick_from_wx(target_wxs[oi], combined, exclude, 1)
                    if picked: front.extend(picked)
                if len(front) >= 5: break
            
            # 补足
            while len(front) < 5:
                for cs, num, wx in combined:
                    if num not in exclude:
                        front.append(num); exclude.add(num)
                        if len(front) >= 5: break
            
            front = sorted(front[:5])
            back = back_pool[(9 + idx) % len(back_pool)]
            key = (tuple(front), tuple(back))
            if key not in used:
                used.add(key)
                tickets.append({'front': front, 'back': back, 'strategy': f'V164-D{idx+1}'})
        
        return tickets

    # ==================================================================
    # 主预测
    # ==================================================================

    def predict(self, window, date, period, **kw):
        month = date[1]
        
        # 获取上一期号码起卦(卦象链)
        prev_draw = window[-1] if len(window) >= 1 else None
        hex_chain = self.analyze_hexagram_chain(prev_draw)
        
        # 用卦象链评分
        scored = self.score_by_chain(hex_chain, month)
        if not scored:
            # 备用: 时空起卦
            scored = []
            for n in range(1, 36):
                n_wx = WX_F_REV.get(n, '')
                month_wx = MONTH_WX_STATE.get(month, {})
                state = month_wx.get(n_wx, '休')
                score = WX_STATE_VAL.get(state, 0) * 5.0
                scored.append((score, n, n_wx))
            scored.sort(key=lambda x: -x[0])
        
        # 后区预测
        back_pool = self.predict_back_by_chain(hex_chain, month, window)
        
        # 4个策略各3注 = 12注
        tickets_a = self.strategy_a(hex_chain, scored, back_pool, month)
        tickets_b = self.strategy_b(hex_chain, scored, back_pool, window, month)
        tickets_c = self.strategy_c(hex_chain, scored, back_pool, window, month)
        tickets_d = self.strategy_d(hex_chain, scored, back_pool, window, month)
        
        tickets = tickets_a + tickets_b + tickets_c + tickets_d
        
        hex_name = hex_chain['body_gua']['hexagram'] if hex_chain else '无卦'
        
        return {
            'period': period, 'date': list(date), 'model': 'V164',
            'hexagram': hex_name,
            'changing_hexagram': hex_chain['changing_gua']['hexagram'] if hex_chain else '',
            'body_use_rel': hex_chain['body_use_rel'] if hex_chain else '',
            'tickets': tickets[:12],
        }

    # ==================================================================
    # 回测
    # ==================================================================

    def backtest(self):
        ws = 25
        n = len(self.draws)
        tfh = tbh = tt = 0
        pc = Counter()
        all_r = []
        front3plus_total = 0; front4plus_total = 0; back2_total = 0; front3plus_back2 = 0

        for i in range(ws, n):
            w = self.draws[:i]
            t = self.draws[i]
            per, date, af, ab = t
            sys.stdout.write(f"  {per}...")
            sys.stdout.flush()
            
            # 验证卦象链
            prev_draw = w[-1] if len(w) >= 1 else None
            hex_chain = self.analyze_hexagram_chain(prev_draw)
            
            try:
                pred = self.predict(w, date, per)
            except Exception as e:
                print(f"  {per} 错误: {e}")
                import traceback; traceback.print_exc()
                continue

            bf = bb = bpl = 0; bpr = '无奖'
            period_has_3plus = False; period_has_back2 = False
            tr = []

            for ticket in pred['tickets']:
                pf = ticket['front']; pb = ticket['back']
                fm = sorted(set(pf) & set(af)); bm = sorted(set(pb) & set(ab))
                nf = len(fm); nb = len(bm)
                tt += 1; tfh += nf; tbh += nb
                if nf > bf: bf = nf
                if nb > bb: bb = nb
                if nf >= 3: period_has_3plus = True; front3plus_total += 1
                if nb == 2: period_has_back2 = True; back2_total += 1
                if nf >= 4: front4plus_total += 1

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
                tr.append({
                    'front_pred': pf, 'back_pred': pb,
                    'front_hit': list(fm), 'back_hit': list(bm),
                    'front_hit_n': nf, 'back_hit_n': nb,
                    'prize_level': pl, 'prize_name': pn,
                    'strategy': ticket.get('strategy', ''),
                })

            if bpl > 0: pc[bpl] += 1
            if bf >= 3 and bb == 2: front3plus_back2 += 1

            all_r.append({
                'period': per, 'date': list(date),
                'actual_front': af, 'actual_back': ab,
                'best_hits': (bf, bb), 'best_prize': bpl, 'best_prize_name': bpr,
                'has_prize': bpl > 0, 'has_3plus': period_has_3plus,
                'has_back2': period_has_back2,
                'front_hits': sum(t['front_hit_n'] for t in tr),
                'back_hits': sum(t['back_hit_n'] for t in tr),
                'tickets': tr,
                'hexagram': pred.get('hexagram', ''),
                'changing_hexagram': pred.get('changing_hexagram', ''),
                'body_use_rel': pred.get('body_use_rel', ''),
            })

        n_periods = len(all_r)
        avg_f = tfh / max(tt, 1); avg_b = tbh / max(tt, 1)
        prize_counts = {}
        for level in range(1, 10): prize_counts[str(level)] = pc.get(level, 0)
        prize_counts['无奖'] = n_periods - sum(pc.values())
        front_hit_rate = {str(k): sum(1 for r in all_r if r['best_hits'][0] == k) for k in range(6)}
        back_hit_rate = {str(k): sum(1 for r in all_r if r['best_hits'][1] == k) for k in range(3)}

        summary = {
            'total_periods': n_periods, 'total_tickets': tt,
            'avg_front_hits_per_ticket': round(avg_f, 4),
            'avg_back_hits_per_ticket': round(avg_b, 4),
            'front_hit_period_distribution': front_hit_rate,
            'back_hit_period_distribution': back_hit_rate,
            'front3plus_tickets': front3plus_total,
            'front4plus_tickets': front4plus_total,
            'back2_tickets': back2_total,
            'front3plus_back2_periods': front3plus_back2,
            'prize_counts': prize_counts,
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

    p = DltV164()
    p.load(draws)

    print("\n" + "=" * 70)
    print("V164 回测开始")
    print("=" * 70)
    print("V164 = 变卦链式·后区联动·12独立策略")
    print("策略A(3注): 变卦链·体用生克")
    print("策略B(3注): 后区驱动·历史共现")
    print("策略C(3注): 五行中和·能量平衡")
    print("策略D(3注): 混合驱动·综合评分")
    print("=" * 70)

    r = p.backtest()

    with open('/workspace/batch_v164_results.json', 'w', encoding='utf-8') as f:
        json.dump(r, f, ensure_ascii=False, indent=2)

    s = r['summary']
    print("\n" + "=" * 70)
    print("V164 关键指标")
    print("=" * 70)
    print(f"回测期数: {s['total_periods']}")
    print(f"总注数: {s['total_tickets']}")
    print(f"平均前区命中/注: {s['avg_front_hits_per_ticket']}")
    print(f"平均后区命中/注: {s['avg_back_hits_per_ticket']}")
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
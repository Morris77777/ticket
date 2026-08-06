#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V155 — 六爻纳甲·六亲位码·五行配额模型
================================================

【核心变革 — 从国学根部突破前区4+】

V154的"三轨覆盖"本质上是三个统计模型拼凑：
  卦象全息 + 遗漏回补 + 热号聚焦
  三者之间没有易学内在联系，导致前区4+为0

V155的"一卦统摄"：
  所有号码从同一卦象的六爻纳甲体系推导
  六爻五行 → 号码五行匹配
  六亲权重 → 号码优先级
  动爻放大 → 能量聚焦
  世应聚焦 → 核心定位

【六爻纳甲评分体系】

每个前区号码(1-35)的评分 = 5个维度加权：

1. 五行匹配（权重3.0）
   - 号码五行 == 爻位五行 → 加分
   这是"爻即是位，位即是数"的核心

2. 六亲权重（权重2.0）
   - 妻财 > 官鬼 > 父母 > 子孙 > 兄弟
   六亲关系决定每爻的能量属性

3. 动爻放大（权重3.0）
   - 动爻位置号码额外加分
   动爻是卦象变化的枢纽，能量最大

4. 世应聚焦（权重2.0/1.5）
   - 世爻：代表"我"(权重2.0)
   - 应爻：代表"对方"(权重1.5)
   世应是一卦的核心定位

5. 月令旺衰（权重5.0）
   - 旺+0.30, 相+0.15, 休0, 囚-0.10, 死-0.20
   月令决定五行能量的季节状态

【五注五策】

  注1 — 六爻均衡：纯六爻评分Top 5
  注2 — 妻财主导：妻财权重×2
  注3 — 官鬼主导：官鬼权重×2
  注4 — 动世聚焦：动爻+世应权重×2
  注5 — 五行配额：确保五行>=3种，避免偏枯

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
    """时空起卦"""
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


def get_liuqin(gong_wx, yao_wx):
    """六亲关系判定"""
    if not gong_wx or not yao_wx: return '无关'
    if gong_wx == yao_wx: return '兄弟'
    if WX_SHENG.get(yao_wx) == gong_wx: return '父母'
    if WX_SHENG.get(gong_wx) == yao_wx: return '子孙'
    if WX_KE.get(yao_wx) == gong_wx: return '官鬼'
    if WX_KE.get(gong_wx) == yao_wx: return '妻财'
    return '无关'


def get_shi_ying(upper_bg, lower_bg, dong_yao):
    """世应定位"""
    if upper_bg == lower_bg:
        return 6, 3  # 八纯卦
    return dong_yao, SHI_YING_MAP[dong_yao]


# ============================
# V155 主模型
# ============================

class DltV155:
    """V155 — 六爻纳甲·六亲位码·五行配额模型"""

    def __init__(self):
        self.draws = []

    def load(self, draws):
        self.draws = list(draws)

    # ==================================================================
    # 模块一：六爻纳甲评分系统
    # ==================================================================

    def score_front_by_liuqin(self, window, date, liuqin_mult=None):
        """
        六爻纳甲评分：对所有35个前区号码进行六爻纳甲评分
        
        参数：
          liuqin_mult: 六亲权重倍率，如{'妻财': 2.0}表示妻财权重×2
        
        返回：
          (scored_list, gua_info, liuqin_yao, shi, ying)
        """
        year, month, day = date
        gua = qigua_spacetime(year, month, day)
        
        u_wx = BAGUA_WX[gua['upper']]
        l_wx = BAGUA_WX[gua['lower']]
        
        # 六爻五行
        yao_wxs = {1: l_wx, 2: l_wx, 3: u_wx, 4: u_wx, 5: u_wx, 6: u_wx}
        
        # 六亲
        gong_wx = BAGUA_WX[gua['upper']]
        liuqin_yao = {}
        for i in range(1, 7):
            liuqin_yao[i] = get_liuqin(gong_wx, yao_wxs[i])
        
        # 世应
        shi, ying = get_shi_ying(gua['upper'], gua['lower'], gua['dong_yao'])
        
        # 六亲基础权重
        lq_base = {'妻财': 1.0, '官鬼': 0.8, '父母': 0.6, '子孙': 0.5, '兄弟': 0.3, '无关': 0.0}
        
        # 应用六亲倍率
        lq_weight = dict(lq_base)
        if liuqin_mult:
            for k, v in liuqin_mult.items():
                if k in lq_weight:
                    lq_weight[k] = lq_base[k] * v
        
        # 月令旺衰
        month_wx = MONTH_WX_STATE.get(month, {})
        
        # 爻位范围映射
        yao_ranges = {
            1: range(1, 7), 2: range(7, 13), 3: range(13, 19),
            4: range(19, 25), 5: range(25, 30), 6: range(30, 36),
        }
        
        # 对每个号码评分
        scored = []
        for n in range(1, 36):
            n_wx = WX_F_REV.get(n, '')
            
            # 号码属于哪个爻位
            yao_pos = None
            for y, r in yao_ranges.items():
                if n in r:
                    yao_pos = y
                    break
            if yao_pos is None:
                continue
            
            y_wx = yao_wxs[yao_pos]
            lq = liuqin_yao[yao_pos]
            
            score = 0.0
            detail = {}
            
            # 1. 五行匹配（权重3.0）
            wx_match = 1.0 if n_wx == y_wx else 0.0
            wx_score = wx_match * 3.0
            score += wx_score
            detail['wx_match'] = wx_score
            
            # 2. 六亲权重（基础2.0）
            lq_score = lq_weight.get(lq, 0) * 2.0
            score += lq_score
            detail['liuqin'] = lq_score
            
            # 3. 动爻放大（权重3.0）
            dong_score = 3.0 if yao_pos == gua['dong_yao'] else 0.0
            score += dong_score
            detail['dong_yao'] = dong_score
            
            # 4. 世应聚焦（世爻2.0, 应爻1.5）
            sy_score = 0.0
            if yao_pos == shi: sy_score = 2.0
            elif yao_pos == ying: sy_score = 1.5
            score += sy_score
            detail['shi_ying'] = sy_score
            
            # 5. 月令旺衰（权重5.0）
            state = month_wx.get(n_wx, '休')
            state_val = WX_STATE_VAL.get(state, 0)
            month_score = state_val * 5.0
            score += month_score
            detail['month'] = month_score
            
            # 6. 历史频率微调（权重0.2，仅作为辅助）
            freq = sum(1 for _, _, f, _ in window[-20:] if n in f)
            hist_score = freq * 0.2
            score += hist_score
            detail['history'] = hist_score
            
            scored.append({
                'number': n,
                'wx': n_wx,
                'yao_pos': yao_pos,
                'liuqin': lq,
                'score': round(score, 4),
                'detail': detail,
            })
        
        # 按评分排序
        scored.sort(key=lambda x: -x['score'])
        
        return scored, gua, liuqin_yao, shi, ying

    # ==================================================================
    # 模块二：五行配额检查
    # ==================================================================

    def check_wx_quota(self, front_numbers):
        """检查五行配额：至少3种不同五行"""
        wxs = set()
        for n in front_numbers:
            wx = WX_F_REV.get(n, '')
            if wx:
                wxs.add(wx)
        return len(wxs) >= 3, list(wxs)

    def optimize_wx_quota(self, front_numbers, all_scored):
        """优化五行配额：如果五行不足3种，替换号码"""
        if len(front_numbers) < 5:
            return front_numbers
        
        ok, wxs = self.check_wx_quota(front_numbers)
        if ok:
            return front_numbers
        
        # 找出缺少的五行
        missing_wx = [w for w in ALL_WX if w not in wxs]
        
        # 从scored列表中找对应五行的号码替换
        result = list(front_numbers)
        for i in range(len(result)):
            n = result[i]
            n_wx = WX_F_REV.get(n, '')
            if n_wx in missing_wx:
                continue  # 已经是缺少的五行，保留
            if n_wx and len(set(WX_F_REV.get(x, '') for x in result if x != n)) >= 3:
                continue  # 去掉这个也不影响配额
            
            # 找缺少的五行中评分最高的号码
            for item in all_scored:
                cand = item['number']
                cand_wx = item.get('wx', '')
                if cand_wx in missing_wx and cand not in result:
                    result[i] = cand
                    wxs.add(cand_wx)
                    if cand_wx in missing_wx:
                        missing_wx.remove(cand_wx)
                    break
        
        return result

    # ==================================================================
    # 模块三：五注生成
    # ==================================================================

    def generate_tickets(self, window, date, gua, liuqin_yao, shi, ying):
        """生成5注，每注不同六亲策略"""
        month = date[1]
        
        # 基础评分（均衡六亲）
        base_scored, _, _, _, _ = self.score_front_by_liuqin(window, date)
        base_top = [item['number'] for item in base_scored]
        
        # 妻财主导
        cai_scored, _, _, _, _ = self.score_front_by_liuqin(window, date, {'妻财': 2.0})
        cai_top = [item['number'] for item in cai_scored]
        
        # 官鬼主导
        guan_scored, _, _, _, _ = self.score_front_by_liuqin(window, date, {'官鬼': 2.0})
        guan_top = [item['number'] for item in guan_scored]
        
        # 动世聚焦
        dong_scored, _, _, _, _ = self.score_front_by_liuqin(window, date, {'妻财': 1.5, '官鬼': 1.5})
        dong_top = [item['number'] for item in dong_scored]
        
        # 后区
        back_pool = self.predict_back(window, gua, month)
        
        # 5注策略
        strategies = [
            ('六爻均衡', base_scored, base_top),
            ('妻财主导', cai_scored, cai_top),
            ('官鬼主导', guan_scored, guan_top),
            ('动世聚焦', dong_scored, dong_top),
            ('五行配额', base_scored, base_top),  # 用均衡评分但做配额优化
        ]
        
        tickets = []
        used_combos = set()
        
        for idx, (name, scored, top) in enumerate(strategies):
            front = []
            
            # 从Top 35中选5个，确保不重复
            for n in top:
                if n not in front:
                    front.append(n)
                    if len(front) >= 5:
                        break
            
            # 补齐
            if len(front) < 5:
                for n in range(1, 36):
                    if n not in front:
                        front.append(n)
                        if len(front) >= 5:
                            break
            
            # 第5注做五行配额优化
            if idx == 4:
                front = self.optimize_wx_quota(front, scored)
            
            front = sorted(front[:5])
            
            # 后区
            back = back_pool[idx % len(back_pool)]
            
            key = (tuple(front), tuple(back))
            if key not in used_combos:
                used_combos.add(key)
                tickets.append({
                    'front': front,
                    'back': back,
                    'strategy': f'V155-{name}',
                    'hexagram': gua['hexagram'],
                    'hex_upper': gua['upper'],
                    'hex_lower': gua['lower'],
                    'dong_yao': gua['dong_yao'],
                    'shi_yao': shi,
                    'ying_yao': ying,
                })
        
        return tickets, gua['hexagram']

    # ==================================================================
    # 模块四：五行后区
    # ==================================================================

    def predict_back(self, window, gua, month):
        """五行后区评分，返回Top 10"""
        n = len(window)
        month_wx = MONTH_WX_STATE.get(month, {})
        gong_wx = BAGUA_WX.get(gua['upper'], '')
        gong_ke = WX_KE.get(gong_wx, '')
        gong_sheng = WX_SHENG.get(gong_wx, '')

        wx_b_freq = Counter()
        for _, _, _, back in window:
            for b in back:
                wx_b_freq[WX_B_REV.get(b, '')] += 1

        wx_power = {}
        for wx in ALL_WX:
            state = month_wx.get(wx, '休')
            base = WX_STATE_VAL.get(state, 0)
            wx_power[wx] = base + (wx_b_freq.get(wx, 0) / max(n, 1)) * 0.5

        scored = []
        for bp in ALL_BACK_PAIRS:
            b1, b2 = bp
            w1 = WX_B_REV.get(b1, '')
            w2 = WX_B_REV.get(b2, '')
            score = 0
            if w1 == gong_ke: score += 10
            if w2 == gong_ke: score += 10
            if w1 == gong_sheng: score += 5
            if w2 == gong_sheng: score += 5
            score += wx_power.get(w1, 0) * 5
            score += wx_power.get(w2, 0) * 5
            if month_wx.get(w1, '休') in ('旺', '相'): score += 3
            if month_wx.get(w2, '休') in ('旺', '相'): score += 3
            scored.append((score, list(bp)))

        scored.sort(key=lambda x: -x[0])
        back_pool = []
        used = set()
        for score, bp in scored:
            key = tuple(bp)
            if key not in used:
                used.add(key)
                back_pool.append(bp)
                if len(back_pool) >= 10:
                    break
        return back_pool

    # ==================================================================
    # 模块五：主预测
    # ==================================================================

    def predict(self, window, date, period, **kw):
        year, month, day = date
        
        # 六爻纳甲评分
        base_scored, gua, liuqin_yao, shi, ying = self.score_front_by_liuqin(window, date)
        
        # 生成5注
        tickets, hex_name = self.generate_tickets(window, date, gua, liuqin_yao, shi, ying)
        
        return {
            'period': period, 'date': list(date), 'model': 'V155',
            'hexagram': hex_name, 'tickets': tickets,
            'liuqin_yao': liuqin_yao,
            'shi_yao': shi, 'ying_yao': ying,
            'dong_yao': gua['dong_yao'],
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
            try:
                pred = self.predict(w, date, per)
            except Exception as e:
                print(f"  {per} 错误: {e}")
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

    p = DltV155()
    p.load(draws)

    print("\n" + "=" * 70)
    print("V155 回测开始")
    print("=" * 70)
    print("V155 = 六爻纳甲·六亲位码·五行配额模型")
    print("注1: 六爻均衡 — 纯六爻评分Top 5")
    print("注2: 妻财主导 — 妻财权重×2")
    print("注3: 官鬼主导 — 官鬼权重×2")
    print("注4: 动世聚焦 — 动爻+世应权重×2")
    print("注5: 五行配额 — 确保五行>=3种")
    print("=" * 70)

    r = p.backtest()

    with open('/workspace/batch_v155_results.json', 'w', encoding='utf-8') as f:
        json.dump(r, f, ensure_ascii=False, indent=2)

    s = r['summary']
    print("\n" + "=" * 70)
    print("V155 关键指标")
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
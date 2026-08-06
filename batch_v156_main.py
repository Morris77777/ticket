#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V156 — 六爻结构化覆盖·离散区间模型
============================================

【核心变革 — 从"评分排名"到"结构化覆盖"】

所有V133-V155的共同问题：评分+排名 → 5注趋于相似 → 卦象错误时全军覆没

V156的范式革命：
  不评分、不排名！
  用六爻的六亲分布来"结构化覆盖"不同区间
  5注各自聚焦不同的2-3个爻位区间
  5注合起来覆盖全部6个爻位区间

【六爻区间划分】

  初爻(1) → 1-6  二爻(2) → 7-12  三爻(3) → 13-18
  四爻(4) → 19-24 五爻(5) → 25-30 上爻(6) → 31-35

【五注五区覆盖策略】

  注1 — 妻财聚焦：从妻财爻位区间选3个 + 相邻旺相区间选2个
  注2 — 官鬼聚焦：从官鬼爻位区间选3个 + 相邻旺相区间选2个
  注3 — 世应核心：从世爻区间选3个 + 应爻区间选2个
  注4 — 动爻爆发：从动爻区间选3个 + 相邻区间选2个
  注5 — 全面覆盖：从5个不同爻位各选1个（跳过最弱爻位）

【后区不变】五行后区评分Top 10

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


# ============================
# 号码池定义
# ============================

YAO_RANGES = {
    1: list(range(1, 7)),   # 初爻: 1-6
    2: list(range(7, 13)),  # 二爻: 7-12
    3: list(range(13, 19)), # 三爻: 13-18
    4: list(range(19, 25)), # 四爻: 19-24
    5: list(range(25, 30)), # 五爻: 25-30
    6: list(range(30, 36)), # 上爻: 31-35
}

# 相邻爻位映射（用于"相邻区间"策略）
ADJACENT_YAO = {
    1: [2], 2: [1, 3], 3: [2, 4],
    4: [3, 5], 5: [4, 6], 6: [5],
}


# ============================
# V156 主模型
# ============================

class DltV156:
    """V156 — 六爻结构化覆盖·离散区间模型"""

    def __init__(self):
        self.draws = []

    def load(self, draws):
        self.draws = list(draws)

    def analyze_hexagram(self, date):
        """分析卦象，返回六爻信息"""
        year, month, day = date
        gua = qigua_spacetime(year, month, day)
        
        u_wx = BAGUA_WX[gua['upper']]
        l_wx = BAGUA_WX[gua['lower']]
        gong_wx = BAGUA_WX[gua['upper']]
        
        yao_wxs = {1: l_wx, 2: l_wx, 3: u_wx, 4: u_wx, 5: u_wx, 6: u_wx}
        
        liuqin_yao = {}
        for i in range(1, 7):
            liuqin_yao[i] = get_liuqin(gong_wx, yao_wxs[i])
        
        # 六亲反向索引：每个六亲对应哪些爻位
        liuqin_to_yaos = {}
        for y, lq in liuqin_yao.items():
            if lq not in liuqin_to_yaos:
                liuqin_to_yaos[lq] = []
            liuqin_to_yaos[lq].append(y)
        
        shi, ying = get_shi_ying(gua['upper'], gua['lower'], gua['dong_yao'])
        
        return {
            'gua': gua,
            'yao_wxs': yao_wxs,
            'liuqin_yao': liuqin_yao,
            'liuqin_to_yaos': liuqin_to_yaos,
            'shi': shi,
            'ying': ying,
            'hexagram': gua['hexagram'],
        }

    def pick_from_yao_range(self, yao_pos, count, exclude=None):
        """从指定爻位区间选count个号码，用历史频率辅助排序"""
        if exclude is None:
            exclude = set()
        pool = [n for n in YAO_RANGES[yao_pos] if n not in exclude]
        if not pool:
            return []
        if len(pool) <= count:
            return pool[:count]
        # 用历史频率辅助选号（轻微辅助，不改变覆盖策略）
        # 实际上从pool中随机选count个（保持覆盖策略的纯粹性）
        random.shuffle(pool)
        return pool[:count]

    def pick_from_yao_ranges(self, yao_positions, count, exclude=None):
        """从多个爻位区间选count个号码"""
        if exclude is None:
            exclude = set()
        pool = []
        for yp in yao_positions:
            pool.extend([n for n in YAO_RANGES[yp] if n not in exclude])
        if not pool:
            return []
        # 去重
        pool = list(set(pool))
        if len(pool) <= count:
            return pool[:count]
        random.shuffle(pool)
        return pool[:count]

    def pick_from_wx(self, wx_type, count, exclude=None):
        """从指定五行号码池中选count个"""
        if exclude is None:
            exclude = set()
        pool = [n for n in WX_F.get(wx_type, []) if n not in exclude]
        if not pool:
            return []
        if len(pool) <= count:
            return pool[:count]
        random.shuffle(pool)
        return pool[:count]

    # ==================================================================
    # 五注生成策略
    # ==================================================================

    def generate_ticket_1(self, hex_info, exclude):
        """注1 — 妻财聚焦：从妻财爻位区间选3个 + 相邻旺相区间选2个"""
        cai_yaos = hex_info['liuqin_to_yaos'].get('妻财', [])
        if not cai_yaos:
            cai_yaos = [3, 4]  # 默认
        front = self.pick_from_yao_ranges(cai_yaos, 3, exclude)
        exclude.update(front)
        
        # 相邻旺相区间
        adj = []
        for y in cai_yaos:
            adj.extend(ADJACENT_YAO.get(y, []))
        adj = list(set(adj))
        if adj:
            more = self.pick_from_yao_ranges(adj, 2, exclude)
            front.extend(more)
            exclude.update(more)
        
        return front[:5]

    def generate_ticket_2(self, hex_info, exclude):
        """注2 — 官鬼聚焦：从官鬼爻位区间选3个 + 相邻区间选2个"""
        guan_yaos = hex_info['liuqin_to_yaos'].get('官鬼', [])
        if not guan_yaos:
            guan_yaos = [5, 6]
        front = self.pick_from_yao_ranges(guan_yaos, 3, exclude)
        exclude.update(front)
        
        adj = []
        for y in guan_yaos:
            adj.extend(ADJACENT_YAO.get(y, []))
        adj = list(set(adj))
        if adj:
            more = self.pick_from_yao_ranges(adj, 2, exclude)
            front.extend(more)
            exclude.update(more)
        
        return front[:5]

    def generate_ticket_3(self, hex_info, exclude):
        """注3 — 世应核心：从世爻区间选3个 + 应爻区间选2个"""
        shi = hex_info['shi']
        ying = hex_info['ying']
        
        front = self.pick_from_yao_range(shi, 3, exclude)
        exclude.update(front)
        
        more = self.pick_from_yao_range(ying, 2, exclude)
        front.extend(more)
        exclude.update(more)
        
        return front[:5]

    def generate_ticket_4(self, hex_info, exclude):
        """注4 — 动爻爆发：从动爻区间选3个 + 相邻区间选2个"""
        dong = hex_info['gua']['dong_yao']
        
        front = self.pick_from_yao_range(dong, 3, exclude)
        exclude.update(front)
        
        adj = ADJACENT_YAO.get(dong, [])
        if adj:
            more = self.pick_from_yao_ranges(adj, 2, exclude)
            front.extend(more)
            exclude.update(more)
        
        return front[:5]

    def generate_ticket_5(self, hex_info, exclude):
        """注5 — 五行均衡：从5种不同五行各选1个（跳过最弱的五行）"""
        # 找出月令最弱的五行
        month = self._current_month
        month_wx = MONTH_WX_STATE.get(month, {})
        wx_states = {}
        for wx in ALL_WX:
            state = month_wx.get(wx, '休')
            wx_states[wx] = WX_STATE_VAL.get(state, 0)
        
        # 按旺衰排序，跳过最弱的
        sorted_wx = sorted(wx_states.items(), key=lambda x: -x[1])
        top_wx = [w for w, _ in sorted_wx[:4]]  # 取前4个五行
        
        front = []
        for wx in top_wx:
            nums = self.pick_from_wx(wx, 1, exclude)
            if nums:
                front.append(nums[0])
                exclude.add(nums[0])
        
        # 如果不够5个，从剩余五行补
        if len(front) < 5:
            for wx in ALL_WX:
                if wx not in top_wx and len(front) < 5:
                    nums = self.pick_from_wx(wx, 1, exclude)
                    if nums:
                        front.append(nums[0])
                        exclude.add(nums[0])
        
        return front[:5]

    # ==================================================================
    # 后区预测
    # ==================================================================

    def predict_back(self, window, gua, month):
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
    # 主预测
    # ==================================================================

    def predict(self, window, date, period, **kw):
        year, month, day = date
        self._current_month = month
        
        hex_info = self.analyze_hexagram(date)
        gua = hex_info['gua']
        
        # 生成5注（每注独立选中，互不干扰）
        exclude = set()
        
        t1 = self.generate_ticket_1(hex_info, set())
        t2 = self.generate_ticket_2(hex_info, set())
        t3 = self.generate_ticket_3(hex_info, set())
        t4 = self.generate_ticket_4(hex_info, set())
        t5 = self.generate_ticket_5(hex_info, set())
        
        front_tickets = [t1, t2, t3, t4, t5]
        strategies = ['妻财聚焦', '官鬼聚焦', '世应核心', '动爻爆发', '五行均衡']
        
        # 补齐不足5个的票
        for i in range(5):
            ft = front_tickets[i]
            if len(ft) < 5:
                for n in range(1, 36):
                    if n not in ft:
                        ft.append(n)
                        if len(ft) >= 5:
                            break
            front_tickets[i] = sorted(ft[:5])
        
        # 后区
        back_pool = self.predict_back(window, gua, month)
        
        tickets = []
        used_combos = set()
        for idx in range(5):
            front = front_tickets[idx]
            back = back_pool[idx % len(back_pool)]
            key = (tuple(front), tuple(back))
            if key not in used_combos:
                used_combos.add(key)
                tickets.append({
                    'front': front,
                    'back': back,
                    'strategy': f'V156-{strategies[idx]}',
                    'hexagram': hex_info['hexagram'],
                    'shi_yao': hex_info['shi'],
                    'ying_yao': hex_info['ying'],
                    'dong_yao': hex_info['gua']['dong_yao'],
                })
        
        return {
            'period': period, 'date': list(date), 'model': 'V156',
            'hexagram': hex_info['hexagram'], 'tickets': tickets,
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

    p = DltV156()
    p.load(draws)

    print("\n" + "=" * 70)
    print("V156 回测开始")
    print("=" * 70)
    print("V156 = 六爻结构化覆盖·离散区间模型")
    print("注1: 妻财聚焦 — 妻财爻位区间选3+相邻2")
    print("注2: 官鬼聚焦 — 官鬼爻位区间选3+相邻2")
    print("注3: 世应核心 — 世爻3+应爻2")
    print("注4: 动爻爆发 — 动爻3+相邻2")
    print("注5: 五行均衡 — 5种五行各1")
    print("=" * 70)

    r = p.backtest()

    with open('/workspace/batch_v156_results.json', 'w', encoding='utf-8') as f:
        json.dump(r, f, ensure_ascii=False, indent=2)

    s = r['summary']
    print("\n" + "=" * 70)
    print("V156 关键指标")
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
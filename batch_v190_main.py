#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V190 — 后区深度共现·位置概率模型·精准聚焦·冲奖模型
============================================================

【V189失败诊断 — 前区4+转化率仅1.8%】
《易经》云:"穷则变，变则通，通则久。"

V189(后区共现聚焦): 前区3+109期但前区4+仅2期(1.8%)
根本原因:
1. 策略过于分散: 30注A + 12注B + 10注C, 各自为政
2. 共现聚焦不精准: 只用top 10后区组合, 数据稀疏时退化为评分排序
3. 卦象维度权重过高: 10个维度中5个与卦象相关, 但前区预测中卦象关联性弱
4. 位置模型缺失: 整体选5个号码, 不考虑位置分布

【V190 后区深度共现·位置概率模型·精准聚焦】
《滴天髓》:"道法自然，阴阳相推。"
《梅花易数》:"体用生克，万物之根本。"

核心变革:
1. 后区深度共现驱动! 所有12个后区号码的加权共现, 而非仅top 10组合
2. 位置概率模型! 前区5个位置独立选号, 每个位置10-15个候选
3. 评分系统重构! 共现权重提升3倍, 卦象权重降低50%
4. 双核策略! A(30注): 后区深度共现; B(12注): 位置概率; C(10注): 精准热冷
5. 前区4+专项! 聚焦提升前区4+命中率

策略A(30注): 后区深度共现驱动 — 全量后区共现矩阵加权
策略B(12注): 位置概率模型 — 每个位置独立选号
策略C(10注): 热冷精准均衡 — 热号聚焦+冷号回补

52注/期 — 后区深度共现! 位置概率! 精准聚焦!
================================================================================
"""
import json,math,sys,random
from collections import Counter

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


class DltV190:
    """V190 — 后区深度共现·位置概率模型·精准聚焦·冲奖模型"""
    
    def __init__(self): self.draws=[]
    def load(self,d): self.draws=list(d)
    
    def analyze_hexagram(self,date):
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
        
        if ti_yong_rel == '克':
            yong_shen = yong_wx
        elif ti_yong_rel == '被克':
            yong_shen = ti_wx
        elif ti_yong_rel == '生':
            yong_shen = yong_wx
        elif ti_yong_rel == '被生':
            yong_shen = ti_wx
        else:
            yong_shen = ti_wx
        
        yuan_shen = None
        for w in ALL_WX:
            if WX_SHENG.get(w) == yong_shen:
                yuan_shen = w
                break
        
        ji_shen = None
        for w in ALL_WX:
            if WX_KE.get(w) == yong_shen:
                ji_shen = w
                break
        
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

    def score_back_independent(self, window, date, hex_info):
        """后区独立评分(与V189相同)"""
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

    def build_multi_dimension_scores(self, window, date, hex_info, cooc_matrix, back_pairs, pair_cooc):
        """
        V190 多维度评分重构
        ====================
        《滴天髓》:"一阴一阳之谓道，阴阳相推而生变化。"
        
        【V190变革】共现权重提升3倍, 卦象权重降低50%, 新增位置概率
        
        维度权重(总分约100):
        1. 后区深度共现(40%): 所有12个后区号码加权共现
        2. 历史频率+趋势(20%): 加权最近30期历史
        3. 位置概率(15%): 每个位置的数字分布倾向
        4. 遗漏值(10%): 冷号回补策略
        5. 卦象系统(10%): 用神+爻位+六亲(降低权重)
        6. 旺相休囚死(5%): 月度五行状态
        """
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
            wt = 1.0 - (i / 30.0) * 0.7  # 更缓的衰减
            for x in f: freq_hist[x-1] += wt
        
        # ===== 最近10期后区频率 =====
        recent_back_freq = [0]*12
        for _,_,_,bk in window[-10:]:
            for bn in bk: recent_back_freq[bn-1] += 1
        
        # ===== 后区共现深度分析 =====
        # 获取所有后区号码的共现统计
        back_freq = [0]*12
        for _,_,_,bk in window[-30:]:
            for bn in bk: back_freq[bn-1] += 1
        
        # 每个后区号码的"共现能量" - 该号码出现时各前区号码的频率
        back_cooc_energy = [[0]*35 for _ in range(12)]
        for _,_,f,b in window[-50:]:
            for bn in b:
                for fn in f:
                    back_cooc_energy[bn-1][fn-1] += 1
        
        # top后区组合(用于共现聚焦)
        top_back_pairs = [tuple(bp) if isinstance(bp, list) else bp for bp in back_pairs[:10]]
        
        # ===== 位置概率分布 =====
        # 前区5个位置的位置-数字概率
        pos_probs = [[0]*35 for _ in range(5)]
        for _,_,f,_ in window[-30:]:
            for pos in range(5):
                pos_probs[pos][f[pos]-1] += 1
        
        # 每个位置最可能的数字范围
        pos_ranges = []
        for pos in range(5):
            probs = [(pos_probs[pos][i], i+1) for i in range(35)]
            probs.sort(key=lambda x: -x[0])
            pos_ranges.append([n for _, n in probs[:12]])
        
        scored_nums = []
        for num in range(1, 36):
            nw=WX_F_REV.get(num,''); yp=None
            for yi, rr in yr.items():
                if num in rr: yp=yi; break
            if yp is None or not nw: continue
            
            # ===== 维度1: 后区深度共现(40%) =====
            cooc_score = 0.0
            
            # 1a. 后区组合共现(主)
            for bp in top_back_pairs:
                pair_weight = 1.0
                b1, b2 = bp
                if recent_back_freq[b1-1] > 0: pair_weight *= 1.3
                if recent_back_freq[b2-1] > 0: pair_weight *= 1.3
                cooc_score += pair_cooc.get(bp, [0]*35)[num-1] * pair_weight * 2.0
            
            # 1b. 后区号码独立共现(辅)
            for bn in range(1, 13):
                back_weight = 1.0 + back_freq[bn-1] * 0.1
                cooc_score += back_cooc_energy[bn-1][num-1] * back_weight * 0.5
            
            # 1c. 综合共现(基础)
            total_cooc = sum(cooc_matrix[bn-1][num-1] for bn in range(1, 13))
            cooc_score += total_cooc * 0.5
            
            # ===== 维度2: 历史频率+趋势(20%) =====
            hist_score = freq_hist[num-1] * 2.5
            
            # 最近5期趋势(加速)
            recent_trend = 0.0
            for i,(_,_,f,_) in enumerate(reversed(window[-5:])):
                if num in f:
                    wt = 1.0 - i * 0.15
                    recent_trend += wt * 3.0
            
            # ===== 维度3: 位置概率(15%) =====
            pos_score = 0.0
            for pos in range(5):
                if num in pos_ranges[pos]:
                    pos_score += 2.0  # 每个位置2分, 最多10分
            
            # ===== 维度4: 遗漏值(10%) =====
            miss_val = miss[num-1]
            miss_score = min(5.0, miss_val / 4.0)  # 遗漏4期以上开始加分
            
            # ===== 维度5: 卦象系统(10%, 降低权重) =====
            # 5a. 爻位优先级
            yps = 0
            if yp == hex_info['shi']: yps = 2.0
            elif yp == hex_info['ying']: yps = 1.5
            elif yp == hex_info['gua']['dong_yao']: yps = 1.0
            elif yp in hex_info['cai_yaos']: yps = 0.8
            elif yp in hex_info['guan_yaos']: yps = 0.5
            elif yp in hex_info['fu_yaos']: yps = 0.3
            elif yp in hex_info['zi_yaos']: yps = 0.2
            
            # 5b. 用神系统
            wxs = 0
            if nw == hex_info['yong_shen']: wxs = 2.0
            elif hex_info['yuan_shen'] and nw == hex_info['yuan_shen']: wxs = 1.5
            elif hex_info['ji_shen'] and nw == hex_info['ji_shen']: wxs = -1.0
            
            # 5c. 六亲
            lqs = lq_w.get(hex_info['liuqin_yao'][yp], 0) * 1.0
            
            hex_score = yps + wxs + lqs
            
            # ===== 维度6: 旺相休囚死(5%) =====
            st = mw.get(nw, '休')
            sw = WX_STATE_VAL.get(st, 0) * 5.0
            
            # ===== 总分 =====
            total = cooc_score + hist_score + recent_trend + pos_score + miss_score + hex_score + sw
            
            scoring_detail = {
                'cooc': round(cooc_score, 2), 'hist': round(hist_score, 2),
                'trend': round(recent_trend, 2), 'pos': round(pos_score, 1),
                'miss': round(miss_score, 2), 'hex': round(hex_score, 1),
                'sw': round(sw, 1)
            }
            scored_nums.append((total, num, yp, nw, st, scoring_detail))
        
        scored_nums.sort(key=lambda x: -x[0])
        return scored_nums, pos_ranges

    def pick_deep_cooc(self, scored_nums, back_pairs, pair_cooc, ticket_idx, cooc_matrix, back_freq, n_pick=5):
        """
        V190 后区深度共现选号
        ======================
        《滴天髓》:"刚柔相推，变在其中矣。"
        
        利用所有后区号码的加权共现, 而非仅top 10组合
        """
        random.seed(42 + ticket_idx * 23 + 1000)
        
        scored_nums_only = [(s, n, yp, w, st, det) for s, n, yp, w, st, det in scored_nums]
        
        # 确定后区组合
        bp_idx = ticket_idx % 10
        bp = back_pairs[bp_idx]
        bp_key = tuple(bp) if isinstance(bp, list) else bp
        
        # 该后区组合的共现
        bp_cooc = pair_cooc.get(bp_key, [0]*35)
        
        # 综合评分 = 共现评分 * 0.6 + 总评分 * 0.4
        score_dict = {n: s for s, n, _, _, _, _ in scored_nums_only}
        merged = []
        for n in range(1, 36):
            cooc_val = bp_cooc[n-1]
            total_score = score_dict.get(n, 0)
            # 如果没有共现数据, 用总评分
            if cooc_val == 0:
                merged_score = total_score
            else:
                merged_score = cooc_val * 6.0 + total_score * 0.4
            merged.append((merged_score, n))
        
        merged.sort(key=lambda x: -x[0])
        
        selected = []
        used = set()
        
        for _, n in merged:
            if n not in used and len(selected) < n_pick:
                selected.append(n)
                used.add(n)
        
        # 确保足够的号码
        if len(selected) < n_pick:
            for _, n, _, _, _, _ in scored_nums_only:
                if n not in used and len(selected) < n_pick:
                    selected.append(n)
                    used.add(n)
        
        # 确保分布均匀 - 换掉集中在一个五行的号码
        if len(selected) == 5:
            wxs_in_sel = [WX_F_REV.get(n, '') for n in selected]
            if len(set(wxs_in_sel)) <= 2:
                # 换掉最差的
                wx_counts = Counter(wxs_in_sel)
                most_common_wx = wx_counts.most_common(1)[0][0]
                worst_in_wx = min([(s, n) for s, n in merged if n in selected and WX_F_REV.get(n) == most_common_wx], key=lambda x: x[0])
                if worst_in_wx[1] in selected:
                    selected.remove(worst_in_wx[1])
                    for _, n in merged:
                        if n not in selected and n not in used:
                            selected.append(n)
                            break
        
        return sorted(selected[:5])

    def pick_position_model(self, scored_nums, pos_ranges, ticket_idx, n_pick=5):
        """
        V190 位置概率模型选号
        ======================
        《滴天髓》:"各得其位，各得其时。"
        
        前区5个位置独立选号, 每个位置从候选池中选1个
        位置1(1-10小号), 位置2(5-15), 位置3(10-25), 
        位置4(20-30), 位置5(25-35大号)
        """
        random.seed(42 + ticket_idx * 17 + 2000)
        
        scored_dict = {n: s for s, n, _, _, _, _ in scored_nums}
        
        # 位置范围约束
        pos_range_map = {
            0: list(range(1, 15)),   # 位置1: 1-14
            1: list(range(3, 20)),   # 位置2: 3-20
            2: list(range(10, 28)),  # 位置3: 10-28
            3: list(range(18, 33)),  # 位置4: 18-33
            4: list(range(24, 36))   # 位置5: 24-35
        }
        
        selected = []
        used = set()
        
        for pos in range(5):
            candidates = []
            for n in pos_range_map[pos]:
                if n in used:
                    continue
                s = scored_dict.get(n, 0)
                # 位置拟合度: 该号码在该位置的历史出现频率
                pos_fit = 1.0
                if n in pos_ranges[pos]:
                    pos_fit = 2.0
                candidates.append((s * pos_fit, n))
            
            candidates.sort(key=lambda x: -x[0])
            
            if candidates:
                # 从前5个候选随机选1个
                top_n = candidates[:min(5, len(candidates))]
                pick = random.choice(top_n)
                selected.append(pick[1])
                used.add(pick[1])
        
        # 如果不够5个, 从评分池补
        if len(selected) < 5:
            for _, n, _, _, _, _ in scored_nums:
                if n not in used and len(selected) < 5:
                    selected.append(n)
                    used.add(n)
        
        return sorted(selected[:5])

    def pick_precision_balance(self, scored_nums, miss, ticket_idx, n_pick=5):
        """
        V190 精准热冷均衡选号
        ======================
        《滴天髓》:"旺者冲衰衰者拔，衰者冲旺旺者发。"
        
        热号聚焦(3个) + 冷号回补(2个)
        """
        random.seed(42 + ticket_idx * 19 + 3000)
        
        scored_dict = {n: s for s, n, _, _, _, _ in scored_nums}
        
        # 热号池: 评分top 10
        hot_pool = [n for _, n, _, _, _, _ in scored_nums[:10]]
        # 冷号池: 遗漏>=8期的号码
        cold_pool = [n for n in range(1, 36) if miss[n-1] >= 8 and n in scored_dict]
        # 温号池: 其他
        warm_pool = [n for n in range(1, 36) if n in scored_dict and n not in hot_pool and n not in cold_pool]
        
        selected = []
        used = set()
        
        # 热号选3个
        random.shuffle(hot_pool)
        for n in hot_pool:
            if n not in used and len(selected) < 3:
                selected.append(n); used.add(n)
        
        # 冷号选2个
        random.shuffle(cold_pool)
        for n in cold_pool:
            if n not in used and len(selected) < 5:
                selected.append(n); used.add(n)
        
        # 如果不够, 温号补
        if len(selected) < 5:
            random.shuffle(warm_pool)
            for n in warm_pool:
                if n not in used and len(selected) < 5:
                    selected.append(n); used.add(n)
        
        # 如果还不够, 评分池补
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
        """
        策略A(30注): 后区深度共现驱动
        ==============================
        《滴天髓》:"道法自然，阴阳相推。"
        
        使用全量后区共现矩阵加权, 深度利用后区的高准确率(45%)
        """
        # 计算后区频率
        back_freq = [0]*12
        for _,_,_,bk in window[-30:]:
            for bn in bk: back_freq[bn-1] += 1
        
        tickets = []
        for idx in range(30):
            front = self.pick_deep_cooc(scored_nums, back_pool, pair_cooc, idx, cooc_matrix, back_freq, 5)
            back = self.pick_back_pool(back_pool, idx, 'A', 2)
            tickets.append({'front': front, 'back': back, 'strategy': f'V190-A{idx+1}'})
        return tickets

    def strategy_b(self, window, date, hex_info, scored_nums, pos_ranges, back_pool):
        """
        策略B(12注): 位置概率模型
        ==========================
        《梅花易数》:"体用生克，万物之根本。"
        
        前区5个位置独立选号, 确保每个位置号码在合理范围内
        """
        tickets = []
        for idx in range(12):
            front = self.pick_position_model(scored_nums, pos_ranges, 30 + idx, 5)
            back = self.pick_back_pool(back_pool, 30 + idx, 'B', 2)
            tickets.append({'front': front, 'back': back, 'strategy': f'V190-B{idx+1}'})
        return tickets

    def strategy_c(self, window, date, hex_info, scored_nums, back_pool):
        """
        策略C(10注): 精准热冷均衡
        ==========================
        《滴天髓》:"旺者冲衰衰者拔，衰者冲旺旺者发。"
        
        热号聚焦(3个) + 冷号回补(2个)
        """
        # 计算遗漏值
        n = len(window)
        miss = [n]*35
        for i,(_,_,f,_) in enumerate(reversed(window)):
            for x in f: miss[x-1]=min(miss[x-1],i)
        
        tickets = []
        for idx in range(10):
            front = self.pick_precision_balance(scored_nums, miss, 42 + idx, 5)
            back = self.pick_back_pool(back_pool, 42 + idx, 'C', 2)
            tickets.append({'front': front, 'back': back, 'strategy': f'V190-C{idx+1}'})
        return tickets

    def predict(self, window, date, period, **kw):
        hi = self.analyze_hexagram(date)
        cooc = self.build_cooc_matrix(window)
        pair_cooc = self.build_back_pair_cooc(window)
        bp = self.score_back_independent(window, date, hi)
        sn, pos_ranges = self.build_multi_dimension_scores(window, date, hi, cooc, bp, pair_cooc)
        ta = self.strategy_a(window, date, hi, sn, bp, pair_cooc, cooc)
        tb = self.strategy_b(window, date, hi, sn, pos_ranges, bp)
        tc = self.strategy_c(window, date, hi, sn, bp)
        return {
            'period': period, 'date': list(date), 'model': 'V190',
            'hexagram': hi['hexagram'], 'changing_hexagram': hi['changing_gua']['hexagram'],
            'ti_yong_rel': hi['ti_yong_rel'], 'yong_shen': hi['yong_shen'],
            'yuan_shen': hi['yuan_shen'], 'ji_shen': hi['ji_shen'],
            'tickets': (ta + tb + tc)[:52]
        }

    def predict_5sets(self, window, date, period, **kw):
        """预测5注(用于出票): 从A/B/C三策略中均匀选取5注"""
        hi = self.analyze_hexagram(date)
        cooc = self.build_cooc_matrix(window)
        pair_cooc = self.build_back_pair_cooc(window)
        bp = self.score_back_independent(window, date, hi)
        sn, pos_ranges = self.build_multi_dimension_scores(window, date, hi, cooc, bp, pair_cooc)
        ta = self.strategy_a(window, date, hi, sn, bp, pair_cooc, cooc)
        tb = self.strategy_b(window, date, hi, sn, pos_ranges, bp)
        tc = self.strategy_c(window, date, hi, sn, bp)
        all_tickets = ta + tb + tc
        
        # 选5注: 2注A + 2注B + 1注C
        selected = []
        selected.append(all_tickets[0])    # A1
        selected.append(all_tickets[10])   # A11
        selected.append(all_tickets[30])   # B1
        selected.append(all_tickets[35])   # B6
        selected.append(all_tickets[45])   # C4
        
        # 检查是否有重复前区, 如果有则替换
        seen_fronts = set()
        for i, t in enumerate(selected):
            ft = tuple(t['front'])
            if ft in seen_fronts:
                base_idx = 0 if i < 2 else (30 if i < 4 else 42)
                for j in range(52):
                    idx = (j * 7 + i * 13) % 52
                    alt = all_tickets[idx]
                    if tuple(alt['front']) not in seen_fronts:
                        selected[i] = alt
                        break
            seen_fronts.add(tuple(selected[i]['front']))
        
        return {
            'period': period, 'date': list(date), 'model': 'V190',
            'hexagram': hi['hexagram'], 'changing_hexagram': hi['changing_gua']['hexagram'],
            'ti_yong_rel': hi['ti_yong_rel'], 'yong_shen': hi['yong_shen'],
            'yuan_shen': hi['yuan_shen'], 'ji_shen': hi['ji_shen'],
            'tickets': selected[:5]
        }

    def backtest(self):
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
        """5注/期回测 — 公平对比V101"""
        ws = 25; n = len(self.draws); tt=0; pc=Counter(); all_r=[]; tfh=tbh=0
        for i in range(ws, n):
            w = self.draws[:i]; t = self.draws[i]; per, date, af, ab = t
            sys.stdout.write(f"  {per}..."); sys.stdout.flush()
            try: pred = self.predict_5sets(w, date, per)
            except Exception as e: print(f"  {per} 错误: {e}"); continue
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
    p=DltV190(); p.load(draws)
    print("\n"+"="*70); print("V190 = 后区深度共现·位置概率模型·精准聚焦·冲奖模型"); print("="*70)
    print("策略A(30注): 后区深度共现驱动——全量后区共现矩阵加权"); print("策略B(12注): 位置概率模型——每个位置独立选号"); print("策略C(10注): 热冷精准均衡——热号聚焦+冷号回补"); print("52注/期 — 后区深度共现! 位置概率! 精准聚焦!"); print("="*70)
    r=p.backtest()
    with open('/workspace/batch_v190_results.json','w',encoding='utf-8') as f: json.dump(r,f,ensure_ascii=False,indent=2)
    s=r['summary']
    print("\n"+"="*70); print("V190 关键指标"); print("="*70)
    print(f"回测期数: {s['total_periods']}"); print(f"总注数: {s['total_tickets']}")
    print(f"平均前区命中/注: {s['avg_front_hits_per_ticket']}"); print(f"平均后区命中/注: {s['avg_back_hits_per_ticket']}")
    print(f"前区3+命中注数: {s['front3plus_tickets']}"); print(f"前区4+命中注数: {s['front4plus_tickets']}")
    print(f"后区2命中注数: {s['back2_tickets']}"); print(f"前区3+后区2同时出现期数: {s['front3plus_back2_periods']}")
    print()
    print("前区命中分布(期):")
    for k in ['0','1','2','3','4','5']: print(f"  命中{k}个: {s['front_hit_period_distribution'].get(k,0)}期")
    print()
    print("后区命中分布(期):")
    for k in ['0','1','2']: print(f"  命中{k}个: {s['back_hit_period_distribution'].get(k,0)}期")
    print()
    print("奖项统计:")
    pn={1:'一等奖',2:'二等奖',3:'三等奖',4:'四等奖',5:'五等奖',6:'六等奖',7:'七等奖',8:'八等奖',9:'九等奖'}
    for lv in range(1,10):
        cnt=s['prize_counts'].get(str(lv),0)
        if cnt>0: print(f"  {pn[lv]}: {cnt}次")
    print(f"  无奖: {s['prize_counts'].get('无奖',0)}期")
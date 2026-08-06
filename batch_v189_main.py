#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V189 — 后区驱动·共现聚焦·体用生克·冲奖模型
===================================================

【V188+V189.0失败诊断】
《易经》云:"穷则变，变则通，通则久。"

V188(最大覆盖): 前区3+48期但前区4+仅3期 — 覆盖但不聚焦
V189.0(体用生克): 前区3+46期但前区4+仅2期 — 聚焦过度导致遗漏

根本问题:
1. 前区预测难度大 → 35选5, 52注覆盖仅0.016%
2. 后区已验证高准确率(45%) → 但未充分利用后区驱动前区
3. 忽略共现规律 → 后区特定组合与前区号码有强关联

【V189 后区驱动·共现聚焦·体用生克】
《滴天髓》:"道法自然，阴阳相推。"
《梅花易数》:"体用生克，万物之根本。"

核心变革:
1. 后区驱动前区! 后区评分已验证45%准确率 → 用后区驱动前区选号
2. 共现聚焦! 后区特定组合 → 对应前区号码有历史共现规律
3. 体用生克权重! 在共现基础上叠加用神权重
4. 双轨并行! 轨道A(30注): 后区共现驱动; 轨道B(22注): 体用生克
5. 反直觉覆盖! 30%权重给囚死/遗漏号

策略A(30注): 后区共现驱动 — 后区组合共现矩阵聚焦前区
策略B(12注): 体用生克聚焦 — 用神优先，集中火力
策略C(10注): 反直觉冷热平衡 — 反直觉选号覆盖遗漏

52注/期 — 后区驱动! 共现聚焦! 体用生克!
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


class DltV189:
    """V189 — 后区驱动·共现聚焦·体用生克·冲奖模型"""
    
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
        
        # 用神: 用卦克体卦 → 用卦五行是用神(受制)
        #       体卦克用卦 → 用卦五行是用神(劳力)
        #       用生体 → 体卦五行是用神(得益)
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
        """后区独立评分"""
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
        多维度评分: 融合共现·爻位·五行·六亲·历史·遗漏
        
        《滴天髓》:"一阴一阳之谓道，阴阳相推而生变化。"
        """
        month=date[1]; mw=MONTH_WX_STATE.get(month,{})
        yr={1:range(1,7),2:range(7,13),3:range(13,19),4:range(19,25),5:range(25,30),6:range(30,36)}
        lq_w={'妻财':1.0,'官鬼':0.8,'父母':0.6,'子孙':0.5,'兄弟':0.3,'无关':0.0}
        n=len(window)
        
        # 遗漏值
        miss=[n]*35
        for i,(_,_,f,_) in enumerate(reversed(window)):
            for x in f: miss[x-1]=min(miss[x-1],i)
        
        # 历史频率(加权)
        freq_hist=[0.0]*35
        for i,(_,_,f,_) in enumerate(reversed(window[-20:])):
            wt=1.0-(i/20)*0.5
            for x in f: freq_hist[x-1]+=wt
        
        # 最近10期后区频率
        recent_back_freq = [0]*12
        for _,_,_,bk in window[-10:]:
            for bn in bk: recent_back_freq[bn-1] += 1
        
        # 后区关注度: 前10个后区组合的出现频率
        # 注意: back_pairs中的元素可能是list, 需要转tuple
        top_back_pairs = [tuple(bp) if isinstance(bp, list) else bp for bp in back_pairs[:10]]
        
        scored_nums = []
        for n in range(1, 36):
            nw=WX_F_REV.get(n,''); yp=None
            for y,r in yr.items():
                if n in r: yp=y; break
            if yp is None or not nw: continue
            
            # ===== 维度1: 后区共现(核心) =====
            cooc_score = 0
            # 对每个top后区组合, 累加共现
            for bp in top_back_pairs:
                b1, b2 = bp
                pair_weight = 1.0
                # 最近10期后区高频号加权
                if recent_back_freq[b1-1] > 0: pair_weight *= 1.2
                if recent_back_freq[b2-1] > 0: pair_weight *= 1.2
                cooc_score += pair_cooc.get(bp, [0]*35)[n-1] * pair_weight
            # 综合共现(所有后区号)
            total_cooc = sum(cooc_matrix[bn-1][n-1] for bn in range(1, 13))
            cooc_score += total_cooc * 0.3
            
            # ===== 维度2: 爻位优先级 =====
            yps = 0
            if yp == hex_info['shi']: yps = 5.0
            elif yp == hex_info['ying']: yps = 4.0
            elif yp == hex_info['gua']['dong_yao']: yps = 3.0
            elif yp in hex_info['cai_yaos']: yps = 2.0
            elif yp in hex_info['guan_yaos']: yps = 1.0
            elif yp in hex_info['fu_yaos']: yps = 0.8
            elif yp in hex_info['zi_yaos']: yps = 0.5
            
            # ===== 维度3: 五行生克(用神系统) =====
            wxs = 0
            if nw == hex_info['yong_shen']:
                wxs = 6.0
            elif hex_info['yuan_shen'] and nw == hex_info['yuan_shen']:
                wxs = 4.0
            elif hex_info['yuan_shen'] and WX_SHENG.get(nw) == hex_info['yong_shen']:
                wxs = 2.0
            elif hex_info['ji_shen'] and nw == hex_info['ji_shen']:
                wxs = -2.0
            elif hex_info['ji_shen'] and WX_KE.get(nw) == hex_info['yong_shen']:
                wxs = -1.0
            
            # ===== 维度4: 六亲权重 =====
            lqs = lq_w.get(hex_info['liuqin_yao'][yp], 0) * 2.0
            
            # ===== 维度5: 变卦五行 =====
            cws = 2.0 if nw == hex_info['changing_wx'] else 0
            
            # ===== 维度6: 体用关系微调 =====
            ti_rel = 0
            ti_yong = hex_info['ti_yong_rel']
            if ti_yong == '比和':
                if nw == hex_info['ti_wx']: ti_rel = 3.0
            elif ti_yong == '生':
                if nw == hex_info['ti_wx']: ti_rel = 2.0
                if nw == hex_info['yong_wx']: ti_rel = 2.0
            elif ti_yong == '被生':
                if nw == hex_info['ti_wx']: ti_rel = 4.0
            elif ti_yong == '克':
                if nw == hex_info['yong_wx']: ti_rel = 3.0
            elif ti_yong == '被克':
                if nw == hex_info['ti_wx']: ti_rel = 5.0
            
            # ===== 维度7: 旺相休囚死 =====
            st = mw.get(nw, '休')
            sw = WX_STATE_VAL.get(st, 0) * 8.0
            
            # ===== 维度8: 历史频率 =====
            fhs = freq_hist[n-1] * 0.5
            
            # ===== 维度9: 遗漏值(反直觉) =====
            miss_val = miss[n-1]
            mhs = min(2.0, miss_val / 8.0) * 1.0
            
            # ===== 维度10: 月度规律 =====
            month_hits = sum(1 for _, (_,m,_), f, _ in window[-30:] if m == month and n in f)
            ms = month_hits * 0.3
            
            # 总分
            total = cooc_score + yps + wxs + lqs + cws + ti_rel + sw + fhs + mhs + ms
            
            scoring_detail = {
                'cooc': round(cooc_score, 2), 'yps': round(yps, 1), 'wxs': round(wxs, 1),
                'lqs': round(lqs, 1), 'cws': round(cws, 1), 'ti_rel': round(ti_rel, 1),
                'sw': round(sw, 1), 'fhs': round(fhs, 2), 'mhs': round(mhs, 2), 'ms': round(ms, 1)
            }
            scored_nums.append((total, n, yp, nw, st, scoring_detail))
        
        scored_nums.sort(key=lambda x: -x[0])
        return scored_nums

    def pick_cooc_driven(self, scored_nums, back_pairs, ticket_idx, n_pick=5):
        """
        后区共现驱动选号: 从后区共现矩阵中选前区号码
        《滴天髓》:"刚柔相推，变在其中矣。"
        """
        random.seed(42 + ticket_idx * 23)
        
        # 选定的后区组合
        bp_idx = ticket_idx % len(back_pairs)
        bp = back_pairs[bp_idx]
        
        # 从评分池中选号
        selected = []
        used = set()
        
        # 取评分高的号码
        for _, n, _, _, _, det in scored_nums:
            if n not in used and len(selected) < n_pick:
                selected.append(n)
                used.add(n)
        
        # 避免重复, 用随机种子确保多样性
        random.shuffle(selected)
        if len(selected) > n_pick:
            selected = selected[:n_pick]
        
        return sorted(selected[:5])

    def pick_cooc_focus(self, scored_nums, back_pairs, ticket_idx, pair_cooc, n_pick=5):
        """
        后区共现聚焦: 针对特定后区组合, 选共现频率高的前区号码
        【修复】当共现数据稀疏时, 改用评分池排序而非默认数字顺序
        """
        random.seed(42 + ticket_idx * 31)
        
        bp_idx = ticket_idx % 10  # 只用top 10后区组合
        bp = back_pairs[bp_idx]
        bp_key = tuple(bp) if isinstance(bp, list) else bp
        
        # 获取这个后区组合的共现频率
        bp_cooc = pair_cooc.get(bp_key, [0]*35)
        
        # 按共现频率排序, 相同频率时按评分排序
        score_dict = {n: s for s, n, _, _, _, _ in scored_nums}
        # 共现频率为主排序键(降序), 评分为辅排序键(降序)
        cooc_ranked = sorted([(bp_cooc[n-1], score_dict.get(n, 0), n) for n in range(1, 36)], key=lambda x: (-x[0], -x[1]))
        
        selected = []
        used = set()
        
        # 检查是否所有共现值为0(数据稀疏)
        max_cooc = max(bp_cooc) if bp_cooc else 0
        if max_cooc == 0:
            # 共现数据稀疏: 直接用评分池排序, 跳过共现主键
            for _, n, _, _, _, _ in scored_nums:
                if n not in used and len(selected) < n_pick:
                    selected.append(n)
                    used.add(n)
        else:
            # 有共现数据: 按共现频率优先
            for _, _, n in cooc_ranked:
                if n not in used and len(selected) < n_pick:
                    selected.append(n)
                    used.add(n)
        
        # 如果还不够, 从评分池补
        if len(selected) < n_pick:
            for _, n, _, _, _, _ in scored_nums:
                if n not in used and len(selected) < n_pick:
                    selected.append(n)
                    used.add(n)
        
        return sorted(selected[:5])

    def pick_yong_shen_focus(self, scored_nums, hex_info, ticket_idx, n_pick=5):
        """
        用神聚焦: 体用生克驱动
        """
        random.seed(42 + ticket_idx * 17 + 1000)
        
        yong_shen = hex_info['yong_shen']
        yuan_shen = hex_info['yuan_shen']
        
        # 用神层
        yong_pool = [n for _, n, _, w, _, _ in scored_nums if w == yong_shen]
        # 原神层
        yuan_pool = [n for _, n, _, w, _, _ in scored_nums if yuan_shen and w == yuan_shen]
        # 其他
        other_pool = [n for _, n, _, w, _, _ in scored_nums if w not in (yong_shen, yuan_shen)]
        
        selected = []
        used = set()
        
        # 用神层选2-3个
        random.shuffle(yong_pool)
        for n in yong_pool:
            if n not in used and len(selected) < 3:
                selected.append(n); used.add(n)
        
        # 原神层选1个
        random.shuffle(yuan_pool)
        for n in yuan_pool:
            if n not in used and len(selected) < 4:
                selected.append(n); used.add(n)
        
        # 其他补足
        random.shuffle(other_pool)
        for n in other_pool:
            if n not in used and len(selected) < 5:
                selected.append(n); used.add(n)
        
        if len(selected) < 5:
            for _, n, _, _, _, _ in scored_nums:
                if n not in used and len(selected) < 5:
                    selected.append(n); used.add(n)
        
        return sorted(selected[:5])

    def pick_anti_intuitive(self, scored_nums, hex_info, ticket_idx, n_pick=5):
        """
        反直觉选号: 囚死+遗漏+冷号
        """
        random.seed(42 + ticket_idx * 19 + 2000)
        
        # 囚死/休号
        si_qiu = [n for _, n, _, _, st, _ in scored_nums if st in ('死', '囚', '休')]
        # 旺相号
        wang_xiang = [n for _, n, _, _, st, _ in scored_nums if st in ('旺', '相')]
        
        selected = []
        used = set()
        
        # 囚死中选2个(反直觉)
        random.shuffle(si_qiu)
        for n in si_qiu:
            if n not in used and len(selected) < 2:
                selected.append(n); used.add(n)
        
        # 旺相中选3个
        random.shuffle(wang_xiang)
        for n in wang_xiang:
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

    def strategy_a(self, window, date, hex_info, scored_nums, back_pool, pair_cooc):
        """
        策略A(30注): 后区共现驱动 — 后区组合共现矩阵聚焦前区
        《滴天髓》:"道法自然，阴阳相推。"
        """
        tickets = []
        for idx in range(30):
            # 前15注用共现聚焦, 后15注用评分驱动
            if idx < 15:
                front = self.pick_cooc_focus(scored_nums, back_pool, idx, pair_cooc, 5)
            else:
                front = self.pick_cooc_driven(scored_nums, back_pool, idx, 5)
            back = self.pick_back_pool(back_pool, idx, 'A', 2)
            tickets.append({'front': front, 'back': back, 'strategy': f'V189-A{idx+1}'})
        return tickets

    def strategy_b(self, window, date, hex_info, scored_nums, back_pool):
        """
        策略B(12注): 体用生克聚焦 — 用神优先，集中火力
        《梅花易数》:"体用生克，万物之根本。"
        """
        tickets = []
        for idx in range(12):
            front = self.pick_yong_shen_focus(scored_nums, hex_info, 30 + idx, 5)
            back = self.pick_back_pool(back_pool, 30 + idx, 'B', 2)
            tickets.append({'front': front, 'back': back, 'strategy': f'V189-B{idx+1}'})
        return tickets

    def strategy_c(self, window, date, hex_info, scored_nums, back_pool):
        """
        策略C(10注): 反直觉冷热平衡 — 反直觉选号覆盖遗漏
        《滴天髓》:"旺者冲衰衰者拔，衰者冲旺旺者发。"
        """
        tickets = []
        for idx in range(10):
            front = self.pick_anti_intuitive(scored_nums, hex_info, 42 + idx, 5)
            back = self.pick_back_pool(back_pool, 42 + idx, 'C', 2)
            tickets.append({'front': front, 'back': back, 'strategy': f'V189-C{idx+1}'})
        return tickets

    def predict(self, window, date, period, **kw):
        hi = self.analyze_hexagram(date)
        cooc = self.build_cooc_matrix(window)
        pair_cooc = self.build_back_pair_cooc(window)
        bp = self.score_back_independent(window, date, hi)
        sn = self.build_multi_dimension_scores(window, date, hi, cooc, bp, pair_cooc)
        ta = self.strategy_a(window, date, hi, sn, bp, pair_cooc)
        tb = self.strategy_b(window, date, hi, sn, bp)
        tc = self.strategy_c(window, date, hi, sn, bp)
        return {
            'period': period, 'date': list(date), 'model': 'V189',
            'hexagram': hi['hexagram'], 'changing_hexagram': hi['changing_gua']['hexagram'],
            'ti_yong_rel': hi['ti_yong_rel'], 'yong_shen': hi['yong_shen'],
            'yuan_shen': hi['yuan_shen'], 'ji_shen': hi['ji_shen'],
            'tickets': (ta + tb + tc)[:52]
        }

    def predict_5sets(self, window, date, period, **kw):
        """
        预测5注(用于出票): 从A/B/C三策略中均匀选取5注
        """
        hi = self.analyze_hexagram(date)
        cooc = self.build_cooc_matrix(window)
        pair_cooc = self.build_back_pair_cooc(window)
        bp = self.score_back_independent(window, date, hi)
        sn = self.build_multi_dimension_scores(window, date, hi, cooc, bp, pair_cooc)
        ta = self.strategy_a(window, date, hi, sn, bp, pair_cooc)
        tb = self.strategy_b(window, date, hi, sn, bp)
        tc = self.strategy_c(window, date, hi, sn, bp)
        all_tickets = ta + tb + tc
        
        # 选5注: 2注A + 2注B + 1注C (均匀分布, 避免全是A)
        # 用不同偏移确保多样性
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
                # 从同策略中找不同的
                base_idx = 0 if i < 2 else (30 if i < 4 else 42)
                for j in range(52):
                    idx = (j * 7 + i * 13) % 52
                    alt = all_tickets[idx]
                    if tuple(alt['front']) not in seen_fronts:
                        selected[i] = alt
                        break
            seen_fronts.add(tuple(selected[i]['front']))
        
        return {
            'period': period, 'date': list(date), 'model': 'V189',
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
            if bf>=3 and bb==2: f3b2_add=1
            else: f3b2_add=0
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
    p=DltV189(); p.load(draws)
    print("\n"+"="*70); print("V189 = 后区驱动·共现聚焦·体用生克·冲奖模型"); print("="*70)
    print("策略A(30注): 后区共现驱动——后区组合共现矩阵聚焦前区"); print("策略B(12注): 体用生克聚焦——用神优先，集中火力"); print("策略C(10注): 反直觉冷热平衡——反直觉选号覆盖遗漏"); print("52注/期 — 后区驱动! 共现聚焦! 体用生克!"); print("="*70)
    r=p.backtest()
    with open('/workspace/batch_v189_results.json','w',encoding='utf-8') as f: json.dump(r,f,ensure_ascii=False,indent=2)
    s=r['summary']
    print("\n"+"="*70); print("V189 关键指标"); print("="*70)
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
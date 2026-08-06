#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V187 — 历史共现·后区驱动·深度重构模型
===================================================

【V184-V186失败总结】
《易经》云:"观乎天文，以察时变。"

V184-V186的根本问题:
1. 五行-号码映射是人为武断的，开奖号码不遵循此规则
2. 强制五行均衡反而降低了命中率(实际开奖常只覆盖3-4种五行)
3. 评分体系叠加了太多噪声维度，不如简化
4. 前区3+期数始终无法突破35期(19.4%)

【V187 历史共现·后区驱动】
《滴天髓》:"数往者顺，知来者逆。"
《易经》:"原始反终，故知死生之说。"

核心变革:
1. 废除五行映射! 不再用五行来选号
2. 后区驱动前区: 后区评分已验证有效(81期后区2), 用后区驱动前区选择
3. 历史共现矩阵: 每个后区号码与前区号码的历史共现频率
4. 卦象优先级: 保留世应动爻确定爻位优先级
5. 遗漏回补: 遗漏值高的号码有更高概率

策略A(16注): 后区驱动 — 后区最佳组合 + 历史共现前区
策略B(16注): 爻位优先 — 世应动爻位的热号
策略C(20注): 冷热混合 — 热号+冷号反直觉爆发

52注/期 — 历史共现, 后区驱动, 回归本质!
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

class DltV187:
    """V187 — 历史共现·后区驱动·深度重构模型"""
    
    def __init__(self): self.draws=[]; self.cooc_matrix=None
    def load(self,d): self.draws=list(d)
    
    def build_cooc_matrix(self, window):
        """
        构建后区-前区共现矩阵
        《易经》:"观乎天文，以察时变。"
        
        12个后区号码 × 35个前区号码的共现频率
        """
        cooc = [[0]*35 for _ in range(12)]  # 12 x 35
        for _, _, f, b in window:
            for bn in b:
                for fn in f:
                    cooc[bn-1][fn-1] += 1
        return cooc
    
    def build_yao_scored(self, window, date, hex_info):
        """
        基于爻位的评分 — 简化版
        《滴天髓》:"世为己，应为人，动则变。"
        
        评分维度:
        1. 爻位匹配(0-3分): 号码与爻位五行匹配度
        2. 世应加持(0-2分): 世爻位+2, 应爻位+1
        3. 动爻加持(0-2分): 动爻位+2
        4. 六亲权重(0-2分): 妻财>官鬼
        5. 历史频率(0-1分): 近20期出现频率
        6. 遗漏值(0-1分): 遗漏越久分值越高
        """
        month=date[1]; mw=MONTH_WX_STATE.get(month,{})
        yr={1:range(1,7),2:range(7,13),3:range(13,19),4:range(19,25),5:range(25,30),6:range(30,36)}
        lq_w={'妻财':1.0,'官鬼':0.8,'父母':0.6,'子孙':0.5,'兄弟':0.3,'无关':0.0}
        n=len(window)
        
        miss=[n]*35
        for i,(_,_,f,_) in enumerate(reversed(window)):
            for x in f: miss[x-1]=min(miss[x-1],i)
        
        freq_hist=[0.0]*35
        for i,(_,_,f,_) in enumerate(reversed(window[-20:])):
            wt=1.0-(i/20)*0.5
            for x in f: freq_hist[x-1]+=wt
        
        cw=hex_info['changing_wx']
        
        # 构建共现矩阵
        cooc = self.build_cooc_matrix(window)
        
        scored = []
        for n in range(1,36):
            nw=WX_F_REV.get(n,''); yp=None
            for y,r in yr.items():
                if n in r: yp=y; break
            if yp is None or not nw: continue
            
            s=0.0
            
            # 1. 爻位五行匹配(简化)
            if nw==hex_info['yao_wxs'][yp]: s+=3.0
            elif WX_SHENG.get(nw)==hex_info['yao_wxs'][yp] or WX_SHENG.get(hex_info['yao_wxs'][yp])==nw: s+=1.5
            
            # 2. 六亲权重
            s+=lq_w.get(hex_info['liuqin_yao'][yp],0)*2.0
            
            # 3. 世应动爻
            if yp==hex_info['shi']: s+=2.0
            if yp==hex_info['ying']: s+=1.0
            if yp==hex_info['gua']['dong_yao']: s+=2.0
            
            # 4. 变卦五行
            if nw==cw: s+=1.5
            
            # 5. 历史频率
            s+=freq_hist[n-1]*0.15
            
            # 6. 遗漏值
            miss_val=miss[n-1]
            if miss_val>0: s+=min(1.0, miss_val/15.0)*0.8
            
            # 7. 共现加分: 该号码在最近30期中的出现频率
            freq_30 = sum(1 for _,_,f,_ in window[-30:] if n in f)
            s+=freq_30*0.1
            
            scored.append((s, n, yp, nw))
        
        scored.sort(key=lambda x:-x[0])
        return scored, cooc

    def score_back_independent(self,window,date,hex_info):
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

    def pick_by_cooc(self, cooc, back_num, scored, exclude=set(), n_pick=5):
        """
        基于共现矩阵选号: 给定后区号码, 选共现频率高的前区号码
        《易经》:"观乎天文，以察时变。"
        """
        # 对于给定的后区号码, 获取与其共现频率最高的前区号码
        cooc_scores = {}
        for fn in range(1, 36):
            score = 0
            for bn in back_num:
                score += cooc[bn-1][fn-1]
            cooc_scores[fn] = score
        
        # 结合爻位评分和共现评分
        combined = []
        scored_dict = {n: s for s, n, yp, nw in scored}
        for n in range(1, 36):
            if n in exclude: continue
            cooc_score = cooc_scores.get(n, 0)
            yao_score = scored_dict.get(n, 0)
            # 共现评分归一化后加权
            combined.append((yao_score * 0.5 + cooc_score * 0.5, n))
        
        combined.sort(key=lambda x: -x[0])
        selected = [n for s, n in combined[:n_pick]]
        return sorted(selected)

    def pick_by_yao(self, scored, hex_info, offset, n_pick=5):
        """
        爻位优先选号 — 从爻位池中选
        《滴天髓》:"世为己，应为人。"
        """
        random.seed(42 + offset * 13 + offset * offset * 7)
        
        shi = hex_info['shi']; ying = hex_info['ying']
        dong = hex_info['gua']['dong_yao']
        
        priority = [shi, ying, dong]
        for cy in hex_info['cai_yaos']:
            if cy not in priority: priority.append(cy)
        for gy in hex_info['guan_yaos']:
            if gy not in priority: priority.append(gy)
        for y in range(1, 7):
            if y not in priority: priority.append(y)
        
        rot = offset % len(priority)
        priority = priority[rot:] + priority[:rot]
        
        # 按爻位分组
        yao_pool = {y: [] for y in range(1, 7)}
        for s, n, yp, nw in scored:
            if yp in yao_pool:
                yao_pool[yp].append((s, n))
        
        selected = []
        used_set = set()
        
        # 从每个优先级爻位取评分最高的号
        for yp in priority:
            if len(selected) >= n_pick: break
            pool = yao_pool.get(yp, [])
            pool.sort(key=lambda x: -x[0])
            for s, n in pool:
                if n not in used_set:
                    selected.append(n)
                    used_set.add(n)
                    break
        
        # 补充
        if len(selected) < n_pick:
            for s, n, yp, nw in scored:
                if n not in used_set:
                    selected.append(n)
                    used_set.add(n)
                    if len(selected) >= n_pick: break
        
        return sorted(selected[:n_pick])

    def pick_by_mixed(self, scored, cooc, back_pool, offset, hex_info, n_pick=5, hot_ratio=0.7):
        """
        混合选号 — 共现+爻位+反直觉
        """
        random.seed(42 + offset * 17 + offset * offset * 11)
        
        # 计算综合评分
        n = len(scored)
        scored_dict = {n: s for s, n, yp, nw in scored}
        
        # 共现评分: 对所有后区组合的平均
        cooc_avg = [0]*35
        for bp in back_pool[:10]:
            for fn in range(1, 36):
                for bn in bp:
                    cooc_avg[fn-1] += cooc[bn-1][fn-1]
        
        combined = []
        for s, n, yp, nw in scored:
            yao_score = s
            cooc_score = cooc_avg[n-1]
            total = yao_score * 0.4 + cooc_score * 0.6
            combined.append((total, n, yp, nw))
        
        combined.sort(key=lambda x: -x[0])
        
        # 选top hot_ratio比例的号, 然后补充冷号
        hot_count = int(n_pick * hot_ratio)
        cold_count = n_pick - hot_count
        
        selected = []
        used_set = set()
        
        # 热号: 从综合评分高的中选
        for total, n, yp, nw in combined[:20]:
            if len(selected) >= hot_count: break
            if n not in used_set:
                selected.append(n)
                used_set.add(n)
        
        # 冷号: 从遗漏值大的中选(反直觉)
        if cold_count > 0:
            # 遗漏值计算
            miss = [n]*35
            window = self.draws
            nw = len(window)
            for i,(_,_,f,_) in enumerate(reversed(window)):
                for x in f: miss[x-1]=min(miss[x-1],i)
            cold_candidates = sorted([(miss[n-1], n) for total, n, yp, nw in combined if n not in used_set], key=lambda x: -x[0])
            for m, n in cold_candidates:
                if len(selected) >= n_pick: break
                if n not in used_set:
                    selected.append(n)
                    used_set.add(n)
        
        # 补充
        if len(selected) < n_pick:
            for total, n, yp, nw in combined:
                if n not in used_set:
                    selected.append(n)
                    used_set.add(n)
                    if len(selected) >= n_pick: break
        
        return sorted(selected[:n_pick])

    def strategy_a(self, window, date, hex_info, scored, cooc, back_pool):
        """
        策略A(16注): 后区驱动 — 每个后区组合驱动不同的前区选择
        """
        tickets = []
        for idx in range(16):
            back = back_pool[idx % len(back_pool)]
            front = self.pick_by_cooc(cooc, back, scored, set(), 5)
            tickets.append({'front': front, 'back': back, 'strategy': f'V187-A{idx+1}'})
        return tickets

    def strategy_b(self, window, date, hex_info, scored, cooc, back_pool):
        """
        策略B(16注): 爻位优先 — 世应动爻位的热号
        """
        tickets = []
        for idx in range(16):
            front = self.pick_by_yao(scored, hex_info, 100 + idx, 5)
            back = back_pool[(16 + idx) % len(back_pool)]
            tickets.append({'front': front, 'back': back, 'strategy': f'V187-B{idx+1}'})
        return tickets

    def strategy_c(self, window, date, hex_info, scored, cooc, back_pool):
        """
        策略C(20注): 冷热混合 — 热号+冷号反直觉爆发
        """
        tickets = []
        for idx in range(20):
            if idx < 10:
                front = self.pick_by_mixed(scored, cooc, back_pool, 200 + idx, hex_info, 5, hot_ratio=0.8)
            else:
                front = self.pick_by_mixed(scored, cooc, back_pool, 300 + idx, hex_info, 5, hot_ratio=0.5)
            back = back_pool[(32 + idx) % len(back_pool)]
            tickets.append({'front': front, 'back': back, 'strategy': f'V187-C{idx+1}'})
        return tickets

    def predict(self, window, date, period, **kw):
        hi = self.analyze_hexagram(date)
        scored, cooc = self.build_yao_scored(window, date, hi)
        bp = self.score_back_independent(window, date, hi)
        ta = self.strategy_a(window, date, hi, scored, cooc, bp)
        tb = self.strategy_b(window, date, hi, scored, cooc, bp)
        tc = self.strategy_c(window, date, hi, scored, cooc, bp)
        return {'period': period, 'date': list(date), 'model': 'V187',
                'hexagram': hi['hexagram'], 'changing_hexagram': hi['changing_gua']['hexagram'],
                'tickets': (ta + tb + tc)[:52]}

    def analyze_hexagram(self,date):
        gua=qigua_spacetime(*date); uw=BAGUA_WX[gua['upper']]; lw=BAGUA_WX[gua['lower']]; gw=BAGUA_WX[gua['upper']]
        yw={1:lw,2:lw,3:uw,4:uw,5:uw,6:uw}; lq={}
        for i in range(1,7): lq[i]=get_liuqin(gw,yw[i])
        shi,ying=get_shi_ying(gua['upper'],gua['lower'],gua['dong_yao'])
        cai=[i for i,q in lq.items() if q=='妻财']
        guan=[i for i,q in lq.items() if q=='官鬼']
        cg=get_changing_hexagram(gua)
        return {'gua':gua,'yao_wxs':yw,'liuqin_yao':lq,'shi':shi,'ying':ying,'cai_yaos':cai,'guan_yaos':guan,'hexagram':gua['hexagram'],'gong_wx':gw,'changing_gua':cg,'changing_wx':BAGUA_WX[cg['upper']]}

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
            all_r.append({'period':per,'date':list(date),'actual_front':af,'actual_back':ab,'best_hits':(bf,bb),'best_prize':bpl,'best_prize_name':bpr,'has_prize':bpl>0,'has_3plus':h3,'has_back2':hb2,'front_hits':sum(t['front_hit_n'] for t in tr),'back_hits':sum(t['back_hit_n'] for t in tr),'tickets':tr,'hexagram':pred.get('hexagram','')})
        np_=len(all_r); af_=tfh/max(tt,1); ab_=tbh/max(tt,1)
        pc_={}
        for lv in range(1,10): pc_[str(lv)]=pc.get(lv,0)
        pc_['无奖']=np_-sum(pc.values())
        fh={str(k):sum(1 for r in all_r if r['best_hits'][0]==k) for k in range(6)}
        bh={str(k):sum(1 for r in all_r if r['best_hits'][1]==k) for k in range(3)}
        summary={'total_periods':np_,'total_tickets':tt,'avg_front_hits_per_ticket':round(af_,4),'avg_back_hits_per_ticket':round(ab_,4),'front_hit_period_distribution':fh,'back_hit_period_distribution':bh,'front3plus_tickets':f3t,'front4plus_tickets':f4t,'back2_tickets':b2t,'front3plus_back2_periods':f3b2,'prize_counts':pc_}
        return {'summary':summary,'results':all_r,'prize_counts':pc,'period_prizes':{}}


if __name__=='__main__':
    with open('/workspace/all_draws_extracted.json') as f: data=json.load(f)
    draws=[(d['period'],tuple(d['date']),d['front'],d['back']) for d in data]
    print(f"加载 {len(draws)} 期数据")
    p=DltV187(); p.load(draws)
    print("\n"+"="*70); print("V187 = 历史共现·后区驱动·深度重构模型"); print("="*70)
    print("策略A(16注): 后区驱动——每个后区组合驱动不同的前区"); print("策略B(16注): 爻位优先——世应动爻位的热号"); print("策略C(20注): 冷热混合——热号+冷号反直觉爆发"); print("52注/期 — 历史共现! 后区驱动! 回归本质!"); print("="*70)
    r=p.backtest()
    with open('/workspace/batch_v187_results.json','w',encoding='utf-8') as f: json.dump(r,f,ensure_ascii=False,indent=2)
    s=r['summary']
    print("\n"+"="*70); print("V187 关键指标"); print("="*70)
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
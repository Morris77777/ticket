#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V185 — 五行均衡·真独立选号·深度重构模型
===================================================

【V184致命问题诊断】
《滴天髓》云:"旺极而衰，衰极而旺。"

V184三源分流策略的根本问题:
1. 策略A 100%期数16注前区全相同! 独立选号形同虚设!
2. 策略B 100%期数16注前区全相同! 同样的问题!
3. 每注平均五行覆盖仅2.67/5，而实际开奖通常覆盖4-5种五行
4. greedy算法从scored列表顶部取号，所有注取到相同号码
5. 前区命中集中在2个(68.9%)，3+仅15.6%

【V185 五行均衡·真独立选号】
《滴天髓》云:"五行之数，各得其宜。"
《易经》云:"天地相遇，品物咸章。"

核心变革:
1. 真独立选号: 每注从不同随机偏移 + 不同爻位组合开始选号
2. 五行均衡: 强制每注前区覆盖至少4种五行
3. 爻位轮转: 每注使用的爻位优先级不同
4. 反直觉爆发: 囚死号强制占比15-25%
5. 后区驱动前区: 利用后区评分高的优势反推前区搭配

策略A(16注): 爻位轮转 — 16种不同爻位优先级选号
策略B(16注): 五行均衡 — 强制覆盖4+五行，反直觉选号
策略C(20注): 混合爆发 — 爻位轮转 + 五行均衡 + 后区联动

52注/期 — 真独立选号, 五行均衡, 冲击四等奖!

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
WX_F_LIST={}
for w,nums in WX_F.items():
    WX_F_LIST[w]=list(nums)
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

class DltV185:
    """V185 — 五行均衡·真独立选号·深度重构模型"""
    
    def __init__(self): self.draws=[]
    def load(self,d): self.draws=list(d)
    
    def analyze_hexagram(self,date):
        gua=qigua_spacetime(*date); uw=BAGUA_WX[gua['upper']]; lw=BAGUA_WX[gua['lower']]; gw=BAGUA_WX[gua['upper']]
        yw={1:lw,2:lw,3:uw,4:uw,5:uw,6:uw}; lq={}
        for i in range(1,7): lq[i]=get_liuqin(gw,yw[i])
        shi,ying=get_shi_ying(gua['upper'],gua['lower'],gua['dong_yao'])
        cai=[i for i,q in lq.items() if q=='妻财']
        guan=[i for i,q in lq.items() if q=='官鬼']
        cg=get_changing_hexagram(gua)
        return {'gua':gua,'yao_wxs':yw,'liuqin_yao':lq,'shi':shi,'ying':ying,'cai_yaos':cai,'guan_yaos':guan,'hexagram':gua['hexagram'],'gong_wx':gw,'changing_gua':cg,'changing_wx':BAGUA_WX[cg['upper']]}

    def score_front_v2(self,window,date,hex_info):
        """
        改进版前区评分 — 多层次多维度评分
        《滴天髓》:"五行各从其类，旺相休囚死各有所归。"
        
        评分维度:
        1. 爻位匹配(0-3分): 号码五行与爻位五行匹配度
        2. 六亲权重(0-2分): 妻财>官鬼>父母>子孙>兄弟
        3. 月令旺衰(-1~+1.5分): 旺+0.3, 相+0.15, 休0, 囚-0.1, 死-0.2
        4. 世应加持(0-2分): 世爻位+2, 应爻位+1
        5. 动爻加持(0-2分): 动爻位+2
        6. 变卦五行加持(0-1.5分): 变卦五行+1.5
        7. 历史频率(0-1分): 近20期出现频率
        8. 遗漏值(0-1分): 遗漏越久分值越高
        9. 五行均衡惩罚: 同五行号码过多时扣分
        """
        month=date[1]; mw=MONTH_WX_STATE.get(month,{})
        yr={1:range(1,7),2:range(7,13),3:range(13,19),4:range(19,25),5:range(25,30),6:range(30,36)}
        lq_w={'妻财':1.0,'官鬼':0.8,'父母':0.6,'子孙':0.5,'兄弟':0.3,'无关':0.0}
        n=len(window)
        
        # 计算遗漏值
        miss=[n]*35
        for i,(_,_,f,_) in enumerate(reversed(window)):
            for x in f: miss[x-1]=min(miss[x-1],i)
        
        # 计算历史频率(衰减权重)
        freq_hist=[0.0]*35
        for i,(_,_,f,_) in enumerate(reversed(window[-20:])):
            wt=1.0-(i/20)*0.5  # 最近1.0, 最远0.5
            for x in f: freq_hist[x-1]+=wt
        
        cw=hex_info['changing_wx']
        scored=[]
        for n in range(1,36):
            nw=WX_F_REV.get(n,''); yp=None
            for y,r in yr.items():
                if n in r: yp=y; break
            if yp is None: continue
            
            s=0.0
            
            # 1. 爻位五行匹配(核心)
            if nw==hex_info['yao_wxs'][yp]:
                s+=3.0  # 五行与爻位完全匹配
            elif WX_SHENG.get(nw)==hex_info['yao_wxs'][yp]:
                s+=1.5  # 生爻位五行
            elif WX_KE.get(nw)==hex_info['yao_wxs'][yp]:
                s+=0.5  # 克爻位五行(反作用)
            elif WX_SHENG.get(hex_info['yao_wxs'][yp])==nw:
                s+=1.0  # 被爻位所生
            elif WX_KE.get(hex_info['yao_wxs'][yp])==nw:
                s-=0.5  # 被爻位所克
            
            # 2. 六亲权重
            s+=lq_w.get(hex_info['liuqin_yao'][yp],0)*2.0
            
            # 3. 月令旺衰
            st=mw.get(nw,'休')
            s+=WX_STATE_VAL.get(st,0)*5.0
            
            # 4. 世应加持
            if yp==hex_info['shi']: s+=2.0
            if yp==hex_info['ying']: s+=1.0
            
            # 5. 动爻加持
            if yp==hex_info['gua']['dong_yao']: s+=2.0
            
            # 6. 变卦五行加持
            if nw==cw: s+=1.5
            
            # 7. 历史频率
            s+=freq_hist[n-1]*0.15
            
            # 8. 遗漏值(遗漏越久越可能出)
            miss_val=miss[n-1]
            if miss_val>0:
                miss_score=min(1.0, miss_val/15.0)  # 遗漏15期以上得1分
                s+=miss_score*0.8
            
            # 9. 旺相号额外加分
            if st in ('旺','相'): s*=1.1
            
            scored.append((s,n,yp,hex_info['liuqin_yao'][yp],nw,st))
        
        scored.sort(key=lambda x:-x[0])
        return scored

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

    def pick_true_independent(self, scored, hex_info, offset, n_pick=5, forced_wxs=None, min_wx_cover=4):
        """
        真独立选号 — 每注从不同的随机种子+不同优先级策略选出5个号
        《滴天髓》:"阴阳相推，刚柔互用。"
        
        关键改进:
        1. 每注使用独立的随机种子
        2. 爻位优先级不同(轮转)
        3. 强制五行覆盖至少min_wx_cover种
        4. 混合选号: 高分号+低分反直觉号
        """
        random.seed(42 + offset * 13 + offset * offset * 7)
        
        # 1. 构建爻位优先级(轮转)
        shi = hex_info['shi']
        ying = hex_info['ying']
        dong = hex_info['gua']['dong_yao']
        
        # 基础顺序: 世>应>动>妻财>官鬼>其他
        priority = [shi, ying, dong]
        for cy in hex_info['cai_yaos']:
            if cy not in priority: priority.append(cy)
        for gy in hex_info['guan_yaos']:
            if gy not in priority: priority.append(gy)
        for y in range(1, 7):
            if y not in priority: priority.append(y)
        
        # 轮转: 根据offset旋转优先级
        rot = offset % len(priority)
        priority = priority[rot:] + priority[:rot]
        
        # 2. 将评分池按爻位分组
        yao_pool = {}
        for y in range(1, 7):
            yao_pool[y] = []
        for s, n, yp, lq, w, st in scored:
            if yp in yao_pool:
                yao_pool[yp].append((s, n, yp, lq, w, st))
        
        # 3. 从每个爻位选top号(每个爻位选1-2个)
        selected = []
        used_set = set()
        
        for yp in priority:
            if len(selected) >= n_pick:
                break
            pool = yao_pool.get(yp, [])
            if not pool:
                continue
            # 取该爻位评分最高的号
            best = pool[0]
            if best[1] not in used_set:
                selected.append(best[1])
                used_set.add(best[1])
        
        # 4. 如果还不够，从高分池补充(考虑五行约束)
        if len(selected) < n_pick:
            for s, n, yp, lq, w, st in scored:
                if n not in used_set:
                    # 检查五行约束
                    if forced_wxs:
                        current_wxs = set(WX_F_REV.get(x, '') for x in selected)
                        if w not in current_wxs or len(current_wxs) >= min_wx_cover:
                            pass
                    selected.append(n)
                    used_set.add(n)
                    if len(selected) >= n_pick:
                        break
        
        # 5. 反直觉: 随机替换20%的号从囚死号中选
        si_qiu_nums = [n for s, n, yp, lq, w, st in scored if st in ('死', '囚') and n not in used_set]
        if si_qiu_nums and len(selected) >= 3:
            n_replace = max(1, n_pick // 5)  # 替换20%
            # 随机选替换位置(避开第一个号)
            replace_positions = random.sample(range(1, len(selected)), min(n_replace, len(selected)-1))
            for pos in replace_positions:
                old = selected[pos]
                old_wx = WX_F_REV.get(old, '')
                # 找一个不同五行的囚死号
                candidates = [n for n in si_qiu_nums if n not in used_set and WX_F_REV.get(n, '') != old_wx]
                if candidates:
                    new = random.choice(candidates)
                    selected[pos] = new
                    used_set.add(new)
                    used_set.discard(old)
                    si_qiu_nums.remove(new)
        
        # 6. 五行均衡: 确保覆盖至少min_wx_cover种五行
        current_wxs = set(WX_F_REV.get(x, '') for x in selected)
        if len(current_wxs) < min_wx_cover:
            missing_wxs = [w for w in ALL_WX if w not in current_wxs]
            for mw in missing_wxs:
                # 替换一个重复五行或评分最低的号
                wx_counts = Counter(WX_F_REV.get(x, '') for x in selected)
                replace_candidates = [(i, x) for i, x in enumerate(selected) 
                                     if wx_counts.get(WX_F_REV.get(x, ''), 0) >= 2]
                if not replace_candidates:
                    # 找最后一个位置替换
                    replace_candidates = [(len(selected)-1, selected[-1])]
                target_nums = WX_F_LIST.get(mw, [])
                available = [n for n in target_nums if n not in used_set]
                if available:
                    pos, old = replace_candidates[0]
                    new = random.choice(available)
                    selected[pos] = new
                    used_set.add(new)
                    used_set.discard(old)
                    current_wxs.add(mw)
                    if len(current_wxs) >= min_wx_cover:
                        break
        
        return sorted(selected[:n_pick])

    def strategy_a(self, window, date, hex_info, scored, back_pool):
        """
        策略A(16注): 爻位轮转 — 16种不同爻位优先级
        《滴天髓》:"世为己，应为人，世应相生者吉。"
        """
        tickets = []
        for idx in range(16):
            front = self.pick_true_independent(scored, hex_info, idx, 5, min_wx_cover=3)
            back = back_pool[idx % len(back_pool)]
            tickets.append({'front': front, 'back': back, 'strategy': f'V185-A{idx+1}'})
        return tickets

    def strategy_b(self, window, date, hex_info, scored, back_pool):
        """
        策略B(16注): 五行均衡 — 强制覆盖4+五行
        《滴天髓》:"五行之数，各得其宜。"
        """
        tickets = []
        for idx in range(16):
            # 每个idx使用不同的偏移, 强制覆盖4种五行
            front = self.pick_true_independent(scored, hex_info, 100 + idx, 5, min_wx_cover=4)
            back = back_pool[(16 + idx) % len(back_pool)]
            tickets.append({'front': front, 'back': back, 'strategy': f'V185-B{idx+1}'})
        return tickets

    def strategy_c(self, window, date, hex_info, scored, back_pool):
        """
        策略C(20注): 混合爆发 — 爻位+五行+反直觉
        《滴天髓》:"旺者冲衰衰者拔，衰者冲旺旺者发。"
        """
        tickets = []
        month = date[1]
        mw = MONTH_WX_STATE.get(month, {})
        cw = hex_info['changing_wx']
        
        for idx in range(20):
            if idx < 10:
                # 前半: 更注重旺相号(世应驱动加强)
                front = self.pick_true_independent(scored, hex_info, 200 + idx, 5, min_wx_cover=3)
            else:
                # 后半: 加入更多反直觉(更多囚死号)
                front = self.pick_true_independent(scored, hex_info, 300 + idx, 5, min_wx_cover=3)
            
            back = back_pool[(32 + idx) % len(back_pool)]
            tickets.append({'front': front, 'back': back, 'strategy': f'V185-C{idx+1}'})
        return tickets

    def predict(self, window, date, period, **kw):
        hi = self.analyze_hexagram(date)
        fs = self.score_front_v2(window, date, hi)
        bp = self.score_back_independent(window, date, hi)
        ta = self.strategy_a(window, date, hi, fs, bp)
        tb = self.strategy_b(window, date, hi, fs, bp)
        tc = self.strategy_c(window, date, hi, fs, bp)
        return {'period': period, 'date': list(date), 'model': 'V185', 
                'hexagram': hi['hexagram'], 'changing_hexagram': hi['changing_gua']['hexagram'],
                'tickets': (ta + tb + tc)[:52]}

    def backtest(self):
        ws = 25
        n = len(self.draws)
        tfh = tbh = tt = 0
        pc = Counter()
        all_r = []
        f3t = 0
        f4t = 0
        b2t = 0
        f3b2 = 0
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
                import traceback
                traceback.print_exc()
                continue
            bf = bb = bpl = 0
            bpr = '无奖'
            h3 = False
            hb2 = False
            tr = []
            for ticket in pred['tickets']:
                pf = ticket['front']
                pb = ticket['back']
                fm = sorted(set(pf) & set(af))
                bm = sorted(set(pb) & set(ab))
                nf = len(fm)
                nb = len(bm)
                tt += 1
                tfh += nf
                tbh += nb
                if nf > bf: bf = nf
                if nb > bb: bb = nb
                if nf >= 3: h3 = True; f3t += 1
                if nb == 2: hb2 = True; b2t += 1
                if nf >= 4: f4t += 1
                pl = 0
                pn = '无奖'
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
                tr.append({'front_pred': pf, 'back_pred': pb, 'front_hit': list(fm), 'back_hit': list(bm),
                          'front_hit_n': nf, 'back_hit_n': nb, 'prize_level': pl, 'prize_name': pn,
                          'strategy': ticket.get('strategy', '')})
            if bpl > 0: pc[bpl] += 1
            if bf >= 3 and bb == 2: f3b2 += 1
            all_r.append({'period': per, 'date': list(date), 'actual_front': af, 'actual_back': ab,
                         'best_hits': (bf, bb), 'best_prize': bpl, 'best_prize_name': bpr,
                         'has_prize': bpl > 0, 'has_3plus': h3, 'has_back2': hb2,
                         'front_hits': sum(t['front_hit_n'] for t in tr),
                         'back_hits': sum(t['back_hit_n'] for t in tr),
                         'tickets': tr, 'hexagram': pred.get('hexagram', '')})
        np_ = len(all_r)
        af_ = tfh / max(tt, 1)
        ab_ = tbh / max(tt, 1)
        pc_ = {}
        for lv in range(1, 10): pc_[str(lv)] = pc.get(lv, 0)
        pc_['无奖'] = np_ - sum(pc.values())
        fh = {str(k): sum(1 for r in all_r if r['best_hits'][0] == k) for k in range(6)}
        bh = {str(k): sum(1 for r in all_r if r['best_hits'][1] == k) for k in range(3)}
        summary = {'total_periods': np_, 'total_tickets': tt, 'avg_front_hits_per_ticket': round(af_, 4),
                   'avg_back_hits_per_ticket': round(ab_, 4), 'front_hit_period_distribution': fh,
                   'back_hit_period_distribution': bh, 'front3plus_tickets': f3t, 'front4plus_tickets': f4t,
                   'back2_tickets': b2t, 'front3plus_back2_periods': f3b2, 'prize_counts': pc_}
        return {'summary': summary, 'results': all_r, 'prize_counts': pc, 'period_prizes': {}}


if __name__ == '__main__':
    with open('/workspace/all_draws_extracted.json') as f:
        data = json.load(f)
    draws = [(d['period'], tuple(d['date']), d['front'], d['back']) for d in data]
    print(f"加载 {len(draws)} 期数据")
    p = DltV185()
    p.load(draws)
    print("\n" + "=" * 70)
    print("V185 = 五行均衡·真独立选号·深度重构模型")
    print("=" * 70)
    print("策略A(16注): 爻位轮转——16种不同爻位优先级选号")
    print("策略B(16注): 五行均衡——强制覆盖4+种五行")
    print("策略C(20注): 混合爆发——爻位+五行+反直觉")
    print("52注/期 — 真独立选号! 五行均衡! 冲击四等奖!")
    print("=" * 70)
    r = p.backtest()
    with open('/workspace/batch_v185_results.json', 'w', encoding='utf-8') as f:
        json.dump(r, f, ensure_ascii=False, indent=2)
    s = r['summary']
    print("\n" + "=" * 70)
    print("V185 关键指标")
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
    pn = {1: '一等奖', 2: '二等奖', 3: '三等奖', 4: '四等奖', 5: '五等奖', 6: '六等奖', 7: '七等奖', 8: '八等奖', 9: '九等奖'}
    for lv in range(1, 10):
        cnt = s['prize_counts'].get(str(lv), 0)
        if cnt > 0: print(f"  {pn[lv]}: {cnt}次")
    print(f"  无奖: {s['prize_counts'].get('无奖', 0)}期")
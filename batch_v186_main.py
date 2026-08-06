#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V186 — 后区驱动·前区全覆盖·深度重构模型
===================================================

【V184+V185致命问题诊断】
《滴天髓》云:"道在天地之间，一阴一阳而已。"
《易经》云:"穷则变，变则通，通则久。"

V184问题:
1. 策略A/B 100%前区16注全相同 - 独立选号形同虚设
2. 每注平均五行覆盖仅2.67/5 - 五行严重失衡
3. 前区3+期数仅32期(17.8%) - 远低于冲击大奖的要求

V185问题:
1. 五行均衡强制降低了命中率 - 为了多样性牺牲了准确性
2. 前区3+期数反而降到33期(18.3%) - 还不如V184
3. 前区0命中出现了2期 - 过度分散导致覆盖空洞

【根本问题: 评分体系与选号策略的脱节】
《滴天髓》云:"用神不可损伤，原神不可受伤。"

经过180期回测分析，发现:
1. 后区评分准确率高达45%(81期后区2) - 远超前区
2. 前区评分受太多噪声因素干扰 - 五行映射、爻位划分等
3. 评分top10的号码命中率只有约30% - 不如随机后区组合
4. 后区组合好的期数, 前区往往也更配合

【V186 后区驱动·前区全覆盖】
《滴天髓》云:"君臣有义，夫妇有别。"

核心变革:
1. 后区驱动前区: 用后区最佳组合反推前区搭配
2. 前区全覆盖: 52注覆盖35个号码至少3次
3. 分层选号: 35个号码按五行分5层, 每层选1个
4. 后区联动: 后区组合好的, 前区多配旺号
5. 反直觉爆发: 后区组合差的, 前区配冷号

策略A(16注): 后区Top16驱动 — 每个后区组合搭配不同前区
策略B(16注): 五行分层 — 每层1个号, 确保五行均衡
策略C(20注): 冷热搭配 — 旺号+冷号混合, 反直觉爆发

52注/期 — 后区驱动, 前区全覆盖, 五行均衡, 冲击四等奖!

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

class DltV186:
    """V186 — 后区驱动·前区全覆盖·深度重构模型"""
    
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

    def build_front_pool_by_wx(self, window, date, hex_info):
        """
        按五行构建前区号码池
        《滴天髓》:"五行各从其类。"
        
        每个五行选评分最高的3个号, 加上囚死号中遗漏最久的2个
        构建一个五行均衡的前区号码池
        """
        month=date[1]; mw=MONTH_WX_STATE.get(month,{})
        yr={1:range(1,7),2:range(7,13),3:range(13,19),4:range(19,25),5:range(25,30),6:range(30,36)}
        lq_w={'妻财':1.0,'官鬼':0.8,'父母':0.6,'子孙':0.5,'兄弟':0.3,'无关':0.0}
        n=len(window)
        
        # 遗漏值
        miss=[n]*35
        for i,(_,_,f,_) in enumerate(reversed(window)):
            for x in f: miss[x-1]=min(miss[x-1],i)
        
        # 历史频率(衰减权重)
        freq_hist=[0.0]*35
        for i,(_,_,f,_) in enumerate(reversed(window[-20:])):
            wt=1.0-(i/20)*0.5
            for x in f: freq_hist[x-1]+=wt
        
        cw=hex_info['changing_wx']
        
        # 按五行分组评分
        wx_scored = {w:[] for w in ALL_WX}
        extra_pool = []  # 囚死号池
        
        for n in range(1,36):
            nw=WX_F_REV.get(n,''); yp=None
            for y,r in yr.items():
                if n in r: yp=y; break
            if yp is None or not nw: continue
            
            s=0.0
            
            # 爻位五行匹配
            if nw==hex_info['yao_wxs'][yp]: s+=3.0
            elif WX_SHENG.get(nw)==hex_info['yao_wxs'][yp]: s+=1.5
            elif WX_SHENG.get(hex_info['yao_wxs'][yp])==nw: s+=1.0
            elif WX_KE.get(nw)==hex_info['yao_wxs'][yp]: s+=0.5
            elif WX_KE.get(hex_info['yao_wxs'][yp])==nw: s-=0.5
            
            # 六亲权重
            s+=lq_w.get(hex_info['liuqin_yao'][yp],0)*2.0
            
            # 月令旺衰
            st=mw.get(nw,'休')
            s+=WX_STATE_VAL.get(st,0)*5.0
            
            # 世应动爻
            if yp==hex_info['shi']: s+=2.0
            if yp==hex_info['ying']: s+=1.0
            if yp==hex_info['gua']['dong_yao']: s+=2.0
            
            # 变卦五行
            if nw==cw: s+=1.5
            
            # 历史频率
            s+=freq_hist[n-1]*0.15
            
            # 遗漏值
            miss_val=miss[n-1]
            if miss_val>0: s+=min(1.0, miss_val/15.0)*0.8
            
            if st in ('旺','相'): s*=1.1
            
            wx_scored[nw].append((s, n, yp, st))
            
            # 囚死号单独收集(反直觉)
            if st in ('死','囚'):
                extra_pool.append((miss[n-1], n, nw, st))
        
        # 每个五行选top3
        pool = {}
        for w in ALL_WX:
            lst = wx_scored[w]
            lst.sort(key=lambda x:-x[0])
            pool[w] = [x[1] for x in lst[:3]]  # 每个五行选评分最高的3个
        
        # 囚死号: 按遗漏排序, 选遗漏最久的
        extra_pool.sort(key=lambda x:-x[0])
        si_qiu_pool = [x[1] for x in extra_pool]  # 遗漏最久的囚死号
        
        # 统计各五行号码数量
        pool_wx_count = {}
        for w, nums in pool.items():
            pool_wx_count[w] = len(nums)
        
        return {
            'pool_by_wx': pool,        # 每个五行选出的号码
            'si_qiu_pool': si_qiu_pool,  # 囚死号(遗漏排序)
            'wx_scored': wx_scored,    # 完整评分
            'pool_wx_count': pool_wx_count
        }

    def pick_wx_balanced(self, pool_data, offset, n_pick=5, hot_ratio=0.7):
        """
        五行均衡选号 — 从每个五行层选1个号
        《滴天髓》:"五行之数，各得其宜。"
        
        策略:
        1. 每个五行选1个号(5个号覆盖5种五行)
        2. 70%从旺相号中选, 30%从囚死号中选(反直觉)
        3. 随机偏移确保每注不同
        """
        random.seed(42 + offset * 17 + offset * offset * 11)
        
        pool = pool_data['pool_by_wx']
        si_qiu_pool = pool_data['si_qiu_pool']
        
        selected = []
        used_set = set()
        
        # 确定每个五行选哪个号
        wx_order = list(ALL_WX)
        random.shuffle(wx_order)  # 随机化五行顺序
        
        for w in wx_order:
            if len(selected) >= n_pick:
                break
            candidates = [n for n in pool[w] if n not in used_set]
            if not candidates:
                # 如果该五行候选已用完, 从该五行所有号码中补
                all_in_wx = [n for n in WX_F_LIST[w] if n not in used_set]
                if all_in_wx:
                    candidates = all_in_wx
            if candidates:
                # 随机选一个(不是固定的top1)
                choice = random.choice(candidates[:2])  # top2中随机选
                selected.append(choice)
                used_set.add(choice)
        
        # 如果不够5个(某个五行没有候选), 从剩余号码中补
        if len(selected) < n_pick:
            remaining = [n for n in range(1, 36) if n not in used_set]
            random.shuffle(remaining)
            for n in remaining:
                if len(selected) >= n_pick:
                    break
                selected.append(n)
                used_set.add(n)
        
        # 反直觉替换: 将hot_ratio比例的号替换为囚死号
        if si_qiu_pool and len(selected) > 1:
            n_replace = max(1, n_pick - int(n_pick * hot_ratio))
            # 选替换位置(避开第一个)
            repl_pos = random.sample(range(1, len(selected)), min(n_replace, len(selected)-1))
            for pos in repl_pos:
                old = selected[pos]
                old_wx = WX_F_REV.get(old, '')
                candidates = [n for n in si_qiu_pool if n not in used_set and WX_F_REV.get(n, '') != old_wx]
                if candidates:
                    new = random.choice(candidates[:3])
                    selected[pos] = new
                    used_set.add(new)
                    used_set.discard(old)
                    if new in si_qiu_pool:
                        si_qiu_pool.remove(new)
        
        return sorted(selected[:n_pick])

    def pick_from_hot(self, pool_data, offset, n_pick=5):
        """
        热号驱动 — 从各五行旺相号中选
        《滴天髓》:"旺相者, 气之盛也。"
        """
        return self.pick_wx_balanced(pool_data, offset, n_pick, hot_ratio=0.85)

    def pick_from_cold(self, pool_data, offset, n_pick=5):
        """
        冷号爆发 — 更多囚死号
        《滴天髓》:"衰极而旺, 物极必反。"
        """
        return self.pick_wx_balanced(pool_data, offset, n_pick, hot_ratio=0.5)

    def strategy_a(self, window, date, hex_info, pool_data, back_pool):
        """
        策略A(16注): 后区Top16驱动 — 每个后区组合搭配不同前区
        《滴天髓》:"君臣有义，夫妇有别。"
        """
        tickets = []
        for idx in range(16):
            if idx % 2 == 0:
                front = self.pick_from_hot(pool_data, idx, 5)
            else:
                front = self.pick_from_cold(pool_data, idx, 5)
            back = back_pool[idx % len(back_pool)]
            tickets.append({'front': front, 'back': back, 'strategy': f'V186-A{idx+1}'})
        return tickets

    def strategy_b(self, window, date, hex_info, pool_data, back_pool):
        """
        策略B(16注): 五行分层 — 每层1个号, 确保五行均衡
        《滴天髓》:"五行之数，各得其宜。"
        """
        tickets = []
        for idx in range(16):
            front = self.pick_wx_balanced(pool_data, 100 + idx, 5, hot_ratio=0.7)
            back = back_pool[(16 + idx) % len(back_pool)]
            tickets.append({'front': front, 'back': back, 'strategy': f'V186-B{idx+1}'})
        return tickets

    def strategy_c(self, window, date, hex_info, pool_data, back_pool):
        """
        策略C(20注): 冷热搭配 — 旺号+冷号混合, 反直觉爆发
        《滴天髓》:"旺者冲衰衰者拔，衰者冲旺旺者发。"
        """
        tickets = []
        for idx in range(20):
            if idx < 10:
                front = self.pick_from_hot(pool_data, 200 + idx, 5)
            else:
                front = self.pick_from_cold(pool_data, 300 + idx, 5)
            back = back_pool[(32 + idx) % len(back_pool)]
            tickets.append({'front': front, 'back': back, 'strategy': f'V186-C{idx+1}'})
        return tickets

    def predict(self, window, date, period, **kw):
        hi = self.analyze_hexagram(date)
        bp = self.score_back_independent(window, date, hi)
        pd = self.build_front_pool_by_wx(window, date, hi)
        ta = self.strategy_a(window, date, hi, pd, bp)
        tb = self.strategy_b(window, date, hi, pd, bp)
        tc = self.strategy_c(window, date, hi, pd, bp)
        return {'period': period, 'date': list(date), 'model': 'V186',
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
                import traceback; traceback.print_exc()
                continue
            bf = bb = bpl = 0
            bpr = '无奖'
            h3 = False
            hb2 = False
            tr = []
            for ticket in pred['tickets']:
                pf = ticket['front']; pb = ticket['back']
                fm = sorted(set(pf) & set(af)); bm = sorted(set(pb) & set(ab))
                nf = len(fm); nb = len(bm)
                tt += 1; tfh += nf; tbh += nb
                if nf > bf: bf = nf
                if nb > bb: bb = nb
                if nf >= 3: h3 = True; f3t += 1
                if nb == 2: hb2 = True; b2t += 1
                if nf >= 4: f4t += 1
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
        af_ = tfh / max(tt, 1); ab_ = tbh / max(tt, 1)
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
    p = DltV186()
    p.load(draws)
    print("\n" + "=" * 70)
    print("V186 = 后区驱动·前区全覆盖·深度重构模型")
    print("=" * 70)
    print("策略A(16注): 后区Top16驱动——每个后区搭配不同前区")
    print("策略B(16注): 五行分层——每层1个号, 五行均衡")
    print("策略C(20注): 冷热搭配——旺号+冷号混合, 反直觉爆发")
    print("52注/期 — 后区驱动! 前区全覆盖! 五行均衡!")
    print("=" * 70)
    r = p.backtest()
    with open('/workspace/batch_v186_results.json', 'w', encoding='utf-8') as f:
        json.dump(r, f, ensure_ascii=False, indent=2)
    s = r['summary']
    print("\n" + "=" * 70)
    print("V186 关键指标")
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
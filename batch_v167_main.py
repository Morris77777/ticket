#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V167 — 双核动态·15注全覆盖冲奖模型
===================================================

【V163-V166复盘】

V163: 3核心共享 + 固定权重 → 前区4+=1, 前区3+后区2=2, 前区3+=27
V166: 动态权重 + 非线性放大 → 前区4+=0, 前区3+后区2=0, 前区3+=32

【V167 融合方案】

保留V163的3核心共享(已验证的前区4+能力)
采用V166的动态权重评分(已验证的前区3+能力)
增加注数到15注(比12注提升25%覆盖)

【策略设计】
  策略A(9注): 3核心(世爻+动爻+妻财) + 3辐射, 9种不同偏移
  策略B(6注): 2核心(世爻+动爻) + 4辐射, 覆盖不同维度

【15注/期 — 最大程度平衡精度与广度】

================================================================================
"""
import json, math, sys, random
from collections import Counter

WX_SHENG = {'金':'水','水':'木','木':'火','火':'土','土':'金'}
WX_KE    = {'金':'木','木':'土','土':'水','水':'火','火':'金'}
ALL_WX   = ['金','木','水','火','土']

BAGUA = {1:'乾',2:'兑',3:'离',4:'震',5:'巽',6:'坎',7:'艮',8:'坤'}
BAGUA_WX = {'乾':'金','兑':'金','离':'火','震':'木','巽':'木','坎':'水','艮':'土','坤':'土'}

WX_F = {'金':[7,8,17,18,27,28],'木':[1,2,11,12,21,22,31,32],'水':[9,10,19,20,29,30],'火':[3,4,13,14,23,24,33,34],'土':[5,6,15,16,25,26,35]}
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
for u, l, n in [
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
]: HEX_NAMES[(u, l)] = n


def get_hour_zhi(hour):
    return {23:1,0:1,1:2,2:2,3:3,4:3,5:4,6:4,7:5,8:5,9:6,10:6,11:7,12:7,13:8,14:8,15:9,16:9,17:10,18:10,19:11,20:11,21:12,22:12}.get(hour, 12)


def qigua_spacetime(year, month, day, hour=21):
    hz = get_hour_zhi(hour)
    up = (year+month+day)%8 or 8
    lo = (year+month+day+hz)%8 or 8
    dong = (year+month+day+hz)%6 or 6
    u_bg, l_bg = BAGUA[up], BAGUA[lo]
    return {'upper':u_bg,'lower':l_bg,'hexagram':HEX_NAMES.get((u_bg,l_bg),f'{u_bg}{l_bg}'),'dong_yao':dong}


def get_changing_hexagram(gua):
    bb = {'乾':7,'兑':6,'离':5,'震':4,'巽':3,'坎':2,'艮':1,'坤':0}
    br = {7:'乾',6:'兑',5:'离',4:'震',3:'巽',2:'坎',1:'艮',0:'坤'}
    u, l, d = bb[gua['upper']], bb[gua['lower']], gua['dong_yao']
    if d <= 3: l ^= 1<<(d-1)
    else: u ^= 1<<(d-4)
    nu, nl = br[u], br[l]
    return {'upper':nu,'lower':nl,'hexagram':HEX_NAMES.get((nu,nl),f'{nu}{nl}')}


def get_liuqin(gw, yw):
    if not gw or not yw: return '无关'
    if gw == yw: return '兄弟'
    if WX_SHENG.get(yw) == gw: return '父母'
    if WX_SHENG.get(gw) == yw: return '子孙'
    if WX_KE.get(yw) == gw: return '官鬼'
    if WX_KE.get(gw) == yw: return '妻财'
    return '无关'


def get_shi_ying(upper, lower, dong):
    if upper == lower: return 6, 3
    return dong, SHI_YING_MAP[dong]


# ============================
# V167 主模型
# ============================

class DltV167:
    """V167 — 双核动态·15注全覆盖"""

    def __init__(self):
        self.draws = []

    def load(self, draws):
        self.draws = list(draws)

    def analyze_hexagram(self, date):
        gua = qigua_spacetime(*date)
        u_wx = BAGUA_WX[gua['upper']]
        l_wx = BAGUA_WX[gua['lower']]
        gw = BAGUA_WX[gua['upper']]
        yw = {1:l_wx,2:l_wx,3:u_wx,4:u_wx,5:u_wx,6:u_wx}
        lq = {}
        for i in range(1,7): lq[i] = get_liuqin(gw, yw[i])
        shi, ying = get_shi_ying(gua['upper'], gua['lower'], gua['dong_yao'])
        cai = [i for i,q in lq.items() if q=='妻财']
        cg = get_changing_hexagram(gua)
        return {'gua':gua,'yao_wxs':yw,'liuqin_yao':lq,'shi':shi,'ying':ying,'cai_yaos':cai,'hexagram':gua['hexagram'],'gong_wx':gw,'changing_gua':cg,'changing_wx':BAGUA_WX[cg['upper']]}

    def score_v167(self, window, date, hex_info):
        """V167评分: 固定权重 + 月令增强"""
        month = date[1]
        mw = MONTH_WX_STATE.get(month, {})
        yao_ranges = {1:range(1,7),2:range(7,13),3:range(13,19),4:range(19,25),5:range(25,30),6:range(30,36)}
        lq_base = {'妻财':1.0,'官鬼':0.8,'父母':0.6,'子孙':0.5,'兄弟':0.3,'无关':0.0}
        scored = []
        for n in range(1,36):
            nw = WX_F_REV.get(n,'')
            yp = None
            for y,r in yao_ranges.items():
                if n in r: yp=y; break
            if yp is None: continue
            s = 0.0
            if nw == hex_info['yao_wxs'][yp]: s += 3.0
            s += lq_base.get(hex_info['liuqin_yao'][yp],0)*2.0
            if yp == hex_info['gua']['dong_yao']: s += 3.0
            if yp == hex_info['shi']: s += 2.0
            elif yp == hex_info['ying']: s += 1.5
            st = mw.get(nw,'休')
            s += WX_STATE_VAL.get(st,0)*5.0
            s += sum(1 for _,_,f,_ in window[-20:] if n in f)*0.2
            # 动态调节: 旺相增强
            if st in ('旺','相'): s *= 1.2
            # 变卦共振
            cr = '比和' if nw==hex_info['changing_wx'] else '生' if WX_SHENG.get(nw)==hex_info['changing_wx'] else '克' if WX_KE.get(nw)==hex_info['changing_wx'] else '其他'
            if cr == '比和': s += 2.0
            elif cr == '生': s += 1.5
            elif cr == '克': s += 1.0
            scored.append((s,n,yp,hex_info['liuqin_yao'][yp],nw))
        scored.sort(key=lambda x:-x[0])
        return scored

    def analyze_wx_field(self, month, window):
        mw = MONTH_WX_STATE.get(month, {})
        wp = {}
        for wx in ALL_WX:
            st = mw.get(wx,'休')
            wp[wx] = WX_STATE_VAL.get(st,0)
        wf = Counter()
        for _,_,f,_ in window[-30:]:
            for n in f:
                w = WX_F_REV.get(n,'')
                if w: wf[w]+=1
        tf = sum(wf.values()) or 1
        for wx in ALL_WX: wp[wx] += wf.get(wx,0)/tf*0.3
        sw = sorted(ALL_WX, key=lambda w:-wp[w])
        bw = [wx for wx in ALL_WX if WX_SHENG.get(wx)==sw[0]] or [sw[0]]
        return {'wx_power':wp,'sorted_wx':sw,'strongest_wx':sw[0],'back_wx1':bw[0],'back_wx2':sw[1] if len(sw)>1 else bw[0]}

    def pick_from_wx(self, wx, scored, exclude=set(), n_pick=1):
        cs = [n for s,n,yp,lq,w in scored if w==wx and n not in exclude]
        cd = {}
        for s,n,yp,lq,w in scored:
            if n in cs: cd[n]=s
        cs.sort(key=lambda x:-cd.get(x,0))
        r=[]
        for n in cs:
            if n not in exclude:
                r.append(n); exclude.add(n)
                if len(r)>=n_pick: break
        return r

    def predict_back(self, window, date, wx_field):
        month=date[1]; mw=MONTH_WX_STATE.get(month,{})
        b1,b2=wx_field['back_wx1'],wx_field['back_wx2']
        sc=[]
        for bp in ALL_BACK_PAIRS:
            x,y=bp; w1,w2=WX_B_REV.get(x,''),WX_B_REV.get(y,'')
            sc_=0
            if w1==b1: sc_+=15
            if w2==b2: sc_+=15
            if w1==b2: sc_+=8
            if w2==b1: sc_+=8
            sc_+=WX_STATE_VAL.get(mw.get(w1,'休'),0)*10
            sc_+=WX_STATE_VAL.get(mw.get(w2,'休'),0)*10
            sc_+=sum(1 for _,_,_,bk in window[-30:] if x in bk or y in bk)*0.5
            sc.append((sc_,list(bp)))
        sc.sort(key=lambda x:-x[0])
        bp_=[]
        us=set()
        for sc_,bp in sc:
            k=tuple(bp)
            if k not in us: us.add(k); bp_.append(bp)
            if len(bp_)>=15: break
        return bp_

    # ==================================================================
    # 策略A: 3核心 + 3辐射 (9注)
    # ==================================================================

    def strategy_a(self, window, date, hex_info, scored, wx_field, back_pool):
        shi=hex_info['shi']; dong=hex_info['gua']['dong_yao']; cai_yaos=hex_info['cai_yaos']
        sw=wx_field['sorted_wx']
        yb={}
        for y in range(1,7):
            for s,n,yp,lq,w in scored:
                if yp==y: yb[y]=n; break
        
        cores=[]; ec=set()
        if yb.get(shi) is not None: cores.append(yb[shi]); ec.add(yb[shi])
        if yb.get(dong) is not None and yb[dong] not in ec: cores.append(yb[dong]); ec.add(yb[dong])
        fc=False
        for cy in cai_yaos:
            if yb.get(cy) is not None and yb[cy] not in ec: cores.append(yb[cy]); ec.add(yb[cy]); fc=True; break
        if not fc:
            for s,n,yp,lq,w in scored:
                if n not in ec: cores.append(n); ec.add(n)
                if len(cores)>=3: break
        while len(cores)<3:
            for s,n,yp,lq,w in scored:
                if n not in ec: cores.append(n); ec.add(n); break
        
        # 9种辐射偏移
        rad_profiles = [
            [sw[0],sw[1],sw[2]],
            [sw[0],sw[0],sw[1]],
            [sw[1],sw[0],sw[2]],
            [sw[0],sw[2],sw[1]],
            [sw[1],sw[2],sw[0]],
            [sw[2],sw[0],sw[1]],
            [sw[0],sw[0],sw[0]],
            [sw[1],sw[1],sw[0]],
            [sw[0],sw[1],sw[1]],
        ]
        
        tickets=[]; used=set()
        for idx in range(9):
            front=list(cores); exc=set(ec)
            rads=[]
            for rwx in rad_profiles[idx]:
                pk=self.pick_from_wx(rwx,scored,exc,1)
                if pk: rads.extend(pk)
            tf=list(front)+list(rads)
            if len(tf)<5:
                for s,n,yp,lq,w in scored:
                    if n not in tf: tf.append(n)
                    if len(tf)>=5: break
            front=sorted(tf[:5])
            back=back_pool[idx%len(back_pool)]
            k=(tuple(front),tuple(back))
            if k not in used: used.add(k); tickets.append({'front':front,'back':back,'strategy':f'V167-A{idx+1}'})
        return tickets

    # ==================================================================
    # 策略B: 2核心 + 4辐射 (6注)
    # ==================================================================

    def strategy_b(self, window, date, hex_info, scored, wx_field, back_pool):
        shi=hex_info['shi']; dong=hex_info['gua']['dong_yao']; sw=wx_field['sorted_wx']
        month=date[1]; mw=MONTH_WX_STATE.get(month,{})
        
        yb={}
        for y in range(1,7):
            for s,n,yp,lq,w in scored:
                if yp==y: yb[y]=n; break
        
        # 遗漏
        n=len(window)
        miss=[n]*35
        for i,(_,_,f,_) in enumerate(reversed(window)):
            for x in f: miss[x-1]=min(miss[x-1],i)
        ms=[]
        for i in range(35):
            mv=miss[i]
            ms_=0.5 if mv<=3 else 1.5 if mv<=8 else 3.0 if mv<=15 else 5.0 if mv<=25 else 7.0
            ms.append((ms_,i+1))
        ms.sort(key=lambda x:-x[0])
        
        # 热号
        hot=[0.0]*35
        for i,(_,_,f,_) in enumerate(reversed(window)):
            wt=1.0-i/max(n,1)
            for x in f: hot[x-1]+=wt*2
        
        tickets=[]; used=set()
        
        for idx in range(6):
            exc=set(); cores=[]
            if yb.get(shi) is not None: cores.append(yb[shi]); exc.add(yb[shi])
            if yb.get(dong) is not None and yb[dong] not in exc: cores.append(yb[dong]); exc.add(yb[dong])
            if len(cores)<2:
                for s,n,yp,lq,w in scored:
                    if n not in exc: cores.append(n); exc.add(n)
                    if len(cores)>=2: break
            
            if idx==0: rad_wxs=sw[:4]
            elif idx==1: rad_wxs=[sw[0],sw[0],sw[1],sw[2]]
            elif idx==2: # 遗漏辅助
                mt=[n for _,n in ms[:20]]
                mwxs=set()
                for mn in mt:
                    w=WX_F_REV.get(mn,'')
                    if w: mwxs.add(w)
                rad_wxs=list(mwxs)[:4]
                if len(rad_wxs)<4: rad_wxs=sw[:4]
            elif idx==3: # 热号辅助
                ht=[i+1 for i in sorted(range(35),key=lambda x:-hot[x])[:20]]
                hwxs=set()
                for hn in ht:
                    w=WX_F_REV.get(hn,'')
                    if w: hwxs.add(w)
                rad_wxs=list(hwxs)[:4]
                if len(rad_wxs)<4: rad_wxs=sw[:4]
            elif idx==4: # 变卦辅助
                cw=hex_info['changing_wx']
                cwxs=[cw]
                for wx in ALL_WX:
                    if WX_SHENG.get(wx)==cw: cwxs.append(wx)
                rad_wxs=cwxs[:4]
            else: # 旺相辅助
                wwxs=[wx for wx,st in mw.items() if st in ('旺','相')]
                rad_wxs=wwxs[:4]
                if len(rad_wxs)<4: rad_wxs=sw[:4]
            
            rads=[]
            for rwx in rad_wxs[:4]:
                pk=self.pick_from_wx(rwx,scored,exc,1)
                if pk: rads.extend(pk)
            
            front=list(cores)+list(rads)
            if len(front)<5:
                for s,n,yp,lq,w in scored:
                    if n not in front: front.append(n)
                    if len(front)>=5: break
            front=sorted(front[:5])
            back=back_pool[(9+idx)%len(back_pool)]
            k=(tuple(front),tuple(back))
            if k not in used: used.add(k); tickets.append({'front':front,'back':back,'strategy':f'V167-B{idx+1}'})
        return tickets

    # ==================================================================
    # 主预测
    # ==================================================================

    def predict(self, window, date, period, **kw):
        hi=self.analyze_hexagram(date)
        sc=self.score_v167(window,date,hi)
        wf=self.analyze_wx_field(date[1],window)
        bp=self.predict_back(window,date,wf)
        ta=self.strategy_a(window,date,hi,sc,wf,bp)
        tb=self.strategy_b(window,date,hi,sc,wf,bp)
        return {'period':period,'date':list(date),'model':'V167','hexagram':hi['hexagram'],'changing_hexagram':hi['changing_gua']['hexagram'],'tickets':(ta+tb)[:15]}

    def backtest(self):
        ws=25; n=len(self.draws)
        tfh=tbh=tt=0; pc=Counter(); all_r=[]
        f3t=0; f4t=0; b2t=0; f3b2=0
        for i in range(ws,n):
            w=self.draws[:i]; t=self.draws[i]; per,date,af,ab=t
            sys.stdout.write(f"  {per}..."); sys.stdout.flush()
            try:
                pred=self.predict(w,date,per)
            except Exception as e:
                print(f"  {per} 错误: {e}"); import traceback; traceback.print_exc(); continue
            bf=bb=bpl=0; bpr='无奖'; h3=False; hb2=False; tr=[]
            for ticket in pred['tickets']:
                pf=ticket['front']; pb=ticket['back']
                fm=sorted(set(pf)&set(af)); bm=sorted(set(pb)&set(ab))
                nf=len(fm); nb=len(bm)
                tt+=1; tfh+=nf; tbh+=nb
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
        np_=len(all_r)
        af_=tfh/max(tt,1); ab_=tbh/max(tt,1)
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
    p=DltV167(); p.load(draws)
    print("\n"+"="*70); print("V167 回测开始"); print("="*70)
    print("V167 = 双核动态·15注全覆盖")
    print("策略A(9注): 3核心 + 3辐射, 9种偏移")
    print("策略B(6注): 2核心 + 4辐射, 遗漏/热号/变卦/旺相")
    print("="*70)
    r=p.backtest()
    with open('/workspace/batch_v167_results.json','w',encoding='utf-8') as f: json.dump(r,f,ensure_ascii=False,indent=2)
    s=r['summary']
    print("\n"+"="*70); print("V167 关键指标"); print("="*70)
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
    print()
    print("三+等奖及以上合计:",sum(v for k,v in s['prize_counts'].items() if k.isdigit() and int(k)<=4))
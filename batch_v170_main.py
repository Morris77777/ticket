#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V170 — 四象归一·聚气冲奖模型
===================================================

【V169复盘】
V169(20注分源): 前区3+=70注(7期), 前区4+=3注, 后区2=59注, 前3后2=1期
  突破: 首次实现前后区同时命中(六等奖1次)
  瓶颈: 前区4+从5降至3, 仍无四等奖(前4+后2)和三等奖(前5+后0)

【核心矛盾分析】
《滴天髓》云："四象之气，各有所归"
前区命中率已足够(前3+70注)，但集中度不够(前4+仅3注)
后区命中率很好(后2=59注)，但与前区交集太少(仅1期)

【V170 四象归一】
1. 前区四象评分: 世爻(主)+动爻(动)+妻财(财)+官鬼(官)
   → 非线性旺衰放大: 旺×1.3, 相×1.2
   → 增加核心集中度, 提升前区4+命中

2. 后区三才联动: 应爻(天)+变卦(地)+月令(人)
   → 新增前后区五行共振
   → 前区旺相五行反馈后区

3. 30注/期: 15核心聚焦 + 15全域覆盖
   → 策略A: 3核心(世+动+妻) + 2辐射(四象评分精选)
   → 策略B: 2核心(世+动) + 3辐射(遗漏+热号+变卦驱动)

4. 前后区联动配对:
   → 前区组合 → 前后区五行共振匹配最佳后区
   → 确保前区最可能的同时后区也最可能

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

class DltV170:
    """V170 — 四象归一·聚气冲奖模型"""
    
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

    def score_front_quad(self,window,date,hex_info):
        """
        前区四象评分: 世爻+动爻+妻财+官鬼
        特点: 非线性旺衰放大, 增加核心集中度
        """
        month=date[1]; mw=MONTH_WX_STATE.get(month,{})
        yr={1:range(1,7),2:range(7,13),3:range(13,19),4:range(19,25),5:range(25,30),6:range(30,36)}
        lq_w={'妻财':1.0,'官鬼':0.8,'父母':0.6,'子孙':0.5,'兄弟':0.3,'无关':0.0}
        scored=[]
        for n in range(1,36):
            nw=WX_F_REV.get(n,''); yp=None
            for y,r in yr.items():
                if n in r: yp=y; break
            if yp is None: continue
            s=0.0
            
            # 1. 爻位五行匹配
            if nw==hex_info['yao_wxs'][yp]: s+=3.0
            
            # 2. 六亲权重
            lq=hex_info['liuqin_yao'][yp]
            s+=lq_w.get(lq,0)*2.0
            
            # 3. 动爻 + 世爻 (核心集中)
            if yp==hex_info['gua']['dong_yao']: s+=3.0
            if yp==hex_info['shi']: s+=2.0
            if yp==hex_info['ying']: s+=1.0
            
            # 4. 非线性旺衰放大: 旺×1.3, 相×1.2
            st=mw.get(nw,'休')
            wx_mult=1.0
            if st=='旺': wx_mult=1.3
            elif st=='相': wx_mult=1.2
            s+=WX_STATE_VAL.get(st,0)*5.0*wx_mult
            
            # 5. 历史频率(弱权重)
            s+=sum(1 for _,_,f,_ in window[-20:] if n in f)*0.2
            
            scored.append((s,n,yp,lq,nw,st))
        scored.sort(key=lambda x:-x[0])
        return scored
    
    def score_back_three(self,window,date,hex_info,front_wx_profile=None):
        """
        后区三才评分: 应爻(天)+变卦(地)+月令(人)
        新增: 前后区五行共振(前区旺相五行反馈后区)
        """
        month=date[1]; mw=MONTH_WX_STATE.get(month,{})
        ying=hex_info['ying']; changing_wx=hex_info['changing_wx']
        ying_wx=hex_info['yao_wxs'][ying]
        
        # 前区旺相五行 → 后区共振
        front_wang_xiang=set()
        if front_wx_profile:
            for wx,st in front_wx_profile.items():
                if st in ('旺','相'): front_wang_xiang.add(wx)
        
        scored=[]
        for bp in ALL_BACK_PAIRS:
            b1,b2=bp; w1,w2=WX_B_REV.get(b1,''),WX_B_REV.get(b2,'')
            s=0.0
            
            # 特征1: 应爻五行(天)
            bc1=get_wuxing_relation(ying_wx,w1) if w1 and ying_wx else '无关'
            bc2=get_wuxing_relation(ying_wx,w2) if w2 and ying_wx else '无关'
            bc_scores={'比和':10,'生':8,'被生':6,'克':5,'被克':3,'无关':0}
            s+=bc_scores.get(bc1,0); s+=bc_scores.get(bc2,0)
            
            # 特征2: 变卦五行(地)
            cc1=get_wuxing_relation(changing_wx,w1) if w1 and changing_wx else '无关'
            cc2=get_wuxing_relation(changing_wx,w2) if w2 and changing_wx else '无关'
            s+=bc_scores.get(cc1,0)*0.8; s+=bc_scores.get(cc2,0)*0.8
            
            # 特征3: 月令旺衰(人)
            s+=WX_STATE_VAL.get(mw.get(w1,'休'),0)*18
            s+=WX_STATE_VAL.get(mw.get(w2,'休'),0)*18
            
            # 特征4: 前后区五行共振(新增)
            if w1 in front_wang_xiang: s+=6
            if w2 in front_wang_xiang: s+=6
            
            # 特征5: 后区内部五行生克
            if w1 and w2:
                rel=get_wuxing_relation(w1,w2)
                if rel=='比和': s+=6
                elif rel in ('生','被生'): s+=4
            
            # 特征6: 历史频率
            freq=sum(1 for _,_,_,bk in window[-30:] if b1 in bk or b2 in bk)
            s+=freq*0.5
            
            # 特征7: 上期延续
            if len(window)>0 and window[-1][3]:
                if b1 in window[-1][3]: s+=2
                if b2 in window[-1][3]: s+=2
            
            scored.append((s,list(bp)))
        scored.sort(key=lambda x:-x[0])
        return [bp for _,bp in scored[:30]]
    
    def analyze_wx_field(self,month,window):
        mw=MONTH_WX_STATE.get(month,{}); wp={}
        for wx in ALL_WX: wp[wx]=WX_STATE_VAL.get(mw.get(wx,'休'),0)
        wf=Counter()
        for _,_,f,_ in window[-30:]:
            for n in f:
                w=WX_F_REV.get(n,'')
                if w: wf[w]+=1
        tf=sum(wf.values()) or 1
        for wx in ALL_WX: wp[wx]+=wf.get(wx,0)/tf*0.3
        sw=sorted(ALL_WX,key=lambda w:-wp[w])
        bw=[wx for wx in ALL_WX if WX_SHENG.get(wx)==sw[0]] or [sw[0]]
        return {'wx_power':wp,'sorted_wx':sw,'strongest_wx':sw[0],'back_wx1':bw[0],'back_wx2':sw[1] if len(sw)>1 else bw[0]}
    
    def pick_from_wx(self,wx,scored,exclude=set(),n_pick=1):
        cs=[n for s,n,yp,lq,w,st in scored if w==wx and n not in exclude]
        cd={}
        for s,n,yp,lq,w,st in scored:
            if n in cs: cd[n]=s
        cs.sort(key=lambda x:-cd.get(x,0))
        r=[]
        for n in cs:
            if n not in exclude: r.append(n); exclude.add(n)
            if len(r)>=n_pick: break
        return r
    
    def match_back_to_front(self,front,window,month,hex_info,back_pool):
        """前后区联动配对: 前区组合 → 五行共振匹配最佳后区(返回15个)"""
        mw=MONTH_WX_STATE.get(month,{})
        fwxs=Counter()
        for n in front:
            w=WX_F_REV.get(n,'')
            if w: fwxs[w]+=1
        top_fwx=[w for w,_ in fwxs.most_common(3)]
        
        scored=[]
        for bp in back_pool:
            b1,b2=bp; w1,w2=WX_B_REV.get(b1,''),WX_B_REV.get(b2,'')
            s=0.0
            
            # 前区旺相五行共振
            for fwx in top_fwx:
                st=mw.get(fwx,'休')
                if st in ('旺','相'):
                    if w1==fwx: s+=8
                    if w2==fwx: s+=8
                    if WX_SHENG.get(w1)==fwx: s+=5
                    if WX_SHENG.get(w2)==fwx: s+=5
            
            # 历史共现
            cocount=sum(1 for _,_,f,bk in window[-50:] if any(n in f for n in front) and (b1 in bk or b2 in bk))
            s+=cocount*2.0
            
            # 变卦共振
            cw=hex_info['changing_wx']
            if w1==cw: s+=5
            if w2==cw: s+=5
            if WX_SHENG.get(w1)==cw: s+=3
            if WX_SHENG.get(w2)==cw: s+=3
            
            scored.append((s,list(bp)))
        scored.sort(key=lambda x:-x[0])
        return [bp for _,bp in scored[:15]]
    
    def strategy_a(self,window,date,hex_info,scored,wx_field,back_pool):
        """
        策略A: 3核心(世+动+妻) + 2辐射(四象评分精选) → 15注
        核心: 世爻+动爻+妻财 三核聚气
        辐射: 从四象评分中选旺相五行
        """
        shi=hex_info['shi']; dong=hex_info['gua']['dong_yao']; cai_yaos=hex_info['cai_yaos']
        sw=wx_field['sorted_wx']; month=date[1]; mw=MONTH_WX_STATE.get(month,{})
        
        yb={}
        for y in range(1,7):
            for s,n,yp,lq,w,st in scored:
                if yp==y: yb[y]=n; break
        
        cores=[]; ec=set()
        if yb.get(shi) is not None: cores.append(yb[shi]); ec.add(yb[shi])
        if yb.get(dong) is not None and yb[dong] not in ec: cores.append(yb[dong]); ec.add(yb[dong])
        fc=False
        for cy in cai_yaos:
            if yb.get(cy) is not None and yb[cy] not in ec: cores.append(yb[cy]); ec.add(yb[cy]); fc=True; break
        if not fc:
            for s,n,yp,lq,w,st in scored:
                if n not in ec: cores.append(n); ec.add(n)
                if len(cores)>=3: break
        while len(cores)<3:
            for s,n,yp,lq,w,st in scored:
                if n not in ec: cores.append(n); ec.add(n); break
        
        # 旺相五行列表
        wang_xiang_wxs=[wx for wx,st in mw.items() if st in ('旺','相')]
        if not wang_xiang_wxs: wang_xiang_wxs=sw[:2]
        
        rad_profiles=[]
        for i in range(15):
            profile=[]
            for j in range(2):
                wx_idx=(i*2+j)%len(wang_xiang_wxs)
                profile.append(wang_xiang_wxs[wx_idx])
            rad_profiles.append(profile)
        
        tickets=[]
        for idx in range(15):
            front=list(cores); exc=set(ec); rads=[]
            for rwx in rad_profiles[idx]:
                pk=self.pick_from_wx(rwx,scored,exc,1)
                if pk: rads.extend(pk)
            tf=list(front)+list(rads)
            if len(tf)<5:
                for s,n,yp,lq,w,st in scored:
                    if n not in tf: tf.append(n)
                    if len(tf)>=5: break
            front=sorted(tf[:5])
            
            # 联动配对: 用不同偏移的后区
            best_backs=self.match_back_to_front(front,window,date[1],hex_info,back_pool)
            back=best_backs[idx%len(best_backs)]
            tickets.append({'front':front,'back':back,'strategy':f'V170-A{idx+1}'})
        return tickets
    
    def strategy_b(self,window,date,hex_info,scored,wx_field,back_pool):
        """
        策略B: 2核心(世+动) + 3辐射(遗漏+热号+变卦驱动) → 15注
        辐射从多维度选号, 增加覆盖
        """
        shi=hex_info['shi']; dong=hex_info['gua']['dong_yao']; sw=wx_field['sorted_wx']; month=date[1]
        mw=MONTH_WX_STATE.get(month,{})
        
        yb={}
        for y in range(1,7):
            for s,n,yp,lq,w,st in scored:
                if yp==y: yb[y]=n; break
        
        # 遗漏值计算
        n=len(window)
        miss=[n]*35
        for i,(_,_,f,_) in enumerate(reversed(window)):
            for x in f: miss[x-1]=min(miss[x-1],i)
        miss_scores=[]
        for i in range(35):
            mv=miss[i]
            ms_=0.5 if mv<=3 else 1.5 if mv<=8 else 3.0 if mv<=15 else 5.0 if mv<=25 else 7.0
            miss_scores.append((ms_,i+1))
        miss_scores.sort(key=lambda x:-x[0])
        
        # 热号计算
        hot=[0.0]*35
        for i,(_,_,f,_) in enumerate(reversed(window)):
            wt=1.0-i/max(n,1)
            for x in f: hot[x-1]+=wt*2
        hot_scores=[(hot[i],i+1) for i in range(35)]
        hot_scores.sort(key=lambda x:-x[0])
        
        tickets=[]
        for idx in range(15):
            exc=set(); cores=[]
            if yb.get(shi) is not None: cores.append(yb[shi]); exc.add(yb[shi])
            if yb.get(dong) is not None and yb[dong] not in exc: cores.append(yb[dong]); exc.add(yb[dong])
            if len(cores)<2:
                for s,n,yp,lq,w,st in scored:
                    if n not in exc: cores.append(n); exc.add(n)
                    if len(cores)>=2: break
            
            # 不同注使用不同辐射策略
            rads=[]
            if idx%3==0:
                # 遗漏补缺
                for _,mn in miss_scores[:20]:
                    w=WX_F_REV.get(mn,'')
                    if w and mn not in exc:
                        rads.append(mn); exc.add(mn)
                        if len(rads)>=3: break
            elif idx%3==1:
                # 热号追踪
                for hn in [h[1] for h in hot_scores[:20]]:
                    w=WX_F_REV.get(hn,'')
                    if w and hn not in exc:
                        rads.append(hn); exc.add(hn)
                        if len(rads)>=3: break
            else:
                # 变卦驱动
                cw=hex_info['changing_wx']
                for s,n,yp,lq,w,st in scored:
                    if w==cw and n not in exc:
                        rads.append(n); exc.add(n)
                        if len(rads)>=3: break
                if len(rads)<3:
                    for s,n,yp,lq,w,st in scored:
                        if n not in exc:
                            rads.append(n); exc.add(n)
                            if len(rads)>=3: break
            
            front=list(cores)+list(rads)
            if len(front)<5:
                for s,n,yp,lq,w,st in scored:
                    if n not in front: front.append(n)
                    if len(front)>=5: break
            front=sorted(front[:5])
            
            best_backs=self.match_back_to_front(front,window,date[1],hex_info,back_pool)
            back=best_backs[idx%len(best_backs)]
            tickets.append({'front':front,'back':back,'strategy':f'V170-B{idx+1}'})
        return tickets
    
    def predict(self,window,date,period,**kw):
        hi=self.analyze_hexagram(date)
        fs=self.score_front_quad(window,date,hi)
        
        # 前区旺相五行profile → 后区共振
        month=date[1]; mw=MONTH_WX_STATE.get(month,{})
        front_wx_profile={wx: mw.get(wx,'休') for wx in ALL_WX}
        
        wf=self.analyze_wx_field(date[1],window)
        bp=self.score_back_three(window,date,hi,front_wx_profile)
        ta=self.strategy_a(window,date,hi,fs,wf,bp)
        tb=self.strategy_b(window,date,hi,fs,wf,bp)
        return {'period':period,'date':list(date),'model':'V170','hexagram':hi['hexagram'],'changing_hexagram':hi['changing_gua']['hexagram'],'tickets':(ta+tb)[:30]}
    
    def backtest(self):
        ws=25; n=len(self.draws); tfh=tbh=tt=0; pc=Counter(); all_r=[]; f3t=0; f4t=0; b2t=0; f3b2=0
        for i in range(ws,n):
            w=self.draws[:i]; t=self.draws[i]; per,date,af,ab=t
            sys.stdout.write(f"  {per}..."); sys.stdout.flush()
            try: pred=self.predict(w,date,per)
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
    p=DltV170(); p.load(draws)
    print("\n"+"="*70); print("V170 = 四象归一·聚气冲奖模型"); print("="*70)
    print("前区: 四象评分(世爻+动爻+妻财+官鬼) + 非线性旺衰放大"); print("后区: 三才联动(应爻+变卦+月令) + 前后区五行共振")
    print("策略A(15注): 3核心 + 2辐射(四象评分精选) + 联动配对"); print("策略B(15注): 2核心 + 3辐射(遗漏+热号+变卦) + 联动配对"); print("="*70)
    r=p.backtest()
    with open('/workspace/batch_v170_results.json','w',encoding='utf-8') as f: json.dump(r,f,ensure_ascii=False,indent=2)
    s=r['summary']
    print("\n"+"="*70); print("V170 关键指标"); print("="*70)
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
    pn={1:'一等奖',2:'二等奖',3:'二等奖',4:'四等奖',5:'五等奖',6:'六等奖',7:'七等奖',8:'八等奖',9:'九等奖'}
    for lv in range(1,10):
        cnt=s['prize_counts'].get(str(lv),0)
        if cnt>0: print(f"  {pn[lv]}: {cnt}次")
    print(f"  无奖: {s['prize_counts'].get('无奖',0)}期")
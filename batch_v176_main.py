#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V176 — 五行共振·全联动冲奖模型
===================================================

【V175复盘】
V175(36混合联动): 前4+=5注, 后区2=91注, 前3后2=10期, 五等奖1次
  问题: 前后区仍未在同一注上同时爆发
  五等奖: 前4后1(差一个后区)
  六等奖: 前3后2(差一个前区)
  
【核心矛盾】
独立后区 → 后区2高(91注)但前区4+与后区2不在同一注
联动后区 → 前区4+出现但后区2被压制(从91降至17)

【V176 五行共振——全联动】
《滴天髓》云:"五行生克，各有其序；阴阳相济，方成造化。"

前区为阳主动，后区为阴主静
阴阳相济之道: 前区号码的五行分布 → 后区五行共振匹配

1. 全联动架构: 所有36注都使用前后区联动(不再有独立后区)
2. 五行共振匹配: 前区号码的五行分布直接驱动后区匹配
   - 前区旺相五行 → 后区优先选该五行
   - 前区五行生扶 → 后区选生扶五行
   - 前区五行被克 → 后区避开被克五行
3. 多维度共振:
   - 旺相共振: 前区旺相五行→后区匹配
   - 动爻共振: 动爻五行→后区匹配
   - 历史共现共振: 前区后区历史共现
4. 后区多样性: 每个前区组合匹配多个不同后区(偏移量)

策略A(12注): 旋转核心(3核心) + 旺相五行共振后区
策略B(12注): 旋转核心(2核心) + 遗漏/热号 + 动爻五行共振后区
策略C(12注): 旋转核心(3核心) + 变卦驱动 + 历史共现共振后区

24注/期 — 全部使用前后区联动, 冲击四等奖(前4后2)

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

class DltV176:
    """V176 — 五行共振·全联动冲奖模型"""
    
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

    def score_front(self,window,date,hex_info):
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
            if nw==hex_info['yao_wxs'][yp]: s+=3.0
            s+=lq_w.get(hex_info['liuqin_yao'][yp],0)*2.0
            if yp==hex_info['gua']['dong_yao']: s+=3.0
            if yp==hex_info['shi']: s+=2.0
            st=mw.get(nw,'休'); s+=WX_STATE_VAL.get(st,0)*5.0
            s+=sum(1 for _,_,f,_ in window[-20:] if n in f)*0.2
            if st in ('旺','相'): s*=1.15
            scored.append((s,n,yp,hex_info['liuqin_yao'][yp],nw))
        scored.sort(key=lambda x:-x[0])
        return scored

    def score_back_pool(self,window,date,hex_info):
        """生成后区候选池(前30个)"""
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

    def match_back_by_resonance(self, front, window, date, hex_info, back_pool, offset=0):
        """
        五行共振匹配: 前区五行分布 → 后区共振匹配
        返回匹配最好的后区(从候选池中选)
        """
        month=date[1]; mw=MONTH_WX_STATE.get(month,{})
        cw=hex_info['changing_wx']; ying_wx=hex_info['yao_wxs'][hex_info['ying']]
        
        # 前区五行分布统计
        fwxs=Counter()
        for n in front:
            w=WX_F_REV.get(n,'')
            if w: fwxs[w]+=1
        top_fwx=[w for w,_ in fwxs.most_common(3)]
        
        # 前区旺相五行
        wang_xiang_wxs=[wx for wx in ALL_WX if mw.get(wx,'休') in ('旺','相')]
        
        # 动爻五行
        dong_wx=hex_info['yao_wxs'][hex_info['gua']['dong_yao']]
        
        scored=[]
        for bp in back_pool:
            b1,b2=bp; w1,w2=WX_B_REV.get(b1,''),WX_B_REV.get(b2,'')
            s=0.0
            
            # 1. 前区旺相五行共振(核心权重)
            for fwx in top_fwx:
                st=mw.get(fwx,'休')
                if st in ('旺','相'):
                    if w1==fwx: s+=10
                    if w2==fwx: s+=10
                    # 生扶共振
                    if WX_SHENG.get(w1)==fwx: s+=5
                    if WX_SHENG.get(w2)==fwx: s+=5
            
            # 2. 前区五行生扶(前区五行生后区五行)
            for fwx in top_fwx:
                sheng_wx=WX_SHENG.get(fwx,'')
                if sheng_wx and w1==sheng_wx: s+=7
                if sheng_wx and w2==sheng_wx: s+=7
            
            # 3. 动爻五行共振(动爻是枢纽)
            if w1==dong_wx: s+=8
            if w2==dong_wx: s+=8
            if WX_SHENG.get(w1)==dong_wx: s+=4
            if WX_SHENG.get(w2)==dong_wx: s+=4
            
            # 4. 变卦五行共振
            if w1==cw: s+=6
            if w2==cw: s+=6
            if WX_SHENG.get(w1)==cw: s+=3
            if WX_SHENG.get(w2)==cw: s+=3
            
            # 5. 应爻五行共振
            if w1==ying_wx: s+=5
            if w2==ying_wx: s+=5
            
            # 6. 历史共现(前区组合与后区历史同现频率)
            cocount=sum(1 for _,_,f,bk in window[-50:] if any(n in f for n in front) and (b1 in bk or b2 in bk))
            s+=cocount*2.0
            
            # 7. 后区内部五行生克(比和优先)
            if w1 and w2:
                rel=get_wuxing_relation(w1,w2)
                if rel=='比和': s+=5
                elif rel in ('生','被生'): s+=3
            
            # 8. 月令旺衰(后区五行旺衰)
            s+=WX_STATE_VAL.get(mw.get(w1,'休'),0)*10
            s+=WX_STATE_VAL.get(mw.get(w2,'休'),0)*10
            
            scored.append((s,list(bp)))
        scored.sort(key=lambda x:-x[0])
        # 用偏移量选择不同的后区
        return scored[offset%min(len(scored),15)][1]

    def pick_rotating_cores(self,scored,hex_info,n_core=3,offset=0):
        yb={}
        for y in range(1,7):
            for s,n,yp,lq,w in scored:
                if yp==y: yb[y]=n; break
        shi=hex_info['shi']; dong=hex_info['gua']['dong_yao']
        cai_yaos=hex_info['cai_yaos']; guan_yaos=hex_info['guan_yaos']
        priority=[shi, dong]
        for cy in cai_yaos:
            if cy not in priority: priority.append(cy)
        for gy in guan_yaos:
            if gy not in priority: priority.append(gy)
        for y in range(1,7):
            if y not in priority: priority.append(y)
        selected=[]
        for i in range(n_core):
            pos=priority[(i+offset)%len(priority)]
            if yb.get(pos) is not None and yb[pos] not in selected:
                selected.append(yb[pos])
        if len(selected)<n_core:
            ec=set(selected)
            for s,n,yp,lq,w in scored:
                if n not in ec:
                    selected.append(n); ec.add(n)
                    if len(selected)>=n_core: break
        return selected

    def pick_from_wx(self,wx,scored,exclude=set(),n_pick=1):
        cs=[n for s,n,yp,lq,w in scored if w==wx and n not in exclude]
        cd={}
        for s,n,yp,lq,w in scored:
            if n in cs: cd[n]=s
        cs.sort(key=lambda x:-cd.get(x,0))
        r=[]
        for n in cs:
            if n not in exclude: r.append(n); exclude.add(n)
            if len(r)>=n_pick: break
        return r

    def strategy_a(self,window,date,hex_info,scored,back_pool):
        """
        策略A(12注): 旋转核心(3核心) + 2辐射 + 旺相五行共振后区
        """
        month=date[1]; cw=hex_info['changing_wx']
        # 旺相五行列表
        wang_xiang_wxs=[wx for wx,st in MONTH_WX_STATE.get(month,{}).items() if st in ('旺','相')]
        if not wang_xiang_wxs: wang_xiang_wxs=[cw, ALL_WX[0], ALL_WX[1]]
        
        tickets=[]
        for idx in range(12):
            cores=self.pick_rotating_cores(scored,hex_info,3,idx)
            ec=set(cores); rads=[]
            # 辐射: 从旺相五行中选
            if idx%3==0:
                rwx1=wang_xiang_wxs[(idx*2)%len(wang_xiang_wxs)]
                rwx2=wang_xiang_wxs[(idx*2+1)%len(wang_xiang_wxs)]
            elif idx%3==1:
                rwx1=cw; rwx2=ALL_WX[(idx)%5]
            else:
                sw=sorted(ALL_WX,key=lambda x:WX_STATE_VAL.get(MONTH_WX_STATE.get(month,{}).get(x,'休'),0),reverse=True)
                rwx1=sw[0] if sw else ALL_WX[0]; rwx2=sw[1] if len(sw)>1 else ALL_WX[0]
            pk1=self.pick_from_wx(rwx1,scored,ec,1)
            pk2=self.pick_from_wx(rwx2,scored,ec,1)
            if pk1: rads.extend(pk1)
            if pk2: rads.extend(pk2)
            tf=list(cores)+list(rads)
            if len(tf)<5:
                for s,n,yp,lq,w in scored:
                    if n not in tf: tf.append(n)
                    if len(tf)>=5: break
            front=sorted(tf[:5])
            # 全联动: 五行共振匹配后区
            back=self.match_back_by_resonance(front,window,date,hex_info,back_pool,idx)
            tickets.append({'front':front,'back':back,'strategy':f'V176-A{idx+1}'})
        return tickets

    def strategy_b(self,window,date,hex_info,scored,back_pool):
        """
        策略B(12注): 旋转核心(2核心) + 3辐射(遗漏+热号+变卦) + 动爻五行共振后区
        """
        n=len(window)
        miss=[n]*35
        for i,(_,_,f,_) in enumerate(reversed(window)):
            for x in f: miss[x-1]=min(miss[x-1],i)
        hot=[0.0]*35
        for i,(_,_,f,_) in enumerate(reversed(window)):
            wt=1.0-i/max(n,1)
            for x in f: hot[x-1]+=wt*2
        cw=hex_info['changing_wx']
        tickets=[]
        for idx in range(12):
            cores=self.pick_rotating_cores(scored,hex_info,2,idx)
            ec=set(cores); rads=[]
            if idx%3==0:
                for i in sorted(range(35),key=lambda x:miss[x])[:25]:
                    if i+1 not in ec: rads.append(i+1); ec.add(i+1)
                    if len(rads)>=3: break
                if len(rads)<3:
                    for s,n,yp,lq,w in scored:
                        if n not in ec: rads.append(n); ec.add(n)
                        if len(rads)>=3: break
            elif idx%3==1:
                for i in sorted(range(35),key=lambda x:-hot[x])[:25]:
                    if i+1 not in ec: rads.append(i+1); ec.add(i+1)
                    if len(rads)>=3: break
                if len(rads)<3:
                    for s,n,yp,lq,w in scored:
                        if n not in ec: rads.append(n); ec.add(n)
                        if len(rads)>=3: break
            else:
                for s,n,yp,lq,w in scored:
                    if w==cw and n not in ec: rads.append(n); ec.add(n)
                    if len(rads)>=3: break
                if len(rads)<3:
                    for s,n,yp,lq,w in scored:
                        if n not in ec: rads.append(n); ec.add(n)
                        if len(rads)>=3: break
            front=list(cores)+list(rads)
            if len(front)<5:
                for s,n,yp,lq,w in scored:
                    if n not in front: front.append(n)
                    if len(front)>=5: break
            front=sorted(front[:5])
            # 全联动: 动爻五行共振后区
            back=self.match_back_by_resonance(front,window,date,hex_info,back_pool,idx+6)
            tickets.append({'front':front,'back':back,'strategy':f'V176-B{idx+1}'})
        return tickets

    def strategy_c(self,window,date,hex_info,scored,back_pool):
        """
        策略C(12注): 旋转核心(2核心) + 3辐射(五行全面覆盖) + 历史共现共振后区
        """
        sw=sorted(ALL_WX,key=lambda x:WX_STATE_VAL.get(MONTH_WX_STATE.get(date[1],{}).get(x,'休'),0),reverse=True)
        cw=hex_info['changing_wx']
        tickets=[]
        for idx in range(12):
            cores=self.pick_rotating_cores(scored,hex_info,2,idx+12)
            ec=set(cores); rads=[]
            # 辐射: 五行全面覆盖
            wx_profile=[]
            for i in range(3):
                wxi=ALL_WX[(idx+i)%5]
                pk=self.pick_from_wx(wxi,scored,ec,1)
                if pk: wx_profile.extend(pk)
            rads=wx_profile[:3]
            if len(rads)<3:
                for s,n,yp,lq,w in scored:
                    if n not in ec: rads.append(n); ec.add(n)
                    if len(rads)>=3: break
            front=list(cores)+list(rads)
            if len(front)<5:
                for s,n,yp,lq,w in scored:
                    if n not in front: front.append(n)
                    if len(front)>=5: break
            front=sorted(front[:5])
            # 全联动: 历史共现共振后区
            back=self.match_back_by_resonance(front,window,date,hex_info,back_pool,idx+12)
            tickets.append({'front':front,'back':back,'strategy':f'V176-C{idx+1}'})
        return tickets

    def predict(self,window,date,period,**kw):
        hi=self.analyze_hexagram(date)
        fs=self.score_front(window,date,hi)
        bp=self.score_back_pool(window,date,hi)
        ta=self.strategy_a(window,date,hi,fs,bp)
        tb=self.strategy_b(window,date,hi,fs,bp)
        tc=self.strategy_c(window,date,hi,fs,bp)
        return {'period':period,'date':list(date),'model':'V176','hexagram':hi['hexagram'],'changing_hexagram':hi['changing_gua']['hexagram'],'tickets':(ta+tb+tc)[:36]}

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
    p=DltV176(); p.load(draws)
    print("\n"+"="*70); print("V176 = 五行共振·全联动冲奖模型"); print("="*70)
    print("策略A(12注): 3核心+2辐射+旺相五行共振后区"); print("策略B(12注): 2核心+3辐射(遗漏/热号/变卦)+动爻五行共振后区"); print("策略C(12注): 2核心+3辐射(五行全面覆盖)+历史共现共振后区"); print("所有36注均使用前后区联动"); print("="*70)
    r=p.backtest()
    with open('/workspace/batch_v176_results.json','w',encoding='utf-8') as f: json.dump(r,f,ensure_ascii=False,indent=2)
    s=r['summary']
    print("\n"+"="*70); print("V176 关键指标"); print("="*70)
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
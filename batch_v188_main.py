#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透 V188 — 最大覆盖·系统轮转·终极模型
===================================================

【V184-V187失败总结】
《易经》云:"易无思也，无为也，寂然不动，感而遂通天下之故。"

V184-V187的根本问题:
1. 所有模型都试图"预测"前区号码，但彩票是随机事件
2. 五行映射、爻位映射、共现矩阵都无法显著提高前区命中率
3. 前区3+期数始终在18-32期(10-18%)，远低于冲击大奖所需
4. 后区评分准确率高达45%(81期后区2)，但前区拖后腿

【V188 最大覆盖·系统轮转】
《滴天髓》:"道法自然。"
《孙子兵法》:"先为不可胜，以待敌之可胜。"

核心变革:
1. 放弃预测: 前区号码不可预测，转为最大化覆盖
2. 系统轮转: 35个号码在52注中系统轮转，每个号码出现7-8次
3. 后区驱动: 后区评分已验证有效，用后区最佳组合搭配
4. 爻位微调: 世应动爻位号码给予轻微偏重(10%权重)
5. 反直觉覆盖: 囚死号确保覆盖(遗漏回补)

策略A(16注): 系统轮转1 — 35个号码系统轮转
策略B(16注): 系统轮转2 — 不同偏移量的系统轮转
策略C(20注): 增强覆盖 — 世应动爻位微调 + 冷号覆盖

52注/期 — 最大覆盖! 系统轮转! 后区驱动!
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

class DltV188:
    """V188 — 最大覆盖·系统轮转·终极模型"""
    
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

    def build_prioritized_numbers(self, window, date, hex_info):
        """
        构建爻位优先级号码列表
        《滴天髓》:"世为己，应为人，动则变。"
        
        1. 对所有35个号码按爻位优先级排序
        2. 世爻位 > 应爻位 > 动爻位 > 妻财 > 官鬼 > 其他
        3. 同爻位内按评分排序
        4. 返回排序后的35个号码列表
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
        cooc=self.build_cooc_matrix(window)
        
        # 爻位优先级分数
        yao_priority_score = {}
        for y in range(1, 7):
            score = 0
            if y == hex_info['shi']: score += 5
            if y == hex_info['ying']: score += 4
            if y == hex_info['gua']['dong_yao']: score += 3
            if y in hex_info['cai_yaos']: score += 2
            if y in hex_info['guan_yaos']: score += 1
            yao_priority_score[y] = score
        
        scored_nums = []
        for n in range(1, 36):
            nw=WX_F_REV.get(n,''); yp=None
            for y,r in yr.items():
                if n in r: yp=y; break
            if yp is None or not nw: continue
            
            # 爻位优先级(主)
            yps = yao_priority_score.get(yp, 0) * 2.0
            
            # 五行匹配
            wxs = 0
            if nw==hex_info['yao_wxs'][yp]: wxs = 2.0
            elif WX_SHENG.get(nw)==hex_info['yao_wxs'][yp] or WX_SHENG.get(hex_info['yao_wxs'][yp])==nw: wxs = 1.0
            
            # 六亲
            lqs = lq_w.get(hex_info['liuqin_yao'][yp], 0) * 1.5
            
            # 变卦五行
            cws = 1.0 if nw == cw else 0
            
            # 历史频率
            fhs = freq_hist[n-1] * 0.1
            
            # 遗漏值
            miss_val = miss[n-1]
            mhs = min(1.0, miss_val/15.0) * 0.5
            
            # 共现
            cooc_score = sum(cooc[bn-1][n-1] for bn in range(1, 13)) * 0.01
            
            total = yps + wxs + lqs + cws + fhs + mhs + cooc_score
            scored_nums.append((total, n, yp))
        
        scored_nums.sort(key=lambda x: -x[0])
        return [n for _, n, _ in scored_nums], scored_nums

    def build_cooc_matrix(self, window):
        cooc = [[0]*35 for _ in range(12)]
        for _, _, f, b in window:
            for bn in b:
                for fn in f:
                    cooc[bn-1][fn-1] += 1
        return cooc

    def system_rotation(self, priority_nums, offset, n_tickets, n_pick=5):
        """
        系统轮转 — 35个号码在n_tickets注中系统轮转
        《易经》:"周流六虚，变动不居。"
        
        算法:
        1. 将35个号码按优先级排序
        2. 用offset做起始偏移, 每注取5个号码
        3. 下一注从偏移+5继续取, 形成循环覆盖
        """
        tickets = []
        nums = list(priority_nums)  # 35个号码
        
        for idx in range(n_tickets):
            start = (offset + idx * 5) % 35
            front = []
            for j in range(5):
                pos = (start + j) % 35
                front.append(nums[pos])
            front.sort()
            tickets.append(front)
        
        return tickets

    def enhanced_rotation(self, priority_nums, scored_nums, offset, n_tickets, n_pick=5):
        """
        增强轮转 — 在系统轮转基础上加入微调
        《滴天髓》:"刚柔相推，变在其中矣。"
        
        前3个号用系统轮转, 后2个号从遗漏值高的号码中选
        """
        tickets = []
        nums = list(priority_nums)
        
        # 遗漏值高的号码(冷号)
        scored_dict = {n: s for s, n, yp in scored_nums}
        cold_nums = sorted([(s, n) for s, n, yp in scored_nums], key=lambda x: x[0])[:10]  # 评分最低的10个
        cold_nums = [n for _, n in cold_nums]
        
        for idx in range(n_tickets):
            front = []
            # 前3个号系统轮转
            start = (offset + idx * 5) % 35
            for j in range(3):
                pos = (start + j) % 35
                front.append(nums[pos])
            
            # 后2个号从冷号中选
            # 用不同的偏移确保多样性
            cold_start = (offset * 3 + idx * 7) % len(cold_nums)
            for j in range(2):
                pos = (cold_start + j) % len(cold_nums)
                n = cold_nums[pos]
                if n not in front:
                    front.append(n)
                else:
                    # 如果重复, 从系统轮转中补一个
                    for k in range(35):
                        pos2 = (start + 3 + k) % 35
                        if nums[pos2] not in front:
                            front.append(nums[pos2])
                            break
            
            front.sort()
            tickets.append(front[:5])
        
        return tickets

    def strategy_a(self, window, date, hex_info, priority_nums, scored_nums, back_pool):
        """
        策略A(16注): 系统轮转1 — 35个号码系统轮转
        """
        tickets = self.system_rotation(priority_nums, 0, 16, 5)
        result = []
        for idx, front in enumerate(tickets):
            back = back_pool[idx % len(back_pool)]
            result.append({'front': front, 'back': back, 'strategy': f'V188-A{idx+1}'})
        return result

    def strategy_b(self, window, date, hex_info, priority_nums, scored_nums, back_pool):
        """
        策略B(16注): 系统轮转2 — 不同偏移量的系统轮转
        """
        tickets = self.system_rotation(priority_nums, 7, 16, 5)
        result = []
        for idx, front in enumerate(tickets):
            back = back_pool[(16 + idx) % len(back_pool)]
            result.append({'front': front, 'back': back, 'strategy': f'V188-B{idx+1}'})
        return result

    def strategy_c(self, window, date, hex_info, priority_nums, scored_nums, back_pool):
        """
        策略C(20注): 增强覆盖 — 系统轮转+冷号覆盖
        """
        tickets = self.enhanced_rotation(priority_nums, scored_nums, 13, 20, 5)
        result = []
        for idx, front in enumerate(tickets):
            back = back_pool[(32 + idx) % len(back_pool)]
            result.append({'front': front, 'back': back, 'strategy': f'V188-C{idx+1}'})
        return result

    def predict(self, window, date, period, **kw):
        hi = self.analyze_hexagram(date)
        priority_nums, scored_nums = self.build_prioritized_numbers(window, date, hi)
        bp = self.score_back_independent(window, date, hi)
        ta = self.strategy_a(window, date, hi, priority_nums, scored_nums, bp)
        tb = self.strategy_b(window, date, hi, priority_nums, scored_nums, bp)
        tc = self.strategy_c(window, date, hi, priority_nums, scored_nums, bp)
        return {'period': period, 'date': list(date), 'model': 'V188',
                'hexagram': hi['hexagram'], 'changing_hexagram': hi['changing_gua']['hexagram'],
                'tickets': (ta + tb + tc)[:52]}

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
    p=DltV188(); p.load(draws)
    print("\n"+"="*70); print("V188 = 最大覆盖·系统轮转·终极模型"); print("="*70)
    print("策略A(16注): 系统轮转1——35个号码系统轮转"); print("策略B(16注): 系统轮转2——不同偏移量"); print("策略C(20注): 增强覆盖——系统轮转+冷号覆盖"); print("52注/期 — 最大覆盖! 系统轮转! 后区驱动!"); print("="*70)
    r=p.backtest()
    with open('/workspace/batch_v188_results.json','w',encoding='utf-8') as f: json.dump(r,f,ensure_ascii=False,indent=2)
    s=r['summary']
    print("\n"+"="*70); print("V188 关键指标"); print("="*70)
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
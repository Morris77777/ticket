# -*- coding: utf-8 -*-
"""
大乐透玄学预测引擎 (DltMysticPredictor)
==========================================
融合梅花易数·滴天髓·五行·神经网络的多模型预测系统

使用方法:
    from dlt_mystic_skill import DltMysticPredictor
    
    predictor = DltMysticPredictor()
    predictor.load_history('history.csv')  # 或直接传入draws列表
    predictions = predictor.predict_next(date=(2026,7,22))
    # 返回5注预测: [{'front':[...], 'back':[...], 'sum':..., 'strategy':...}, ...]

模型说明:
    - stat:   纯统计模型(频率/热度/遗漏/尾数/区间)
    - mystic: 纯玄学模型(体卦五行/动爻/五行调候)  
    - hybrid: 统计+玄学混合
    - nn:     MLP神经网络(模拟LSTM序列学习)
    - vote:   多模型融合投票

诚实声明: 彩票为独立随机事件,任何方法均无真实预测力,仅供娱乐。
95期回测显示所有模型覆盖率(50-54%)均低于随机基准(74.8%)。
"""
import sxtwl, json, random, warnings, numpy as np
from collections import Counter
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings('ignore')

# ===== 常量定义 =====
WX_F = {'金':[7,8,17,18,27,28],'木':[1,2,11,12,21,22,31,32],
        '水':[9,10,19,20,29,30],'火':[3,4,13,14,23,24,33,34],'土':[5,6,15,16,25,26,35]}
WX_B = {'金':[7,8],'木':[1,2,11,12],'水':[9,10],'火':[3,4],'土':[5,6]}
BAGUA = {1:'乾',2:'兑',3:'离',4:'震',5:'巽',6:'坎',7:'艮',8:'坤'}
BAGUA_WX = {'乾':'金','兑':'金','离':'火','震':'木','巽':'木','坎':'水','艮':'土','坤':'土'}
HEX_NAMES = {
    ('乾','乾'):'乾为天',('坤','坤'):'坤为地',('坎','坎'):'坎为水',('离','离'):'离为火',
    ('震','震'):'震为雷',('巽','巽'):'巽为风',('艮','艮'):'艮为山',('兑','兑'):'兑为泽',
    ('乾','坎'):'天水讼',('坎','乾'):'水天需',('乾','离'):'天火同人',('离','乾'):'火天大有',
    ('乾','震'):'天雷无妄',('震','乾'):'雷天大壮',('乾','巽'):'天风姤',('巽','乾'):'风天小畜',
    ('乾','艮'):'天山遁',('艮','乾'):'山天大畜',('乾','兑'):'天泽履',('兑','乾'):'泽天夬',
    ('坤','坎'):'地水师',('坎','坤'):'水地比',('坤','离'):'地火明夷',('离','坤'):'火地晋',
    ('坤','震'):'地雷复',('震','坤'):'雷地豫',('坤','巽'):'地风升',('巽','坤'):'风地观',
    ('坤','艮'):'地山谦',('艮','坤'):'山地剥',('坤','兑'):'地泽临',('兑','坤'):'泽地萃',
    ('坎','离'):'水火既济',('离','坎'):'火水未济',('坎','震'):'水雷屯',('震','坎'):'雷水解',
    ('坎','巽'):'水风井',('巽','坎'):'风水涣',('坎','艮'):'水山蹇',('艮','坎'):'山水蒙',
    ('坎','兑'):'水泽节',('兑','坎'):'泽水困',('离','震'):'火雷噬嗑',('震','离'):'雷火丰',
    ('离','巽'):'火风鼎',('巽','离'):'风火家人',('离','艮'):'火山旅',('艮','离'):'山火贲',
    ('离','兑'):'火泽睽',('兑','离'):'泽火革',('震','巽'):'雷风恒',('巽','震'):'风雷益',
    ('震','艮'):'雷山小过',('艮','震'):'山雷颐',('震','兑'):'雷泽归妹',('兑','震'):'泽雷随',
    ('巽','艮'):'风山渐',('艮','巽'):'山风蛊',('巽','兑'):'风泽中孚',('兑','巽'):'泽风大过',
    ('艮','兑'):'山泽损',('兑','艮'):'泽山咸'}
WX_IDX = {'金':0,'木':1,'水':2,'火':3,'土':4}


class DltMysticPredictor:
    """大乐透玄学预测引擎"""
    
    def __init__(self, window_size=20, pool_size=28):
        self.window_size = window_size
        self.pool_size = pool_size
        self.draws = []  # [(period, (y,m,d), [front], [back]), ...]
    
    def add_draw(self, period, date, front, back):
        """添加一期开奖数据
        Args:
            period: 期号字符串, 如 '26081'
            date: (year, month, day) 公历日期
            front: 前区5个号码列表, 如 [8,16,18,24,34]
            back: 后区2个号码列表, 如 [9,12]
        """
        self.draws.append((period, date, sorted(front), sorted(back)))
    
    def load_from_list(self, draws):
        """从列表批量加载
        Args:
            draws: [(period, (y,m,d), [front], [back]), ...]
        """
        self.draws = list(draws)
    
    # ===== 玄学模块 =====
    
    @staticmethod
    def _get_ganzhi(y, m, d):
        """获取农历干支(用sxtwl库)"""
        dz = sxtwl.fromSolar(y, m, d)
        ygz = dz.getYearGZ()
        return {'yz': ygz.dz+1, 'lm': dz.getLunarMonth(), 
                'ld': dz.getLunarDay(), 'h': 12}  # 亥时=12(开奖21:25)
    
    @staticmethod
    def _qigua(gz):
        """梅花易数时间起卦
        上卦=(年支+月+日)%8, 下卦=(年支+月+日+时)%8, 动爻=总和%6
        """
        y, m, dd, h = gz['yz'], gz['lm'], gz['ld'], gz['h']
        up = (y+m+dd) % 8 or 8
        lo = (y+m+dd+h) % 8 or 8
        yao = (y+m+dd+h) % 6 or 6
        u, l = BAGUA[up], BAGUA[lo]
        ti, yong = (u, l) if yao <= 3 else (l, u)
        hex_name = HEX_NAMES.get((u, l), u+l)
        return {
            'upper': u, 'lower': l, 'hexagram': hex_name,
            'dong_yao': yao, 'ti': ti, 'yong': yong,
            'ti_wx': BAGUA_WX[ti], 'yong_wx': BAGUA_WX[yong],
            'ganzhi': gz
        }
    
    @staticmethod
    def _wx_of(n, back=False):
        for k, v in (WX_B if back else WX_F).items():
            if n in v: return k
        return None
    
    @staticmethod
    def _zone(n):
        return 1 if n <= 12 else (2 if n <= 24 else 3)
    
    def _wx_relation(self, ti_wx, yong_wx):
        """体用五行生克关系"""
        sheng = {'金':'水','水':'木','木':'火','火':'土','土':'金'}
        ke = {'金':'木','木':'土','土':'水','水':'火','火':'金'}
        if ti_wx == yong_wx: return '比和'
        if sheng[ti_wx] == yong_wx: return '体生用(泄气)'
        if sheng[yong_wx] == ti_wx: return '用生体(得益)'
        if ke[ti_wx] == yong_wx: return '体克用(劳力)'
        if ke[yong_wx] == ti_wx: return '用克体(受制)'
        return '无关'
    
    # ===== 特征工程 =====
    
    def _build_features(self, window, target_gz, mode='hybrid'):
        """构建号码评分
        Args:
            window: 历史窗口列表
            target_gz: 目标期的干支
            mode: 'stat'|'mystic'|'hybrid'
        Returns:
            f_scores(35维), b_scores(12维), gua, avg_sum
        """
        n = len(window)
        freq = Counter(); bfreq = Counter()
        for _, _, f, b in window:
            freq.update(f); bfreq.update(b)
        
        rec_w = np.zeros(35); brec_w = np.zeros(12)
        for i, (_, _, f, b) in enumerate(window):
            w = 0.5 + 0.5*(i+1)/n
            for x in f: rec_w[x-1] += w
            for x in b: brec_w[x-1] += w
        
        miss = np.full(35, n); bmiss = np.full(12, n)
        for i, (_, _, f, b) in enumerate(reversed(window)):
            for x in f: miss[x-1] = min(miss[x-1], i)
            for x in b: bmiss[x-1] = min(bmiss[x-1], i)
        
        tail_c = Counter()
        zone_c = Counter()
        for _, _, f, _ in window:
            for x in f: tail_c[x%10] += 1; zone_c[self._zone(x)] += 1
        ztot = sum(zone_c.values()) or 1
        
        sums = [sum(f) for _, _, f, _ in window]
        avg_s = np.mean(sums)
        
        gua = self._qigua(target_gz)
        ti_wx = gua['ti_wx']; dong = gua['dong_yao']
        
        f_scores = np.zeros(35); b_scores = np.zeros(12)
        
        if mode in ('stat', 'hybrid'):
            mxf = max(freq.values()) if freq else 1
            for num in range(1, 36):
                f_scores[num-1] += 0.15*(freq.get(num, 0)/mxf)
            f_scores += 0.25*(rec_w/(rec_w.max() or 1))
            f_scores += 0.10*np.exp(-miss/15)
            f_scores += 0.10*(miss/n)
            for num in range(1, 36):
                f_scores[num-1] += 0.08*(tail_c.get(num%10, 0)/max(tail_c.values()) if tail_c else 0)
                f_scores[num-1] += 0.07*(1-zone_c.get(self._zone(num), 0)/ztot)
            mxbf = max(bfreq.values()) if bfreq else 1
            for num in range(1, 13):
                b_scores[num-1] += 0.20*(bfreq.get(num, 0)/mxbf)
            b_scores += 0.15*(brec_w/(brec_w.max() or 1))
            b_scores += 0.10*np.exp(-bmiss/10)
        
        if mode in ('mystic', 'hybrid'):
            ti_pool = WX_F[ti_wx]
            for num in range(1, 36):
                f_scores[num-1] += 0.20 if num in ti_pool else 0
                f_scores[num-1] += 0.08 if num%10 == dong%10 else 0
                wx_n = self._wx_of(num)
                if freq.get(wx_n, 0) < 5:
                    f_scores[num-1] += 0.05
            ti_bpool = WX_B[ti_wx]
            for num in range(1, 13):
                b_scores[num-1] += 0.15 if num in ti_bpool else 0
                b_scores[num-1] += 0.08 if num%10 == dong%10 else 0
        
        return f_scores, b_scores, gua, avg_s
    
    def _build_nn_features(self, window, target_gz):
        """神经网络输入特征(118维)"""
        n = len(window)
        feat = []
        freq = np.zeros(35)
        for _, _, f, _ in window:
            for x in f: freq[x-1] += 1
        feat.extend(freq/n)
        rec = np.zeros(35)
        for i, (_, _, f, _) in enumerate(window[-10:]):
            w = (i+1)/10
            for x in f: rec[x-1] += w
        feat.extend(rec/10)
        miss = np.zeros(35)
        for num in range(35):
            for i, (_, _, f, _) in enumerate(reversed(window)):
                if num+1 in f: miss[num] = i; break
        feat.extend(miss/n)
        wx_dist = np.zeros(5)
        for _, _, f, _ in window:
            for x in f: wx_dist[WX_IDX[self._wx_of(x)]] += 1
        feat.extend(wx_dist/(sum(wx_dist) or 1))
        gua = self._qigua(target_gz)
        ti_oh = [0]*8
        for k, v in BAGUA.items():
            if v == gua['ti']: ti_oh[k-1] = 1
        feat.extend(ti_oh)
        dong_oh = [0]*6
        dong_oh[gua['dong_yao']-1] = 1
        feat.extend(dong_oh)
        return np.array(feat), gua
    
    def _train_nn(self, target_gz):
        """训练MLP神经网络"""
        ws = self.window_size
        if len(self.draws) < ws + 5:
            return None, None
        X = []; Y_f = []; Y_b = []
        for i in range(ws, len(self.draws)):
            window = self.draws[:i]
            gz = self._get_ganzhi(*self.draws[i][1])
            feat, _ = self._build_nn_features(window, gz)
            ft = np.zeros(35); bt = np.zeros(12)
            for x in self.draws[i][2]: ft[x-1] = 1
            for x in self.draws[i][3]: bt[x-1] = 1
            X.append(feat); Y_f.append(ft); Y_b.append(bt)
        X = np.array(X)
        if len(X) < 5: return None, None
        try:
            scaler = StandardScaler()
            Xs = scaler.fit_transform(X)
            mlp_f = MLPRegressor(hidden_layer_sizes=(64,32), max_iter=300,
                                random_state=42, activation='relu', alpha=0.01)
            mlp_f.fit(Xs, np.array(Y_f))
            mlp_b = MLPRegressor(hidden_layer_sizes=(32,16), max_iter=300,
                                random_state=42, activation='relu', alpha=0.01)
            mlp_b.fit(Xs, np.array(Y_b))
            tf, _ = self._build_nn_features(self.draws, target_gz)
            pf = mlp_f.predict(scaler.transform([tf]))[0]
            pb = mlp_b.predict(scaler.transform([tf]))[0]
            return pf, pb
        except:
            return None, None
    
    # ===== 生成预测 =====
    
    def _gen_5sets(self, f_scores, b_scores, avg_s, seed=42):
        ranked = sorted(range(35), key=lambda x: -f_scores[x])
        pool = [x+1 for x in ranked[:self.pool_size]]
        branked = sorted(range(12), key=lambda x: -b_scores[x])
        bpool = [x+1 for x in branked[:8]]
        sets = []; used = set()
        random.seed(seed)
        for _ in range(3000):
            if len(sets) >= 5: break
            cand = sorted(random.sample(pool, 5))
            if not (55 <= sum(cand) <= 125): continue
            if len(set(self._zone(x) for x in cand)) < 3: continue
            if tuple(cand) in used: continue
            used.add(tuple(cand))
            b = sorted(random.sample(bpool, 2))
            sets.append((cand, b))
        return sets
    
    def predict_next(self, date=None, model='auto', seed=42):
        """预测下一期5注号码
        Args:
            date: (y,m,d) 开奖日期, 默认用最后一期+2天估算
            model: 'stat'|'mystic'|'hybrid'|'nn'|'auto'
                   auto=自动选择回测最优模型
        Returns:
            {'predictions': [...], 'gua': {...}, 'model': str, 'analysis': {...}}
        """
        if date is None:
            last = self.draws[-1][1]
            from datetime import datetime, timedelta
            d = datetime(last[0], last[1], last[2]) + timedelta(days=2)
            date = (d.year, d.month, d.day)
        
        gz = self._get_ganzhi(*date)
        gua = self._qigua(gz)
        rel = self._wx_relation(gua['ti_wx'], gua['yong_wx'])
        
        if model == 'auto':
            model = 'mystic'  # 回测最优
        
        if model == 'nn':
            pf, pb = self._train_nn(gz)
            if pf is None:
                model = 'mystic'
                pf, pb, gua, avg = self._build_features(self.draws, gz, model)
            else:
                avg = np.mean([sum(f) for _, _, f, _ in self.draws])
        else:
            pf, pb, gua, avg = self._build_features(self.draws, gz, model)
        
        sets = self._gen_5sets(pf, pb, avg, seed)
        
        predictions = []
        for i, (front, back) in enumerate(sets, 1):
            wx = Counter(self._wx_of(n) for n in front)
            predictions.append({
                'group': i,
                'front': front,
                'back': back,
                'sum': sum(front),
                'wuxing': dict(wx),
                'zones': dict(Counter(self._zone(n) for n in front))
            })
        
        ranked = sorted(range(35), key=lambda x: -pf[x])
        branked = sorted(range(12), key=lambda x: -pb[x])
        
        return {
            'predictions': predictions,
            'gua': {
                'hexagram': gua['hexagram'],
                'upper': gua['upper'], 'lower': gua['lower'],
                'ti': gua['ti'], 'yong': gua['yong'],
                'ti_wx': gua['ti_wx'], 'yong_wx': gua['yong_wx'],
                'dong_yao': gua['dong_yao'],
                'relation': rel,
                'ganzhi': {'year_zhi': gz['yz'], 'lunar_month': gz['lm'],
                          'lunar_day': gz['ld'], 'hour': gz['h']}
            },
            'model': model,
            'analysis': {
                'avg_sum': round(avg, 1),
                'top_front': [x+1 for x in ranked[:12]],
                'top_back': [x+1 for x in branked[:5]]
            }
        }
    
    def backtest(self, model='hybrid'):
        """滚动回测
        Returns:
            {'avg_cover': float, 'avg_best': float, 'detail': [...]}
        """
        ws = self.window_size
        total_cover = 0; total_best = 0; detail = []
        
        for i in range(ws, len(self.draws)):
            window = self.draws[:i]
            target = self.draws[i]
            gz = self._get_ganzhi(*target[1])
            
            if model == 'nn':
                # NN回测需要用window训练
                old_draws = self.draws
                self.draws = window
                pf, pb = self._train_nn(gz)
                self.draws = old_draws
                if pf is None: continue
                avg = np.mean([sum(f) for _, _, f, _ in window])
            else:
                pf, pb, _, avg = self._build_features(window, gz, model)
            
            sets = self._gen_5sets(pf, pb, avg, seed=i)
            
            af_all = set(); ab_all = set()
            for f, b in sets:
                af_all |= set(f); ab_all |= set(b)
            cover = len(af_all & set(target[2])) + len(ab_all & set(target[3]))
            best = max(len(set(f)&set(target[2]))+len(set(b)&set(target[3]))
                      for f, b in sets)
            total_cover += cover; total_best += best
            detail.append({'period': target[0], 'cover': cover, 'best': best})
        
        n = len(detail)
        return {
            'avg_cover': total_cover/n if n else 0,
            'avg_best': total_best/n if n else 0,
            'cover_rate': total_cover/n/7*100 if n else 0,
            'n': n,
            'detail': detail
        }


# ===== 便捷函数 =====
def quick_predict(draws_list, date=None, model='auto'):
    """快速预测(无需实例化)
    Args:
        draws_list: [(period, (y,m,d), [front], [back]), ...]
        date: 开奖日期(y,m,d)
        model: 模型类型
    Returns:
        预测结果dict
    """
    p = DltMysticPredictor()
    p.load_from_list(draws_list)
    return p.predict_next(date=date, model=model)


if __name__ == '__main__':
    print("大乐透玄学预测引擎 - 自测")
    print("="*50)
    # 示例: 用最近5期测试
    demo = [
        ('demo1',(2026,7,11),[4,14,19,24,27],[6,7]),
        ('demo2',(2026,7,13),[2,13,20,25,32],[8,11]),
        ('demo3',(2026,7,15),[6,8,23,26,27],[5,12]),
        ('demo4',(2026,7,18),[5,10,15,21,23],[7,8]),
        ('demo5',(2026,7,20),[8,16,18,24,34],[9,12]),
    ]
    result = quick_predict(demo, date=(2026,7,22), model='mystic')
    print(f"卦象: {result['gua']['hexagram']}")
    print(f"体用: {result['gua']['ti']}({result['gua']['ti_wx']}) -> {result['gua']['yong']}({result['gua']['yong_wx']})")
    print(f"关系: {result['gua']['relation']}")
    print(f"模型: {result['model']}")
    for p in result['predictions']:
        print(f"  第{p['group']}注: 前区{p['front']} 后区{p['back']} 和值{p['sum']}")
    print("\n注意: 彩票为随机事件,以上仅供娱乐。")

#!/usr/bin/env python3
"""3묶음(21~22화) 균형 시험: 21화 들머리 수치(장 고르기 프리셋)에 1·2묶음 갈래를 무작위로 깔고, Title 까지 돌린다.
정책별로 끝 수치, 갈래 표시가 켜지는 비율, 열리는 숨은 선택지 비율, 운 사건 분포를 본다.
  python3 tools/run_sim3.py [판 수]
"""
import sys, random, collections, re
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import run_sim as S

PRE = dict(v2_hp=18, v2_hpmax=18, v2_gae=61, v2_coin=20, v2_debt=0, v2_aff_jinu=2, v2_aff_gwak=1, v2_aff_yeoni=2,
           v2_aff_seok=2, v2_aff_baek=2, v2_aff_sul=2, v2_hyeol=2)

def fresh():
    V = collections.defaultdict(float); V.update(PRE)
    # 앞 묶음에서 갈렸을 법한 것: 정·혈기 흔들림, 소아 갈래
    for k in ('v2_aff_jinu', 'v2_aff_gwak', 'v2_aff_seok', 'v2_aff_baek', 'v2_aff_soa'):
        V[k] = max(0, V[k] + random.choice([-1, 0, 0, 1, 1, 2]))
    V['v2_hyeol'] = max(0, V['v2_hyeol'] + random.choice([-2, -1, 0, 0, 1, 2, 3]))
    V['v2_gae'] += random.randint(-4, 4)
    V['v2_soa_eye'] = 1 if random.random() < 0.35 else 0
    V['v2_soa_promise'] = 1 if random.random() < 0.5 else 0
    V['v2_soa_sword'] = 1 if random.random() < 0.6 else 0
    V['v2_gwak_arm'] = 1 if random.random() < 0.3 else 0
    V['v2_k_gukbap'] = 1 if random.random() < 0.5 else 0
    V['v2_k_wide'] = 1 if random.random() < 0.5 else 0
    return V

FLAGS = ['v2_k_askwhy', 'v2_k_jinucare', 'v2_k_token', 'v2_k_seal', 'v2_k_toldseok', 'v2_k_cavecheck', 'v2_k_baekbundle', 'v2_k_med',
         'v2_k_tell21', 'v2_k_sochil', 'v2_k_sochilwarn', 'v2_k_grudge', 'v2_k_official', 'v2_k_heodam', 'v2_k_seogang', 'v2_k_followbaek']
STATS = ['v2_name', 'v2_gae', 'v2_hyeol', 'v2_hp', 'v2_coin', 'v2_aff_jinu', 'v2_aff_gwak', 'v2_aff_seok', 'v2_aff_baek', 'v2_aff_soa']

def run(pol, n):
    st = collections.defaultdict(list); fl = collections.Counter(); errs = collections.Counter(); br = collections.Counter()
    nchoice = []; gated = collections.Counter(); seen = collections.Counter()
    def wrap(V, ch, f):
        seen[f] += 1
        for lab, tgt in ch: gated[(f, tgt)] += 1
        return pol(V, ch, f)
    for _ in range(n):
        V = fresh(); start = {k: V[k] for k in STATS}
        try: r, picks = S.play(V, wrap, stop_at='Title', start='V2_21')
        except Exception as ex: errs[str(ex)[:90]] += 1; continue
        if r != 'ok': errs[r] += 1; continue
        nchoice.append(len(picks))
        for k in STATS: st[k].append(V[k] - start[k])
        st['name_end'].append(V['v2_name']); st['hp_end'].append(V['v2_hp']); st['coin_end'].append(V['v2_coin'])
        for k in FLAGS: fl[k] += V[k] >= 1
        br[int(V['v2_bracket'])] += 1
    return st, fl, errs, br, nchoice, gated

if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 600
    random.seed(21)
    hidden = {}
    for name, pol in [('아무렇게나', S.p_random), ('첫 선택만', S.p_first), ('식구 쪽', S.p_warm), ('옛 수법', S.p_blood)]:
        st, fl, errs, br, nc, gated = run(pol, n)
        a = lambda k: sum(st[k]) / max(1, len(st[k]))
        mn = lambda k: min(st[k]) if st[k] else 0
        print(f'[{name}] 고른 횟수 {sum(nc)/max(1,len(nc)):.1f}  명성 끝 평균 {a("name_end"):.2f} (0점 {sum(1 for x in st["name_end"] if x==0)/max(1,len(nc))*100:.0f}%, 최대 {max(st["name_end"] or [0]):.0f})'
              f'  기력 끝 {a("hp_end"):.1f}(최저 {mn("hp_end"):.0f})  은자 끝 {a("coin_end"):.1f}(최저 {mn("coin_end"):.0f})')
        print('   변화: ' + ' '.join(f'{k[3:]}{a(k):+.2f}' for k in STATS))
        print('   갈래: ' + ' '.join(f'{k[5:]}{fl[k]/max(1,len(nc))*100:.0f}%' for k in FLAGS))
        print('   조: ' + ' '.join(f'{k}:{v}' for k, v in sorted(br.items())))
        if errs: print('   오류:', dict(errs.most_common(4)))
        for k, v in gated.items(): hidden[k] = hidden.get(k, 0) + v
    # 숨은 선택지(if: 달린 것)가 열리는 비율 — 아무렇게나 기준이 아니라 전체 합산
    print('\n열린 횟수(전체 합): ' + ', '.join(f'{f[3:]}{t}:{v}' for (f, t), v in sorted(hidden.items()) if t in
        ('#A4', '#B4', '#D4', '#G1c', '#G1b', '#G3b', '#M1c', '#M2a', '#M2b', '#M3a', '#N4', '#R4', '#R5', '#P1', '#P2', '#P5', '#P6')))

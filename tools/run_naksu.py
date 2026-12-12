#!/usr/bin/env python3
"""시험판 「낙수성 열흘」(V2_NAKSU) 카드 덱 균형 시험. MolakDeck 와 같은 규칙으로 카드를 뽑는다.
  python3 tools/run_naksu.py [판 수]
"""
import sys, re, random, collections
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import run_sim as S

CARDS = []
for l in open(S.os.path.join(S.D, 'V2_NAKSU.nani'), encoding='utf-8'):
    l = l.strip()
    if l.startswith(';') and '@card ' in l:
        p = l.split('@card ', 1)[1].split('|', 2)
        cond = p[2].rsplit('|', 1)[0] if len(p) > 2 else ''
        CARDS.append((p[0].strip(), float(p[1]), cond.strip()))

SEEN = collections.Counter(); OFFER = collections.Counter()
def deck(V, body, f):
    m = re.search(r'play:(\w+)', body)
    if m:
        i = m.group(1); V['v2_dp_' + i] += 1; V['v2_dd_' + i] = V['v2_day']
    m = re.search(r'draw:(\d+)', body)
    if m:
        n = int(m.group(1)); pool = []
        for i, w, c in CARDS:
            V['v2_dk_' + i] = 0
            if w > 0 and (not c or S.ev(c, V)): pool.append((i, w))
        for _ in range(n):
            if not pool: break
            tot = sum(w for _, w in pool); r = random.uniform(0, tot); k = len(pool) - 1
            for j, (_, w) in enumerate(pool):
                r -= w
                if r <= 0: k = j; break
            V['v2_dk_' + pool[k][0]] = 1; OFFER[pool[k][0]] += 1; pool.pop(k)
S.DECK_HOOK = deck

PRE = dict(v2_hp=18, v2_hpmax=18, v2_gae=62, v2_coin=25, v2_aff_jinu=3, v2_aff_gwak=2, v2_aff_seok=3, v2_aff_baek=2, v2_aff_soa=2, v2_hyeol=3, v2_name=2)
def fresh():
    V = collections.defaultdict(float); V.update(PRE)
    for k in ('v2_k_seogang', 'v2_k_sochilwarn', 'v2_k_grudge', 'v2_k_official', 'v2_gwak_arm'):
        V[k] = 1 if random.random() < 0.35 else 0
    V['v2_soa_eye'] = 1 if random.random() < 0.35 else 0
    return V

# 정책: 사람처럼 — 줄기 카드를 좋아하는 사람 / 아무렇게나 / 사람 챙기기 우선
CHAIN = re.compile(r'묻는다|직접 지킨다|소아에게|나 불러|소매를|귀띔|속삭인다')
def p_chain(V, ch, f):
    labs = [x[0] for x in ch]
    if any(l.startswith('성안을') for l in labs):   # 하루 행동: 초반엔 수련·객잔, 뒤엔 골고루
        want = ('광장에서' if V['v2_day'] <= 4 and random.random() < 0.5 else '객잔에' if random.random() < 0.5 else '성안을')
        return next(x for x in ch if x[0].startswith(want))
    c = [x for x in ch if CHAIN.search(x[0])]
    return random.choice(c) if c and random.random() < 0.85 else random.choice(ch)

def run(pol, n):
    out = collections.Counter(); st = collections.defaultdict(list); errs = collections.Counter()
    for _ in range(n):
        V = fresh()
        try: r, picks = S.play(V, pol, stop_at='Title', start='V2_NAKSU')
        except Exception as ex: errs[str(ex)[:90]] += 1; continue
        if r != 'ok': errs[r] += 1; continue
        jin = '버팀' if V['v2_cl_jinu'] <= 5 else '위태' if V['v2_cl_jinu'] <= 8 else '쓰러짐'
        out[('서강', '삶' if V['v2_seo_dead'] == 0 else '죽음')] += 1
        out[('진우', jin)] += 1
        out[('소칠', '무사' if V['v2_so_sick'] == 0 else '앓음')] += 1
        out[('곽두', '합격' if V['v2_gwak_pass'] else '낙방')] += 1
        bc = V['v2_baek_clue']; out[('백야 단서', '0~1' if bc <= 1 else '2~4' if bc <= 4 else '5+')] += 1
        alive = (V['v2_seo_dead'] == 0) + (V['v2_cl_jinu'] <= 8) + (V['v2_so_sick'] == 0)
        out[('셋 다 챙김', 'yes' if alive == 3 else 'no')] += 1
        for k in ('v2_name', 'v2_gae', 'v2_hyeol', 'v2_hp', 'v2_coin'): st[k].append(V[k])
    return out, st, errs

if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    random.seed(7)
    for name, pol in [('아무렇게나', S.p_random), ('생각하며 고르기', p_chain), ('식구 쪽', S.p_warm)]:
        out, st, errs = run(pol, n); tot = n - sum(errs.values())
        print(f'[{name}]')
        groups = collections.OrderedDict()
        for (g, v), c in sorted(out.items()): groups.setdefault(g, []).append(f'{v} {c/tot*100:.0f}%')
        for g, vs in groups.items(): print(f'   {g}: ' + ', '.join(vs))
        print('   끝 수치: ' + ' '.join(f'{k[3:]}={sum(v)/len(v):.1f}(최저 {min(v):.0f})' for k, v in st.items()))
        if errs: print('   오류:', dict(errs.most_common(3)))
    print('카드가 뜬 횟수:', dict(OFFER.most_common()))

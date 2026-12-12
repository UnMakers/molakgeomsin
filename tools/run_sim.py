#!/usr/bin/env python3
"""1묶음(0~10화) 통째 균형 시험: 대본을 그대로 읽어 0화 시작부터 11화 들머리까지 돌린다.
봇 정책별로 몇 번 죽는지, 그믐 갈래(v2_gm_end), 11화에 닿을 때 수치를 본다.
  python3 tools/run_sim.py [판 수]
"""
import re, random, sys, collections, glob, os

D = os.path.join(os.path.dirname(__file__), '..', 'unity-nani-v2')
FILES = {}
for p in sorted(glob.glob(os.path.join(D, 'V2_*.nani'))):
    n = os.path.basename(p)[:-5]
    lines = [l.rstrip('\n').rstrip('\r') for l in open(p, encoding='utf-8')]
    labels = {l[2:].strip(): i for i, l in enumerate(lines) if l.startswith('# ')}
    FILES[n] = (lines, labels)

class R:  # random(a,b)
    pass

def ev(expr, V):
    e = expr.replace('&&', ' and ').replace('||', ' or ').replace('!=', ' != ')
    e = re.sub(r'(?<![=!<>])!(?!=)', ' not ', e)
    e = re.sub(r'random\((\-?\d+),\s*(\-?\d+)\)', r'_r(\1,\2)', e)
    L = collections.defaultdict(float, V); L['_r'] = random.randint
    try: return eval(e, {}, L)
    except Exception as ex: raise RuntimeError(f'식 오류: {expr} ({ex})')

def cond(l):
    m = re.search(r'\sif:(\S+)\s*$', l)
    return (l[:m.start()], m.group(1)) if m else (l, None)

def jump(cur, tgt):
    if '#' in tgt:
        f, lab = tgt.split('#', 1)
        f = f or cur
    else:
        f, lab = tgt, 'Start'
    if f not in FILES: return None, None
    lines, labels = FILES[f]
    if lab not in labels: raise RuntimeError(f'라벨 없음: {f}#{lab}')
    return f, labels[lab] + 1

def play(V, pol, stop_at='V2_11', max_steps=200000, trace=None, start='V2_00'):
    f, pc = start, FILES[start][1]['Start'] + 1
    stack = []; choices = []; steps = 0; picks = []
    while True:
        steps += 1
        if steps > max_steps: return 'loop', picks
        if f == stop_at: return 'ok', picks
        if f is None: return 'ok', picks
        lines, labels = FILES[f]
        if pc >= len(lines): return 'eof:' + f, picks
        raw = lines[pc].strip(); pc += 1
        if not raw or raw.startswith(';') or raw.startswith('# '): continue
        if not raw.startswith('@'): continue
        body, c = cond(raw)
        if c and not raw.startswith('@choice') and not ev(c, V): continue
        if raw.startswith('@deck'):
            if DECK_HOOK: DECK_HOOK(V, body, f)
            continue
        if raw.startswith('@set '):
            k, e = body[5:].split('=', 1)
            e = e.strip()
            if e.startswith('"'): V[k.strip()] = e.strip('"')
            else: V[k.strip()] = float(ev(e, V))
            continue
        if raw.startswith('@goto '):
            nf, npc = jump(f, body[6:].strip())
            if nf is None: return ('ok' if body[6:].strip()==stop_at else 'goto?' + body), picks
            f, pc = nf, npc; continue
        if raw.startswith('@gosub '):
            stack.append((f, pc)); f, pc = jump(f, body[7:].strip())
            if body.strip().endswith('#Judge'): JUDGE.append(None)
            continue
        if raw.startswith('@return'):
            if not stack: return 'return@' + f, picks
            if f == 'V2_DAYS' and JUDGE and JUDGE[-1] is None: JUDGE[-1] = dict(V)
            f, pc = stack.pop(); continue
        if raw.startswith('@choice'):
            m = re.match(r'@choice "((?:[^"\\]|\\.)*)" goto:(\S+)', raw)
            ok = (c is None) or bool(ev(c, V))
            if ok: choices.append((m.group(1), m.group(2)))
            continue
        if raw.startswith('@stop'):
            if not choices: return 'stuck@' + f, picks
            k = pol(V, choices, f)
            picks.append((f, k[1])); choices = []
            nf, npc = jump(f, k[1]); f, pc = nf, npc; continue

JUDGE = []
_CARDS = {}
def _cards(script):
    if script not in _CARDS:
        out = []
        for l in FILES[script][0]:
            l = l.strip()
            if l.startswith(';') and '@card ' in l:
                p = l.split('@card ', 1)[1].split('|', 2)
                cond = p[2].rsplit('|', 1)[0] if len(p) > 2 else ''
                out.append((p[0].strip(), float(p[1]), cond.strip()))
        _CARDS[script] = out
    return _CARDS[script]
DECK_OFFER = collections.Counter()
def deck_default(V, body, f):
    """MolakDeck 와 같은 규칙: @deck play:이름 / @deck draw:N [from:대본]"""
    m = re.search(r'play:(\w+)', body)
    if m:
        i = m.group(1); V['v2_dp_' + i] += 1; V['v2_dd_' + i] = V['v2_day']
    m = re.search(r'draw:(\d+)', body)
    if m:
        fm = re.search(r'from:(\w+)', body); script = fm.group(1) if fm else 'V2_NAKSU'
        pool = []
        for i, w, c in _cards(script):
            V['v2_dk_' + i] = 0
            if w > 0 and (not c or ev(c, V)): pool.append((i, w))
        for _ in range(int(m.group(1))):
            if not pool: break
            tot = sum(w for _, w in pool); r = random.uniform(0, tot); k = len(pool) - 1
            for j, (_, w) in enumerate(pool):
                r -= w
                if r <= 0: k = j; break
            V['v2_dk_' + pool[k][0]] = 1; DECK_OFFER[pool[k][0]] += 1; pool.pop(k)
DECK_HOOK = deck_default
def fresh():
    V = collections.defaultdict(float)
    return V

# ---- 정책
def p_random(V, ch, f): return random.choice(ch)
def p_first(V, ch, f): return ch[0]
WARM = re.compile(r'감싼|안는|안고|같이|함께|식구|웃|고맙|도와|들인|사형|연이|곽두|소아|넌 컸')
BLOOD = re.compile(r'베|죽인|먼저|살초|혈검|목을|버릇대로|지난 삶|옛')
def p_warm(V, ch, f):
    w = [c for c in ch if WARM.search(c[0])]
    return random.choice(w) if w and random.random() < 0.8 else random.choice(ch)
def p_blood(V, ch, f):
    b = [c for c in ch if BLOOD.search(c[0])]
    return random.choice(b) if b and random.random() < 0.8 else random.choice(ch)

def trial(pol, n):
    out = collections.Counter(); lives = []; stats = collections.defaultdict(list); errs = collections.Counter(); picks_n = []
    for _ in range(n):
        V = fresh()
        try:
            r, picks = play(V, pol)
        except Exception as ex:
            errs[str(ex)[:80]] += 1; continue
        if r != 'ok': errs[r] += 1; continue
        out[int(V['v2_gm_end'])] += 1
        lives.append(V['v2_life'])
        picks_n.append(len(picks))
        for k in ('v2_gae', 'v2_hyeol', 'v2_hp', 'v2_coin', 'v2_aff_jinu', 'v2_aff_gwak', 'v2_aff_yeoni', 'v2_aff_soa', 'v2_ready', 'v2_soa_eye'):
            stats[k].append(V[k])
    tot = sum(out.values()) or 1
    return out, tot, lives, stats, errs, picks_n

GM = {0: '없음', 2: '피로 이김', 3: '값 치른 이김', 4: '온전한 이김'}
if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    random.seed(11)
    for name, pol in [('아무렇게나', p_random), ('식구 쪽', p_warm), ('옛 수법', p_blood)]:   # 첫 선택만은 0화에서 혈검을 영원히 쥐어 돈다(일부러)
        out, tot, lives, st, errs, pk = trial(pol, n)
        avg = lambda k: sum(st[k]) / max(1, len(st[k]))
        print(f'[{name}] 그믐: ' + ', '.join(f'{GM.get(k,k)} {round(v/tot*100)}%' for k, v in sorted(out.items())) +
              f' | 삶 평균 {sum(lives)/max(1,len(lives)):.1f} | 고른 횟수 {sum(pk)/max(1,len(pk)):.0f}')
        print('   11화 들머리: ' + ' '.join(f'{k[3:]}={avg(k):.1f}' for k in st))
        if errs: print('   오류:', dict(errs.most_common(4)))

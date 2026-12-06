#!/usr/bin/env python3
"""나날(V2_DAYS.nani) 균형 시험: 대본을 그대로 읽어 하루를 돌리고, 봇 정책별로 그믐 판정 분포를 본다."""
import re, random, sys, collections
SRC = sys.argv[1] if len(sys.argv) > 1 else 'unity-nani-v2/V2_DAYS.nani'
lines = [l.rstrip('\n') for l in open(SRC, encoding='utf-8')]
labels = {}
for i, l in enumerate(lines):
    if l.startswith('# '): labels[l[2:].strip()] = i

def ev(expr, V):
    e = expr.replace('&&', ' and ').replace('||', ' or ')
    e = re.sub(r'random\((\-?\d+),\s*(\-?\d+)\)', r'_r(\1,\2)', e)
    L = collections.defaultdict(float, V); L['_r'] = random.randint
    return eval(e, {}, L)

def cond(l):
    m = re.search(r'\sif:(\S+)\s*$', l)
    return (l[:m.start()], m.group(1)) if m else (l, None)

def run(label, V, pick_place, pick_choice, log):
    pc = labels[label] + 1; stack = []
    choices = []
    while pc < len(lines):
        raw = lines[pc].strip(); pc += 1
        if not raw or raw.startswith(';'): continue
        if raw.startswith('# '): continue
        body, c = cond(raw)
        if c and not raw.startswith('@choice') and not ev(c, V): continue
        if raw.startswith('@set '):
            k, e = body[5:].split('=', 1); V[k.strip()] = float(ev(e, V)); continue
        if raw.startswith('@goto '):
            tgt = body[6:].strip()
            if not tgt.startswith('#'): return tgt
            pc = labels[tgt[1:]] + 1; continue
        if raw.startswith('@gosub '):
            stack.append(pc); pc = labels[body[7:].strip().split('#')[-1]] + 1; continue
        if raw.startswith('@return'):
            if not stack: return 'return'
            pc = stack.pop(); continue
        if raw.startswith('@choice'):
            m = re.match(r'@choice "((?:[^"\\]|\\.)*)" goto:#(\S+)', raw)
            ok = (c is None) or bool(ev(c, V))
            choices.append((m.group(1), m.group(2), ok)); continue
        if raw.startswith('@stop'):
            avail = [x for x in choices if x[2]]
            k = pick_place(V, avail) if avail[0][1] in MORNING else pick_choice(V, avail)
            log.append(k[1]); choices = []
            pc = labels[k[1]] + 1; continue
    return 'end'

MORNING = set('E%d' % i for i in range(1, 13)) | {'Rest'}
def P_random(V, av): return random.choice(av)
def C_random(V, av): return random.choice(av)
def C_first(V, av): return av[0]
# 계획파: 뒷길 → 덫 → 삼형제 → 술병 → 탁진 순으로 챙기고, 일 안에서는 값이 큰 쪽을 고른다
PRI = ['E5', 'E4', 'E6', 'E7', 'E11', 'E9', 'E8', 'E10', 'E12', 'E3', 'E2', 'E1']
def P_smart(V, av):
    nm = {x[1]: x for x in av}
    if V['v2_hp'] <= 3 and 'Rest' in nm: return nm['Rest']
    for k in PRI:
        if k in nm: return nm[k]
    return av[0]
GOOD = ['E4b', 'E4a', 'E5b', 'E5a', 'E6c', 'E6b', 'E6a', 'E7a', 'E8b', 'E8a', 'E9a', 'E10a', 'E10b', 'E11a', 'E12a', 'E3b', 'E2a', 'E1b']
def C_smart(V, av):
    nm = {x[1]: x for x in av}
    for k in GOOD:
        if k in nm:
            if k == 'E5a' and V['v2_hp'] <= 5 and 'E5c' in nm: return nm['E5c']
            if k == 'E11a' and V['v2_gae'] < 22: return nm['E11b']
            return nm[k]
    return av[0]
# 식구만: 식구 일이 있으면 그것부터
def P_family(V, av):
    nm = {x[1]: x for x in av}
    for k in ['E8', 'E10', 'E9', 'E7']:
        if k in nm: return nm[k]
    return random.choice(av)
# 지난 삶의 수법(혈기 쌓이는 쪽)에 기대는 쪽
def P_blood(V, av):
    nm = {x[1]: x for x in av}
    for k in ['E12', 'E4', 'E5']:
        if k in nm: return nm[k]
    return random.choice(av)
def C_blood(V, av):
    nm = {x[1]: x for x in av}
    for k in ['E12b', 'E4c', 'E5a', 'E2b', 'E9b']:
        if k in nm: return nm[k]
    return random.choice(av)

def day(V, pp, pc):
    log = []; run('Day', V, pp, pc, log); return log

def life(pp, pc, carry=None):
    V = collections.defaultdict(float)
    # 첫 이레(3화): 2화 뒤 값
    V.update(v2_life=1, v2_day=1, v2_hp=10, v2_hpmax=10, v2_gae=6, v2_coin=4, v2_aff_seok=1)
    if carry: V.update(carry)
    run('InitLife', V, pp, pc, [])
    for _ in range(3): day(V, pp, pc)
    know = {k: V[k] for k in V if k.startswith('v2_k_') or k in ('v2_gae', 'v2_m1', 'v2_m2', 'v2_m4')}
    return V, know

def second(pp, pc, know, life_no=2):
    V = collections.defaultdict(float); V.update(know)
    V.update(v2_life=life_no, v2_hpmax=12, v2_hp=12, v2_coin=0)
    if life_no == 2: V['v2_gae'] += 5   # 7화 물지게 깨침
    V['v2_day'] = 1
    run('InitLife', V, pp, pc, [])
    for _ in range(3): day(V, pp, pc)
    if V['v2_coin'] >= 40: V['v2_alarm'] = 1; V['v2_coin'] = 0
    else: V['v2_hp'] -= 3
    V['v2_aff_yeoni'] += 1                       # 7화 장터(P3/P4)
    V['v2_aff_seok'] += 2; V['v2_gae'] += 10; V['v2_aff_jinu'] += 1; V['v2_aff_gwak'] += 1; V['v2_aff_yeoni'] += 1   # 8화
    run('Judge', V, pp, pc, [])
    return V

def trial(pp, pc, n=2000):
    res = collections.Counter(); tries = []
    for _ in range(n):
        _, know = life(pp, pc)
        for t in range(1, 6):
            V = second(pp, pc, know, life_no=1 + t)
            r = V['v2_ready']
            out = 'lose' if r <= 3 else ('part' if r <= 5 else 'win')
            if t == 1: res[out] += 1
            if out != 'lose': tries.append(t); break
            know = {k: V[k] for k in V if k.startswith('v2_k_') or k in ('v2_gae', 'v2_m1', 'v2_m2', 'v2_m4')}
        else: tries.append(9)
    c = collections.Counter(tries)
    return {k: round(v / n * 100) for k, v in res.items()}, {k: round(v / n * 100) for k, v in sorted(c.items())}

if __name__ == '__main__':
    random.seed(7)
    for name, pp, pc in [('아무렇게나', P_random, C_random), ('식구만', P_family, C_random), ('옛 수법에 기댐', P_blood, C_blood), ('계획파', P_smart, C_smart)]:
        first, tries = trial(pp, pc)
        print(f'{name:6s} 첫 그믐: {first}  몇 번째에 넘나(%): {tries}')

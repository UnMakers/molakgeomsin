#!/usr/bin/env python3
"""그림 넘김 점검: 대본을 위에서 아래로 따라가며 어색한 그림 전환 자리를 찾는다.
  A 같은 장면 다시 부름 → 서 있던 인물이 내려갔다 다시 미끄러져 들어온다
  B 글 없이 장면이 두 번 연달아 바뀐다(번짐 두 번)
  C 글 없이 세운 인물을 곧바로 바꾸거나 내린다(깜박임)
  D 컷신(v2cg) 위에 인물을 세운다
  E 인물을 세우고 글 없이 장면을 바꾼다(인물이 보이지도 않고 사라짐)
  F 컷신에서 글 없이 바로 다른 장면으로(컷신이 번짐 도중에 사라짐)
  G @page 없이 장면이 바뀌는데 바로 앞 줄이 대사(말하는 사람이 바뀐 장면에 그대로 이어지는 듯 보임)
라벨에서 상태를 모른 채로 시작하므로(어디서 뛰어올지 모른다) 라벨 바로 뒤의 판단은 건너뛴다.
  python3 tools/art_lint.py [파일들]
"""
import sys, glob, os, re
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'unity-nani-v2')
files = sys.argv[1:] or sorted(glob.glob(os.path.join(D, 'V2_*.nani')))

def person(c):
    if not c or c == 'none': return ''
    m = re.match(r'(n_[a-z]+)', c)
    return m.group(1) if m else c

total = 0
for p in files:
    name = os.path.basename(p)
    L = [l.rstrip('\r\n') for l in open(p, encoding='utf-8')]
    scene = None; char = None; known = False
    text_since_scene = True; text_since_char = True
    last_kind = ''; prev_line = ''
    out = []
    for i, l in enumerate(L, 1):
        s = l.strip()
        if s.startswith('# '):
            known = False; scene = None; char = None; text_since_scene = text_since_char = True; continue
        if not s or s.startswith(';'): continue
        cond = ' if:' in s
        if s.startswith('@art'):
            m = re.search(r'scene:(\S+)', s)
            if m and not cond:
                ns = m.group(1)
                if known and ns == scene and char and char != 'none':
                    out.append((i, 'A', f'같은 장면 {ns} 다시 부름 — {char} 내려갔다 다시 듦'))
                if known and not text_since_scene and scene is not None and ns != scene:
                    out.append((i, 'B', f'글 없이 장면 연달아 {scene} → {ns}'))
                if known and char and char != 'none' and not text_since_char and ns != scene:
                    out.append((i, 'E', f'{char} 세우고 글 없이 장면 {ns}'))
                if known and scene and scene.startswith('v2cg') and not text_since_scene and ns != scene:
                    out.append((i, 'F', f'컷신 {scene} 글 없이 넘어감'))
                if (prev_line.startswith('"') or prev_line.startswith('「')) and ns != scene and last_kind == 'text':
                    out.append((i, 'G', f'대사 바로 뒤 @page 없이 장면 {ns}'))
                scene = ns; known = True; char = None; text_since_scene = False
                last_kind = 'art'
            m = re.search(r'char:(\S+)', s)
            if m and not cond:
                nc = m.group(1)
                if known and char and char != 'none' and nc != char and not text_since_char and person(nc) != person(char):
                    out.append((i, 'C', f'{char} 글 없이 곧바로 {nc}'))
                if known and scene and scene.startswith('v2cg') and nc != 'none':
                    out.append((i, 'D', f'컷신 {scene} 위에 {nc}'))
                char = nc; text_since_char = False
                last_kind = 'art'
            continue
        if s.startswith('@page') or s.startswith('@chapter') or s.startswith('@black'):
            last_kind = 'page'; prev_line = ''; continue
        if s.startswith('@goto') and not cond: known = False
        if s.startswith('@') and not s.startswith('@print'): continue
        text_since_scene = text_since_char = True; last_kind = 'text'; prev_line = s
    for i, k, msg in out:
        print(f'{name}:{i} [{k}] {msg}')
    total += len(out)
print('합계', total)

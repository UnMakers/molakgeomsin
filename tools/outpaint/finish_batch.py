# 이어붙인 결과 → 배경 오리기 → 원래 칸은 원본 알파 살리기 → 원래 표정 얼굴 얹기 (2026-12-13)
# 쓰는 법: python3 finish_batch.py 작업폴더(meta.json, *_mask.npy) 원본폴더 결과폴더 출력폴더
import sys, os, json, shutil, numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from cutout import cutout

WK, D, R, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
meta = json.load(open(os.path.join(WK, 'meta.json')))
pick = {'cheongun':9103,'dan_angry':9101,'dan_b':9201,'dan_smile':9101,'gwimyeonmob':9102,'hahubro':9102,'heodam':9102,
        'macheolgu':9101,'ojin':9103,'oryang':9101,'seokun':9101,'soa_b':9101,'soa_patch':9101,'soa_patch_angry':9101,
        'takjin':9101,'yangcheok_mask':9101}
# 표정: (바탕, 얼굴 타원 cx,cy,rx,ry — 원래 화폭 좌표, None이면 달라진 화소 전부)
expr = {'dan_angry':(['dan_sad'],(416,384,140,120)),
        'seokun':(['seokun_angry','seokun_sad','seokun_smile'],(440,373,115,125)),
        'soa_patch_angry':(['soa_patch_smile','soa_patch_smile2'],None),
        'takjin':(['takjin_angry','takjin_sad','takjin_smile'],(440,253,95,100))}
same = {'macheolgu':['macheolgu_angry','macheolgu_sad','macheolgu_smile'], 'soa_b':['soa_patch_b']}

def orig(n):
    o = Image.open(os.path.join(D, f'char_n_{n}.png')).convert('RGBA')
    w = Image.new('RGB', o.size, (255,255,255)); w.paste(o, (0,0), o)
    return np.array(w).astype(np.float32), np.array(o).astype(int)

for n, s in pick.items():
    p = os.path.join(OUT, f'char_n_{n}.png')
    cutout(os.path.join(R, f'{n}_{s}.png'), os.path.join(D, f'char_n_{n}.png'), p)
    m = np.load(os.path.join(WK, f'{n}_mask.npy')); pl = meta[n]['padL']; W = meta[n]['W']
    im = np.array(Image.open(p).convert('RGBA')).astype(np.float32)
    ao = np.zeros(m.shape, np.float32); ao[:, pl:pl+W] = orig(n)[1][:, :, 3]
    im[:, :, 3] = np.maximum(im[:, :, 3], ao * np.clip(1 - m, 0, 1))   # 원래 칸은 원본 알파 — 흰 옷이 안 뚫린다
    Image.fromarray(np.clip(im, 0, 255).astype(np.uint8), 'RGBA').save(p)

for b, (exs, el) in expr.items():
    B = np.array(Image.open(os.path.join(OUT, f'char_n_{b}.png')).convert('RGBA')).astype(np.float32)
    pl = meta[b]['padL']; H, W = meta[b]['H'], meta[b]['W']
    _, ob = orig(b)
    for e in exs:
        ew, eo = orig(e)
        d = (np.abs(eo - ob).max(axis=2) > 30).astype(np.uint8)
        d = cv2.dilate(d, np.ones((25,25), np.uint8))
        if el:
            z = np.zeros((H, W), np.uint8); cv2.ellipse(z, el[:2], el[2:], 0, 0, 360, 1, -1); d &= z
        mk = cv2.GaussianBlur(d.astype(np.float32), (0,0), 6)[..., None]
        out = B.copy(); reg = out[:, pl:pl+W, :3]
        out[:, pl:pl+W, :3] = reg * (1 - mk) + ew * mk
        Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(OUT, f'char_n_{e}.png'))
for b, es in same.items():
    for e in es: shutil.copy(os.path.join(OUT, f'char_n_{b}.png'), os.path.join(OUT, f'char_n_{e}.png'))
print('done', len(os.listdir(OUT)))

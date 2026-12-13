import sys, numpy as np, cv2
from PIL import Image
def cutout(gen_path, orig_path, out_path, X0=680, X1=724, close=10, back=10):
    g=np.array(Image.open(gen_path).convert('RGB')).astype(np.uint8)
    o=np.array(Image.open(orig_path).convert('RGBA'))
    H,W=g.shape[:2]
    mn=g.min(axis=2)
    dark=(mn<200).astype(np.uint8)
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*close+1,2*close+1))
    wall=cv2.dilate(dark,k)
    free=((mn>=205)&(wall==0)).astype(np.uint8)
    # 바깥(테두리)에 닿은 빈칸만 배경
    n,lab=cv2.connectedComponents(free,connectivity=4)
    # 아래 가장자리는 씨앗으로 쓰지 않는다 — 허벅지에서 끊긴 흰 옷자락이 배경으로 먹히지 않게
    border=set(np.unique(np.concatenate([lab[0],lab[:-40,0],lab[:-40,-1]])))-{0}
    bg=np.isin(lab,list(border)).astype(np.uint8)
    kb=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*back+1,2*back+1))
    bg=cv2.dilate(bg,kb) & (mn>=200).astype(np.uint8)   # 머리칼 사이 틈까지 배경으로 먹지 않게, 조금만 되돌린다   # 막느라 줄인 만큼 되돌리되 선은 안 먹는다
    a_new=(1-bg)*255
    a_new=cv2.GaussianBlur(a_new.astype(np.float32),(3,3),0)
    m=np.zeros((H,W),np.float32)
    for x in range(X0,X1): m[:,x]=(x-X0)/(X1-X0)
    m[:,X1:]=1.0
    a_old=np.zeros((H,W),np.float32); a_old[:,:o.shape[1]]=o[:,:,3]
    a=a_new   # 이음매 양쪽 결이 같게 — 원래 쪽도 같은 방법으로 오린다
    rgb=g.copy()   # 생성본 왼쪽은 원본을 흰 바탕에 얹은 것 그대로(원본의 투명 칸 색은 쓰지 않는다)
    out=np.dstack([rgb,np.clip(a,0,255).astype(np.uint8)])
    Image.fromarray(out,'RGBA').save(out_path)
if __name__=='__main__': cutout(*sys.argv[1:4])

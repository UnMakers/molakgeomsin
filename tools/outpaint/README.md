# 잘린 그림 이어붙이기 (아웃페인팅) — 2026-12-13 정함

언메이커: 앞으로 잘린 부분을 이어붙일 때는 이 방법으로 한다.

- 기본 그림은 지금처럼 animagine-xl-4.0-opt 로 뽑는다.
- 이어붙이기만 **ControlNet Union SDXL(promax) 의 repaint** + animagine + DifferentialDiffusion + InpaintModelConditioning (모두 ComfyUI 기본 노드, `controlnet-union-sdxl.safetensors` 는 이미 있음).
- 넣는 그림 둘:
  - `*_in.png` : 흰 바탕에 얹은 원화를 늘린 화폭. 새로 그릴 곳은 알파 0(이음매 쪽 44px 는 0→1 경사). LoadImage 의 MASK 가 곧 칠할 곳.
  - `*_ctl.png`: 같은 화폭에서 칠할 곳을 검게(0) 칠한 것 — repaint 조건 그림.
- 흐려지며 잘린 가장자리는 흐려지기 시작하는 곳부터 다시 그리게 마스크를 잡는다(백야: x=680부터, 오른쪽으로 256px 늘림).
- 결과는 ImageCompositeMasked 로 원래 칸을 그대로 되돌린다(얼굴·몸은 한 픽셀도 안 바뀐다).
- 배경 지우기: `cutout.py 생성본 원화 결과` — 선을 10px 부풀려 막은 뒤 테두리에 닿은 흰 칸만 배경으로, 같은 만큼 되돌린다. 이음매 양쪽을 같은 방법으로 오려 경계가 안 보인다.
- 결과 가장자리(3px)에 그림이 닿으면 다시 잘린 것 — 씨앗을 바꿔 닿지 않는 것을 고른다.
- 표정 그림은 따로 이어붙이지 않는다(아래 「표정」).
- 손대기 전 원본은 `C:\Projects\RuinedSword\Logs\art_원본_<날짜>\char_*_원본.png` 와 저장소 `art-v2/portraits_원본/` 에 둔다.
- 쓴 값: steps 30, cfg 5, euler_ancestral, ControlNet 세기 0.9(끝 0.9).

## 표정 (2026-12-13 언메이커)
표정 그림은 따로 이어붙이지 않는다. **이어붙인 기본 그림 하나에서 얼굴만 다시 뽑는다** — 몸·머리칼·옷이 표정마다 똑같다.
- 얼굴 타원(백야: 가운데 405,318 / 반지름 100×82, 14px 흐림)만 알파 0 으로 두고 jobs_c52 의 i2i 틀(VAEEncode + SetLatentNoiseMask), denoise 0.68.
- 결과는 그 타원 안의 색만 기본 그림에 얹는다(알파는 기본 그림 그대로).

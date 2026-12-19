#!/usr/bin/env python3
"""온무빙 PWA 앱 아이콘 생성기 (한 번의 리샘플링 + 정밀 중앙 배치).

원본: attachments/2026-12-19/IMG_7282-...(jpg)  (인스타 프로필 캡처 350x321)
- 원본에서 검정 잉크 마스크를 뽑아 4배 초해상 캔버스에 배치한 뒤, 목표 크기로 '한 번만' 다운샘플한다.
- 최종 래스터에서 검정 픽셀 바운딩 박스 중심이 캔버스 중심과 일치하도록 서브픽셀 보정을 반복한다.
- 광학 보정값(dx, dy)은 같은 파이프라인으로 적용된다.
"""
from PIL import Image
import numpy as np
import os, json, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(HERE)                       # work/on_moving
ROOT = os.path.dirname(os.path.dirname(WS))      # workspace
SRC = os.path.join(ROOT, "attachments", "2026-12-19", "IMG_7282-9dbc0f454ff84b5098ec37d47654a621.jpg")
ICONS = os.path.join(WS, "icons")
SHOTS = os.path.join(WS, "screenshots")

SS = 8  # supersample factor


def load_ink_mask(level_lo=0.30, level_hi=0.60):
    """원본 JPEG → 잉크 정도 0..1 (검정 1, 흰 배경 0). 회색 원 테두리·JPEG 노이즈는 눌러 없앤다."""
    a = np.asarray(Image.open(SRC).convert("L"), dtype=np.float32)
    ink = 1.0 - a / 255.0
    ink = np.clip((ink - 0.10) / (0.60 - 0.10), 0.0, 1.0)   # 밝은 회색 원 테두리 제거
    ink = ink * ink * (3 - 2 * ink)                          # smoothstep
    ink = np.clip((ink - level_lo) / (level_hi - level_lo), 0.0, 1.0)  # 경계 세우기
    return ink


def crop_content(mask, pad=0):
    m = mask > 0.5
    ys, xs = np.nonzero(m)
    x0, y0 = max(int(xs.min()) - pad, 0), max(int(ys.min()) - pad, 0)
    x1, y1 = min(int(xs.max()) + pad, mask.shape[1] - 1), min(int(ys.max()) + pad, mask.shape[0] - 1)
    return mask[y0:y1 + 1, x0:x1 + 1]


def tight_bbox(a, thresh=128):
    m = a < thresh
    ys, xs = np.nonzero(m)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def place(mask, size, width_frac, dx=0.0, dy=0.0, max_iter=8):
    """mask 잉크 폭 = width_frac*size 로 배치. dx/dy = 최종 픽셀 단위 추가 이동(+,+ = 오른쪽/아래)."""
    H, W = mask.shape
    big = size * SS
    scale = (width_frac * size * SS) / W
    nw, nh = int(round(W * scale)), int(round(H * scale))
    src = Image.fromarray((mask * 255).astype(np.uint8), "L").resize((nw, nh), Image.LANCZOS)
    base = np.zeros((big, big), dtype=np.float32)

    def compose(ox, oy):
        canvas = base.copy()
        im = src.transform((big, big), Image.AFFINE, (1, 0, -ox, 0, 1, -oy), resample=Image.BICUBIC)
        canvas += np.asarray(im, dtype=np.float32) / 255.0
        return np.clip(canvas, 0, 1)

    ox = (big - nw) / 2.0
    oy = (big - nh) / 2.0
    canvas = compose(ox, oy)

    for _ in range(max_iter):
        small = np.asarray(Image.fromarray((canvas * 255).astype(np.uint8), "L").resize((size, size), Image.LANCZOS),
                           dtype=np.float32)
        x0, y0, x1, y1 = tight_bbox(small)
        ex = (x0 + x1) / 2.0 - (size - 1) / 2.0
        ey = (y0 + y1) / 2.0 - (size - 1) / 2.0
        if abs(ex) <= 0.01 and abs(ey) <= 0.01:
            break
        ox -= ex * SS
        oy -= ey * SS
        canvas = compose(ox, oy)

    if dx or dy:
        canvas = compose(ox + dx * SS, oy + dy * SS)

    small = np.asarray(Image.fromarray((canvas * 255).astype(np.uint8), "L").resize((size, size), Image.LANCZOS),
                       dtype=np.float32) / 255.0
    rgb = 255.0 - small * 255.0
    return Image.fromarray(np.stack([rgb] * 3, axis=-1).round().astype(np.uint8), "RGB")


def measure(img, label=""):
    a = np.asarray(img.convert("L"), dtype=np.float32)
    H, W = a.shape
    x0, y0, x1, y1 = tight_bbox(a)
    w = (255.0 - a)
    wm = w * (a < 200)
    gy, gx = np.mgrid[0:H, 0:W]
    tot = wm.sum()
    return {
        "label": label, "size": f"{W}x{H}",
        "bbox": [x0, y0, x1, y1], "ink": f"{x1-x0+1}x{y1-y0+1}",
        "bbox_center": [round((x0 + x1) / 2, 2), round((y0 + y1) / 2, 2)],
        "offset_from_center": [round((x0 + x1) / 2 - (W - 1) / 2, 2), round((y0 + y1) / 2 - (H - 1) / 2, 2)],
        "margins_LTRB": [x0, y0, W - 1 - x1, H - 1 - y1],
        "centroid": [round(float((wm * gx).sum() / tot), 2), round(float((wm * gy).sum() / tot), 2)],
        "centroid_off": [round(float((wm * gx).sum() / tot) - (W - 1) / 2, 2),
                         round(float((wm * gy).sum() / tot) - (H - 1) / 2, 2)],
    }


def build_all(width_frac=0.705, opt_down=0.0195, outdir=ICONS, dry=False):
    """opt_down: 캔버스 높이 대비 광학 보정 비율(아래로). 0이면 바운딩 박스 정중앙."""
    ink = crop_content(load_ink_mask(), pad=0)
    specs = [("icon-512.png", 512, width_frac), ("icon-192.png", 192, width_frac),
             ("apple-touch-icon.png", 180, width_frac), ("favicon-32.png", 32, 0.84),
             ("icon-512-maskable.png", 512, 0.562)]
    results = {}
    for name, size, wf in specs:
        dy = opt_down * size * (wf / width_frac)   # 마스커블은 잉크가 작은 만큼 보정도 비례해서
        img = place(ink, size, wf, 0.0, dy)
        results[name] = measure(img, name)
        if not dry:
            img.save(os.path.join(outdir, name), optimize=True)
    print(json.dumps({"source_ink_crop": list(ink.shape), "opt_down": opt_down, "results": results},
                     ensure_ascii=False, indent=1))
    return results


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "report"
    if mode == "report":
        out = [measure(Image.open(os.path.join(ICONS, f)), f)
               for f in ["icon-512.png", "icon-192.png", "apple-touch-icon.png", "icon-512-maskable.png", "favicon-32.png"]]
        print(json.dumps(out, ensure_ascii=False, indent=1))

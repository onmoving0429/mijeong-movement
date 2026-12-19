#!/usr/bin/env python3
"""앱 아이콘 미리보기 목업 (1000x1000).

- 배경: 대각선 그라데이션 없이 균일한 톤 → 목업 자체가 기울어 보이지 않게.
- squircle: 캔버스 정중앙(500,500)에 648px, iOS와 같은 모서리 비율(22.4%).
- 로고: squircle 정중앙에 아이콘과 같은 파이프라인으로 배치 → 바운딩 박스 중심 = 타일 중심.
"""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import build_icons as B

C = 1000            # canvas
TILE = 648          # squircle size
RADIUS = int(round(TILE * 0.224))


def squircle_mask(size, radius, ss=4):
    big = size * ss
    im = Image.new("L", (big, big), 0)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, big - 1, big - 1], radius=radius * ss, fill=255)
    im = im.resize((size, size), Image.LANCZOS)
    return np.asarray(im, dtype=np.float32) / 255.0


def radial_bg(size=C, top=(247, 247, 248), bottom=(238, 238, 240)):
    """아주 옅은 세로 방향 톤 (좌우 대칭, 대각선 없음)."""
    t = np.linspace(0, 1, size, dtype=np.float32)[:, None]
    tone = np.array(top, dtype=np.float32) * (1 - t) + np.array(bottom, dtype=np.float32) * t
    return np.repeat(tone[:, None, :], size, axis=1)


def build(dx=0.0, dy=0.0, logo_frac=0.705, out=None, guides=False):
    ink = B.crop_content(B.load_ink_mask(), pad=0)

    # 로고: 타일 크기 기준으로 렌더 (한 번의 리샘플링)
    logo = B.place(ink, TILE, logo_frac, dx, dy)
    logo_rgb = np.asarray(logo, dtype=np.float32) / 255.0

    mask = squircle_mask(TILE, RADIUS)
    tile = logo_rgb * 255.0   # 흰 바탕 + 검정 로고

    canvas = radial_bg()
    x0 = (C - TILE) // 2
    y0 = (C - TILE) // 2

    # 그림자 (살짝 아래로, 부드럽게)
    sh = Image.new("L", (C, C), 0)
    sh.paste(Image.fromarray((mask * 255).astype(np.uint8)), (x0, y0 + 6))
    sh = sh.filter(ImageFilter.GaussianBlur(22))
    sha = np.asarray(sh, dtype=np.float32) / 255.0 * 0.10
    canvas = canvas * (1 - sha[..., None]) + np.array([120, 120, 130], dtype=np.float32) * sha[..., None]

    # 타일 합성
    region = canvas[y0:y0 + TILE, x0:x0 + TILE]
    m = mask[..., None]
    canvas[y0:y0 + TILE, x0:x0 + TILE] = region * (1 - m) + tile * m

    img = Image.fromarray(np.clip(canvas, 0, 255).round().astype(np.uint8), "RGB")

    if guides:
        d = ImageDraw.Draw(img)
        d.rectangle([x0, y0, x0 + TILE - 1, y0 + TILE - 1], outline=(255, 0, 0))
        d.line([(C // 2, 0), (C // 2, C)], fill=(0, 120, 255))
        d.line([(0, C // 2), (C, C // 2)], fill=(0, 120, 255))

    if out:
        img.save(out)

    # 측정
    tile_center = (x0 + TILE / 2, y0 + TILE / 2)
    a = np.asarray(img.convert("L"), dtype=np.float32)
    m2 = a < 128
    ys, xs = np.nonzero(m2)
    ink_c = ((xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2)
    return dict(out=out, canvas=C, tile=[x0, y0, TILE, TILE], tile_center=tile_center,
                ink_bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
                ink_size=[int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)],
                ink_center=[round(ink_c[0], 2), round(ink_c[1], 2)],
                ink_off_from_tile_center=[round(ink_c[0] - tile_center[0], 2), round(ink_c[1] - tile_center[1], 2)],
                margins_in_tile=[int(xs.min() - x0), int(ys.min() - y0), int(x0 + TILE - 1 - xs.max()), int(y0 + TILE - 1 - ys.max())])


if __name__ == "__main__":
    dx = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
    dy = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(WS, "screenshots", "app-icon-preview.png")
    print(json.dumps(build(dx, dy, out=out), ensure_ascii=False, indent=1))

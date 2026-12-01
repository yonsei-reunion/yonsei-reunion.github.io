"""'시간 여행' 페이지(memories.md)의 링크 미리보기 이미지 src/content/og-memories.jpg를 만든다.

사용법 (저장소 루트에서):
    python3 scripts/og-memories/make_og_memories.py

필요한 것: Pillow, Noto Sans CJK 글꼴(/usr/share/fonts/opentype/noto/)

오른쪽 카드 4장은 각 사이트를 보여 주는 이미지다.
- 모집요강:   src/content/memory-atdt-4.jpg
- 합격자 명단: src/content/memory-unions-3.jpg (이름 부분은 이미 흐리게 처리된 스크린숏)
- 캠퍼스 게임: campus-game-og.jpg (https://yonsei-1997.benelog.net/og.jpg 사본)
- 신촌 사진:   src/content/memory-seoul-2.jpg
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CONTENT = ROOT / "src" / "content"
OUT = CONTENT / "og-memories.jpg"

W, H = 1200, 630
S = 2  # 2배로 그린 뒤 줄여서 가장자리를 매끄럽게
NAVY = (0, 32, 91)
STRIPE = (32, 80, 162)
TEXT_SUB = (205, 214, 235)
FONT_DIR = Path("/usr/share/fonts/opentype/noto")


def font(weight, size):
    # NotoSansCJK-*.ttc의 index 1이 KR
    return ImageFont.truetype(str(FONT_DIR / f"NotoSansCJK-{weight}.ttc"), size * S, index=1)


def draw_logo(d, cx, cy, r):
    cx, cy, r = cx * S, cy * S, r * S
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline="white", width=3 * S)
    k = r / 40

    def pt(x, y):
        return (cx + (x - 50) * k, cy + (y - 50) * k)

    w = int(6 * k)
    d.line([pt(36, 31), pt(50, 51), pt(64, 31)], fill="white", width=w, joint="curve")
    d.line([pt(50, 51), pt(50, 71)], fill="white", width=w)
    for x, y in [pt(36, 31), pt(64, 31), pt(50, 71)]:
        rr = 3 * k
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill="white")


def card(im, path, crop, x, y, w):
    """흰 테두리와 그림자가 있는 사진 카드를 (x, y)에 너비 w로 붙인다."""
    src = Image.open(path).convert("RGB")
    if crop:
        src = src.crop(crop)
    h = round(w * src.height / src.width)
    src = src.resize((w * S, h * S), Image.LANCZOS)
    b = 5 * S
    framed = Image.new("RGB", (src.width + 2 * b, src.height + 2 * b), "white")
    framed.paste(src, (b, b))

    x, y = x * S, y * S
    shadow = Image.new("L", im.size, 0)
    ImageDraw.Draw(shadow).rounded_rectangle(
        [x + 6 * S, y + 10 * S, x + framed.width + 6 * S, y + framed.height + 10 * S],
        radius=6 * S, fill=150)
    im.paste((0, 8, 30), (0, 0), shadow.filter(ImageFilter.GaussianBlur(12 * S)))

    mask = Image.new("L", framed.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, framed.width - 1, framed.height - 1], radius=4 * S, fill=255)
    im.paste(framed, (x, y), mask)


def main():
    im = Image.new("RGB", (W * S, H * S), NAVY)
    d = ImageDraw.Draw(im)
    d.rectangle([0, (H - 10) * S, W * S, H * S], fill=STRIPE)

    draw_logo(d, 115, 170, 32)
    d.text((80 * S, 242 * S), "졸업생 재상봉 기념집", font=font("Regular", 25), fill=TEXT_SUB)
    d.text((76 * S, 318 * S), "시간 여행", font=font("Bold", 84), fill="white")
    sub = font("Regular", 25)
    d.text((80 * S, 470 * S), "PC통신 모집요강 · 합격자 명단", font=sub, fill=TEXT_SUB)
    d.text((80 * S, 510 * S), "캠퍼스 게임 · 2000년대 초 신촌·서울 사진", font=sub, fill=TEXT_SUB)

    # 뒤에 붙인 카드가 앞에 온다
    card(im, CONTENT / "memory-atdt-4.jpg", (230, 13, 1180, 560), 585, 48, 360)
    card(im, CONTENT / "memory-unions-3.jpg", (165, 150, 1210, 700), 850, 92, 330)
    card(im, CONTENT / "memory-seoul-2.jpg", (296, 95, 1092, 655), 598, 305, 300)
    card(im, HERE / "campus-game-og.jpg", None, 800, 335, 385)

    im.resize((W, H), Image.LANCZOS).save(OUT, quality=88, optimize=True, progressive=True)
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

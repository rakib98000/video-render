import os, math
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080

def load_font(size, bold=False):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
    ]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

FONT_CHAT = load_font(30, bold=True)
FONT_YELL = load_font(38, bold=True)
FONT_Q = load_font(150, bold=True)

def draw_stickman(draw, x, y, scale=1.0, color=(255, 255, 255), wave=0.0, run_phase=0.0, holding_controller=False):
    s = scale
    head_r = int(20 * s)
    body_len = int(58 * s)
    hip_y = int(y)
    shoulder_y = hip_y - body_len
    head_y = shoulder_y - head_r - int(4 * s)
    lw = max(3, int(5 * s))

    draw.ellipse([x - head_r, head_y - head_r, x + head_r, head_y + head_r], outline=color, width=lw)
    draw.line([x, shoulder_y, x, hip_y], fill=color, width=lw)

    if run_phase != 0.0:
        stride = math.sin(run_phase) * 32 * s
        lift = abs(math.cos(run_phase)) * 14 * s
        draw.line([x, hip_y, x - stride, hip_y + int(48 * s) - lift], fill=color, width=lw)
        draw.line([x, hip_y, x + stride, hip_y + int(48 * s)], fill=color, width=lw)
    else:
        draw.line([x, hip_y, x - int(16 * s), hip_y + int(48 * s)], fill=color, width=lw)
        draw.line([x, hip_y, x + int(16 * s), hip_y + int(48 * s)], fill=color, width=lw)

    if holding_controller:
        draw.line([x, shoulder_y + int(10 * s), x - int(25 * s), shoulder_y + int(28 * s)], fill=color, width=lw)
        draw.line([x, shoulder_y + int(10 * s), x + int(25 * s), shoulder_y + int(28 * s)], fill=color, width=lw)
        draw.rounded_rectangle(
            [x - int(20 * s), shoulder_y + int(20 * s), x + int(20 * s), shoulder_y + int(38 * s)],
            radius=6, fill=(225, 35, 55), outline=(255, 255, 255), width=2
        )
    elif wave != 0.0:
        draw.line([x, shoulder_y + int(10 * s), x - int(20 * s), shoulder_y + int(40 * s)], fill=color, width=lw)
        wx = x + int((28 + math.sin(wave) * 16) * s)
        wy = shoulder_y - int((22 + math.cos(wave) * 10) * s)
        draw.line([x, shoulder_y + int(10 * s), wx, wy], fill=color, width=lw)
    elif run_phase != 0.0:
        swing = math.cos(run_phase) * 26 * s
        draw.line([x, shoulder_y + int(10 * s), x - swing, shoulder_y + int(36 * s)], fill=color, width=lw)
        draw.line([x, shoulder_y + int(10 * s), x + swing, shoulder_y + int(36 * s)], fill=color, width=lw)
    else:
        draw.line([x, shoulder_y + int(10 * s), x - int(18 * s), shoulder_y + int(40 * s)], fill=color, width=lw)
        draw.line([x, shoulder_y + int(10 * s), x + int(18 * s), shoulder_y + int(40 * s)], fill=color, width=lw)

def draw_house(draw, x, y, w, h, is_white=True):
    bg = (242, 244, 248) if is_white else (20, 22, 28)
    fg = (25, 28, 35) if is_white else (235, 238, 245)
    roof = (210, 215, 225) if is_white else (12, 14, 18)

    draw.rectangle([x, y, x + w, y + h], fill=bg, outline=fg, width=5)
    draw.polygon([(x - 24, y), (x + w // 2, y - 95), (x + w + 24, y)], fill=roof, outline=fg)

    win_color = (55, 65, 80) if is_white else (38, 42, 52)
    for wx in [x + int(w * 0.18), x + int(w * 0.62)]:
        wy = y + int(h * 0.18)
        ww, wh = int(w * 0.2), int(h * 0.24)
        draw.rectangle([wx, wy, wx + ww, wy + wh], fill=win_color, outline=fg, width=4)
        if not is_white:
            draw.ellipse([wx + 12, wy + wh // 2 - 5, wx + 22, wy + wh // 2 + 5], fill=(255, 255, 255))
            draw.ellipse([wx + ww - 22, wy + wh // 2 - 5, wx + ww - 12, wy + wh // 2 + 5], fill=(255, 255, 255))

    dw, dh = int(w * 0.22), int(h * 0.38)
    dx = x + w // 2 - dw // 2
    dy = y + h - dh
    draw.rectangle([dx, dy, dx + dw, dy + dh], fill=(125, 130, 140) if is_white else (55, 60, 70), outline=fg, width=4)

def draw_chat_box(messages):
    box_x, box_y = 45, 40
    box_w = 880
    box_h = 44 + len(messages) * 48
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    odraw.rounded_rectangle(
        [box_x, box_y, box_x + box_w, box_y + box_h],
        radius=16, fill=(10, 12, 18, 200), outline=(95, 105, 125, 225), width=3
    )
    for i, (sender, text, col) in enumerate(messages):
        ty = box_y + 18 + i * 46
        odraw.text((box_x + 24, ty), f"[{sender}]: ", font=FONT_CHAT, fill=col)
        prefix_w = odraw.textlength(f"[{sender}]: ", font=FONT_CHAT)
        odraw.text((box_x + 24 + prefix_w, ty), text, font=FONT_CHAT, fill=(255, 255, 255))
    return overlay

def draw_speech(draw, x, y, text, color=(255, 240, 80)):
    tw = draw.textlength(text, font=FONT_YELL)
    px = max(30, min(W - tw - 50, x - tw // 2))
    draw.rounded_rectangle([px - 18, y - 12, px + tw + 18, y + 48], radius=14, fill=(15, 15, 20), outline=color, width=3)
    draw.text((px, y), text, font=FONT_YELL, fill=color)

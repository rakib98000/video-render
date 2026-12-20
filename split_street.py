import os, math, subprocess
from PIL import Image, ImageDraw
from scene_draw import W, H, FONT_Q, draw_stickman, draw_house, draw_chat_box, draw_speech

FPS = int(os.environ.get("FPS", 30))

AUDIO_FILE = next(
    (f for f in ["voice.mp3", "voice.wav", "voice.m4a", "audio.mp3", "audio.wav", "audio.m4a"] if os.path.exists(f)),
    None
)
if not AUDIO_FILE:
    raise FileNotFoundError("Upload your audio file named voice.mp3 or audio.mp3 to the repo root!")

dur_cmd = subprocess.check_output([
    "ffprobe", "-v", "error", "-show_entries", "format=duration",
    "-of", "default=noprint_wrappers=1:nokey=1", AUDIO_FILE
]).decode().strip()
AUDIO_DUR = float(dur_cmd)
DURATION = AUDIO_DUR + 0.5
TOTAL_FRAMES = int(DURATION * FPS)
SCALE = AUDIO_DUR / 63.0

os.makedirs("split_frames", exist_ok=True)

for f in range(TOTAL_FRAMES):
    t = (f / FPS) / SCALE
    img = Image.new("RGB", (W, H), (28, 32, 42))
    draw = ImageDraw.Draw(img)

    if t >= 53.0:
        img = Image.new("RGB", (W, H), (5, 5, 8))
        draw = ImageDraw.Draw(img)
        cx, cy = W // 2, H // 2 + 50
        blink = abs(math.sin((t - 53.0) * 2.8))
        eye_h = max(4, int(90 * (blink ** 0.4)))
        if t < 61.8:
            draw.ellipse([cx - 150, cy - eye_h, cx + 150, cy + eye_h], fill=(255, 255, 255))
            if eye_h > 25:
                draw.ellipse([cx - 44, cy - 44, cx + 44, cy + 44], fill=(10, 10, 15))

        msgs = [("SYSTEM", "Resetting character in...", (255, 85, 85))]
        if t >= 58.2:
            msgs.append(("SYSTEM", "3...", (255, 200, 70)))
        if t >= 59.4:
            msgs.append(("SYSTEM", "3... 2...", (255, 140, 60)))
        if t >= 60.5:
            msgs.append(("SYSTEM", "3... 2... 1...", (255, 60, 60)))
        if t >= 61.8:
            msgs.append(("SYSTEM", "*CLICK*", (180, 180, 180)))

        chat_layer = draw_chat_box(msgs)
        img = Image.alpha_composite(img.convert("RGBA"), chat_layer).convert("RGB")

    elif t >= 39.0:
        img = Image.new("RGB", (W, H), (18, 20, 28))
        draw = ImageDraw.Draw(img)
        draw.rectangle([160, 280, 460, 620], fill=(255, 235, 110), outline=(255, 255, 255), width=6)
        draw.line([310, 280, 310, 620], fill=(40, 40, 50), width=6)
        draw.line([160, 450, 460, 450], fill=(40, 40, 50), width=6)

        draw.rounded_rectangle([1040, 220, 1740, 960], radius=28, fill=(38, 48, 65), outline=(190, 210, 240), width=12)
        draw_stickman(draw, 1420, 760, scale=2.3, color=(10, 12, 18), holding_controller=True)
        draw.ellipse([1398, 515, 1413, 530], fill=(255, 40, 40))
        draw.ellipse([1427, 515, 1442, 530], fill=(255, 40, 40))
        draw_stickman(draw, 840, 800, scale=2.4, color=(255, 255, 255))

        msgs = [("ALERT", "Every window lit up!", (255, 220, 80))]
        if t >= 45.0:
            msgs.append(("SERVER", "Player 2 has joined the game.", (80, 255, 140)))
        if t >= 48.5:
            draw_speech(draw, 1390, 360, '"Shh. Round 2 starts now."', color=(255, 80, 80))

        chat_layer = draw_chat_box(msgs)
        img = Image.alpha_composite(img.convert("RGBA"), chat_layer).convert("RGB")

    elif t >= 33.0:
        draw.rectangle([0, 0, W // 2, H], fill=(235, 238, 244))
        draw.rectangle([W // 2, 0, W, H], fill=(20, 22, 28))
        draw.line([W // 2, 0, W // 2, H], fill=(120, 120, 130), width=8)
        draw.rectangle([120, 280, W // 2 - 120, 960], outline=(40, 40, 50), width=6)
        draw.rectangle([W // 2 + 120, 280, W - 120, 960], outline=(210, 210, 220), width=6)

        shake = math.sin(t * 25) * 12
        draw_stickman(draw, W // 4 + shake, 820, scale=2.2, color=(20, 22, 28))
        draw_stickman(draw, 3 * W // 4 - shake, 820, scale=2.2, color=(240, 242, 248))
        draw_speech(draw, W // 2, 420, '"WHY ARE THERE NO DOORS INSIDE?!"', color=(255, 70, 70))

        chat_layer = draw_chat_box([("WARNING", "DO NOT LOOK BACK!", (255, 75, 75))])
        img = Image.alpha_composite(img.convert("RGBA"), chat_layer).convert("RGB")

    else:
        draw.rectangle([0, 0, W, H], fill=(34, 40, 52))
        if 11.5 <= t <= 33.0:
            pulse = int((math.sin(t * 14) * 0.5 + 0.5) * 110)
            siren_overlay = Image.new("RGBA", (W, H), (255, 20, 20, pulse))
            img = Image.alpha_composite(img.convert("RGBA"), siren_overlay).convert("RGB")
            draw = ImageDraw.Draw(img)

        draw.rectangle([0, 760, W, H], fill=(50, 54, 64))
        for dy in range(780, H, 80):
            draw.rectangle([W // 2 - 10, dy, W // 2 + 10, dy + 40], fill=(240, 210, 80))

        draw_house(draw, 80, 340, 360, 440, is_white=True)
        draw_house(draw, W - 440, 340, 360, 440, is_white=False)

        if t >= 18.0:
            for fx in (W // 2 - 140, W // 2 + 100):
                draw.rectangle([fx, 810, fx + 36, 890], fill=(160, 120, 80), outline=(255, 255, 255), width=3)

        if t >= 23.0:
            qy = 520 + int(math.sin(t * 5) * 30)
            draw.text((W // 2 - 48, qy), "?", font=FONT_Q, fill=(255, 220, 50))

        if t < 11.5:
            draw_stickman(draw, 500, 840, scale=1.7, color=(255, 255, 255), wave=t * 8)
            draw_stickman(draw, 620, 900, scale=1.8, color=(255, 255, 255), wave=t * 8 + 1.5)
        elif t < 18.0:
            draw_stickman(draw, 500, 840, scale=1.7, color=(255, 255, 255))
            draw_stickman(draw, 620, 900, scale=1.8, color=(255, 255, 255))
            draw_stickman(draw, 1300, 840, scale=1.7, color=(220, 225, 235))
            draw_stickman(draw, 1420, 900, scale=1.8, color=(220, 225, 235))
        else:
            prog = min(1.0, (t - 18.0) / 14.0)
            jump_arc = abs(math.sin(prog * math.pi * 3)) * 120
            lx = int(460 + prog * 1160)
            rx = int(1460 - prog * 1160)
            draw_stickman(draw, lx, 860 - jump_arc, scale=1.75, color=(255, 255, 255), run_phase=t * 18)
            draw_stickman(draw, rx, 920 - jump_arc, scale=1.75, color=(200, 210, 225), run_phase=t * 18 + 2.0)

        if 18.5 <= t <= 24.0:
            draw_speech(draw, W // 2, 300, '"RUN!! RUN!! GO, GO, GO!!"', color=(255, 90, 90))

        msgs = [("TOWN", "Welcome to Split Street!", (100, 210, 255))]
        if t >= 12.0:
            msgs.append(("SERVER ALERT", "SOMETHING HAPPENED IN TOWN!!", (255, 65, 65)))
        if t >= 31.0:
            msgs.append(("WARNING", "DO NOT LOOK BACK!", (255, 65, 65)))

        chat_layer = draw_chat_box(msgs)
        img = Image.alpha_composite(img.convert("RGBA"), chat_layer).convert("RGB")

    img.save(f"split_frames/f_{f:05d}.jpg", quality=92)

subprocess.run([
    "ffmpeg", "-y", "-framerate", str(FPS),
    "-i", "split_frames/f_%05d.jpg",
    "-i", AUDIO_FILE,
    "-c:v", "libx264", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "192k", "-shortest",
    "split_street_16x9.mp4"
], check=True)
print("DONE -> split_street_16x9.mp4")

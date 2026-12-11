# -*- coding: utf-8 -*-
"""
推广视频合成器（ffmpeg 原生滤镜版 · 通用模板）

特性：Ken Burns 镜头推近 + 交叉溶解(xfade) + 逐句跳动字幕(ASS) + 配音 + 可选模拟鼠标移动。
速度：约 15 秒合成 1 分钟视频（PIL 只预渲染静态层，动画全交给 ffmpeg，避免管道死锁）。

用法：
  1. 按实际情况修改下方【配置区】
  2. python build_promo_video.py

依赖：ffmpeg（FF 指向本机 ffmpeg.exe）、Pillow（pip install pillow）、微软雅黑字体。

关键坑（已在本脚本中正确处理）：
  - xfade 消耗时长：每段 clip = 配音时长 + XFADE（最后一段不加），offset = 配音时长累计，
    字幕时间轴直接用配音时长累计（不减 XFADE），保证视频/配音/字幕严格对齐。
  - ASS 颜色是 BGR 顺序。
  - 断行按像素宽度 textlength，避免字幕截断。
"""
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# ============================ 配置区（按实际替换） ============================
SHOTS   = "./shots"                 # 软件截图目录，内含 <page>.png
WORK    = "./video_work"            # 中间产物目录
AUDIO   = "./voice.mp3"             # 配音音频
OUTPUT  = "./promo_video.mp4"       # 最终输出
FF      = "ffmpeg"                  # ffmpeg 可执行文件路径
FB      = "C:/Windows/Fonts/msyhbd.ttc"   # 粗体字体（Windows）
FR      = "C:/Windows/Fonts/msyh.ttc"     # 常规字体
W, H, FPS = 720, 1280, 24           # 竖屏画布；横屏改为 1280,720 并调整下方布局
XFADE   = 0.5                       # 交叉溶解时长（秒）
APP_NAME   = "我的软件"             # 标题栏应用名
SUBTITLE   = "离线 · 本地 · 好用"   # 标题栏右侧小字
FOOTER     = "值得收藏看一看"        # 底部标语
CORAL=(224,100,63); CORAL2=(198,75,43); INK=(74,53,44)
KEYS = []                           # 需要珊瑚高亮的关键词列表，如 ["七万多道","错题本"]

# 场景：(字幕文字, 截图文件名, 鼠标点击目标归一化坐标(x,y)或None)
SCENES = [
    ("大家好，欢迎来看这款学习软件。", "home", (0.78, 0.10)),
    ("题库、错题本和练习纸，全都装进了电脑里。", "home", None),
    ("按知识点、题型、难度自由出题，想练几道自己定。", "practice", (0.85, 0.52)),
    ("做错的题自动收进错题本，点开就能看解析。", "wrongbook", (0.91, 0.15)),
    ("还有目标打卡、关卡闯关、限时挑战。", "play", (0.55, 0.32)),
    ("全程离线也能用，学习记录都存在自己电脑里。", "home", None),
    ("家里有小学生的，这款工具值得收藏看一看。", "home", (0.78, 0.10)),
]
# 配音分句时间边界（秒）。若整段连读无停顿，按字数比例在 total 内自动分配。
# 设置 auto_time=True 则忽略 BOUNDARIES，按 TOTAL_DUR 与字数比例分配。
AUTO_TIME  = True
TOTAL_DUR  = 42.0          # 配音总时长（用 ffprobe 或 ffmpeg -i 读取）
BOUNDARIES = [0.0, 6.0, 14.0, 22.0, 30.0, 36.0, 42.0]   # AUTO_TIME=False 时逐句结束时间
# ===================================================== ========================

os.makedirs(WORK, exist_ok=True)

def compute_durs():
    if AUTO_TIME:
        ws = [len(s[0]) for s in SCENES]; total_w = sum(ws)
        return [TOTAL_DUR * w / total_w for w in ws]
    d = []
    prev = 0.0
    for b in BOUNDARIES:
        d.append(b - prev); prev = b
    return d

DURS = compute_durs()
STARTS = []; c = 0.0
for x in DURS:
    STARTS.append(c); c += x
print("total", round(c, 2))

def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if r.returncode != 0:
        print("ERR", r.stderr.decode("utf-8", "replace")[-2000:]); sys.exit(1)

def make_base(page, i):
    src = Image.open(os.path.join(SHOTS, page + ".png")).convert("RGB")
    small = src.resize((180, 320), Image.BICUBIC).filter(ImageFilter.GaussianBlur(10))
    bg = small.resize((W, H), Image.BICUBIC)
    d = ImageDraw.Draw(bg, "RGBA")
    d.rectangle([0, 0, W, H], fill=(255, 246, 238, 150))
    d.rectangle([0, 0, W, 72], fill=(*CORAL, 255))
    d.ellipse([20, 20, 52, 52], fill=(255, 255, 255, 235))
    d.text((29, 26), APP_NAME[0], font=ImageFont.truetype(FB, 18), fill=CORAL)
    d.text((64, 20), APP_NAME, font=ImageFont.truetype(FB, 30), fill=(255, 255, 255, 255))
    d.text((W - 210, 30), SUBTITLE, font=ImageFont.truetype(FR, 20), fill=(255, 240, 232, 235))
    # 软件卡片边框（截图由 ffmpeg overlay 填入 20,100,680,425）
    d.rounded_rectangle([12, 92, 708, 541], radius=16, fill=(90, 60, 45, 45))
    d.rounded_rectangle([20, 100, 700, 525], radius=12, outline=(255, 255, 255, 235), width=3)
    # 字幕卡片底板 + 三个珊瑚圆点
    d.rounded_rectangle([36, 556, 684, 762], radius=20, fill=(255, 255, 255, 250))
    d.rounded_rectangle([36, 556, 46, 762], radius=5, fill=(*CORAL, 255))
    for k in range(3):
        d.ellipse([652 - 22 + k * 18, 566, 664 - 22 + k * 18, 578], fill=(*CORAL, 230))
    d.rounded_rectangle([40, 1206, W - 40, 1214], radius=4, fill=(230, 220, 212, 255))
    d.text((40, 1230), FOOTER, font=ImageFont.truetype(FR, 20), fill=(150, 128, 116, 255))
    p = os.path.join(WORK, f"base_{i:02d}.png"); bg.save(p); return p

def make_mouse():
    m = Image.new("RGBA", (28, 36), (0, 0, 0, 0)); d = ImageDraw.Draw(m)
    pts = [(1, 1), (1, 30), (8, 23), (12, 33), (17, 30), (12, 21), (22, 21)]
    d.polygon(pts, fill=(255, 255, 255, 255))
    d.line(pts + [pts[0]], fill=(50, 40, 35, 255), width=2, joint="curve")
    p = os.path.join(WORK, "mouse.png"); m.save(p); return p

def wrap(text, maxw=590):
    d = ImageDraw.Draw(Image.new("RGB", (1, 1))); f = ImageFont.truetype(FB, 38)
    lines = []; buf = ""
    for ch in text:
        if d.textlength(buf + ch, font=f) > maxw and buf:
            lines.append(buf); buf = ch
        else:
            buf += ch
    if buf: lines.append(buf)
    return lines

def ass_color(text):
    # 珊瑚 ASS BGR = 2B4BC6；深墨 = 2C354A
    for k in KEYS:
        text = text.replace(k, "{\\c&H2B4BC6&}" + k + "{\\c&H2C354A&}")
    return text

def make_ass():
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Microsoft YaHei,38,&H002C354A,&H00FFFFFF,&H00FFFFFF,&H60000000,-1,0,0,0,100,100,0,0,1,2.5,1,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    def ts(t):
        h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
        return f"{h:d}:{m:02d}:{s:05.2f}"
    ev = []
    JL = "{\\fscx100\\fscy100\\t(0,170,\\fscx112\\fscy112\\t(170,330,\\fscx100\\fscy100)}"
    for i, sc in enumerate(SCENES):
        lines = wrap(sc[0]); a = STARTS[i]; b = STARTS[i] + DURS[i]
        for j, ln in enumerate(lines):
            yy = 572 + j * 52
            tag = f"{{\\pos({W//2},{yy})}}{JL}"
            ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Sub,,0,0,0,,{tag}{ass_color(ln)}")
    p = os.path.join(WORK, "subs.ass")
    open(p, "w", encoding="utf-8").write(head + "\n".join(ev) + "\n")
    return p

def build():
    mouse = make_mouse()
    bases = [make_base(s[1], i) for i, s in enumerate(SCENES)]
    segs = []
    for i, sc in enumerate(SCENES):
        click = sc[2]; dur = DURS[i] + (XFADE if i < len(SCENES) - 1 else 0)
        shot = os.path.join(SHOTS, sc[1] + ".png")
        soft = (f"[1:v]scale=1360:850,zoompan=z='min(zoom+0.0006,1.12)':d=1:"
                f"x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':s=680x425:fps={FPS},format=yuv420p[soft]")
        fc = [soft, "[0:v][soft]overlay=20:100[base]"]
        cmd = [FF, "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", bases[i],
               "-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", shot]
        if click:
            cmd += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", mouse]
            ex = 20 + click[0] * 680; ey = 100 + click[1] * 425
            sx, sy = 645, 334
            mstart = 0.4; mend = min(2.2, dur * 0.45)
            xexpr = f"if(lt(t,{mstart}),{sx},if(gt(t,{mend}),{ex:.0f},{sx}+({ex:.0f}-{sx})*(t-{mstart})/({mend}-{mstart})))"
            yexpr = f"if(lt(t,{mstart}),{sy},if(gt(t,{mend}),{ey:.0f},{sy}+({ey:.0f}-{sy})*(t-{mstart})/({mend}-{mstart})))"
            fc.append(f"[base][2:v]overlay=x='{xexpr}':y='{yexpr}':enable='gte(t,{mstart})'[out]")
        else:
            fc.append("[base]null[out]")
        seg = os.path.join(WORK, f"seg_{i:02d}.mp4")
        cmd += ["-filter_complex", ";".join(fc), "-map", "[out]",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                "-pix_fmt", "yuv420p", "-r", str(FPS), seg]
        print(f"seg {i+1}/{len(SCENES)}", flush=True); run(cmd); segs.append(seg)
    ins = []
    for s in segs: ins += ["-i", s]
    f = []; prev = "0:v"
    for i in range(1, len(segs)):
        f.append(f"[{prev}][{i}:v]xfade=transition=fade:duration={XFADE}:offset={STARTS[i]:.3f}[v{i}]")
        prev = f"v{i}"
    f.append(f"[{prev}]format=yuv420p[v]")
    merged = os.path.join(WORK, "merged.mp4")
    run([FF, "-y"] + ins + ["-filter_complex", ";".join(f), "-map", "[v]",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
         "-pix_fmt", "yuv420p", "-r", str(FPS), merged])
    print("merged", flush=True)
    ass = make_ass().replace("\\", "/").replace(":", "\\:")
    run([FF, "-y", "-i", merged, "-i", AUDIO, "-vf", f"ass='{ass}'",
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
         "-shortest", OUTPUT])
    print("FINAL:", OUTPUT, flush=True)

if __name__ == "__main__":
    build()

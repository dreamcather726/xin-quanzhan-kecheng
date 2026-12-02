from math import ceil
from pathlib import Path
import argparse
import shutil

from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "work" / "public_course_media"
OUT = ROOT / "outputs"
ORIGINAL = ROOT / "work" / "m02_media"
parser = argparse.ArgumentParser()
parser.add_argument("--inspect", action="store_true")
parser.add_argument("--boards", default="")
args = parser.parse_args()
INK, MUTED, BORDER, BG = "#10263d", "#496379", "#d6e0ea", "#eef3f8"
FONT = "C:/Windows/Fonts/msyh.ttc"
BOLD = "C:/Windows/Fonts/msyhbd.ttc"
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}


def write(d, point, words, size, color=INK, strong=False, anchor="la"):
    d.text(point, words, font=ImageFont.truetype(BOLD if strong else FONT, size),
           fill=color, anchor=anchor)


def source(name, index=1):
    hits = sorted(p for p in SRC.glob(f"{name}_{index}.*") if p.suffix.lower() in IMAGE_EXTS)
    return hits[0] if hits else None


def thumb(im, max_size):
    im = ImageOps.exif_transpose(im)
    im.thumbnail(max_size, Image.Resampling.LANCZOS)
    if im.mode != "RGB":
        fg = im.convert("RGBA")
        paper = Image.new("RGB", fg.size, "white")
        paper.paste(fg, (0, 0), fg.getchannel("A"))
        return paper
    return im


def grid(items, title, subtitle, path, columns=3, width=1380, picture_height=318):
    items = [(a,b,c) for a,b,c in items if a is not None and a.exists()]
    if not items:
        return
    gutter, h_start = 24, 128
    w_cell = (width - gutter * (columns+1))//columns
    h_cell = picture_height+76
    height = h_start + ceil(len(items)/columns)*(h_cell+gutter) + 8
    image = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(image)
    write(draw, (26, 23), title, 42, strong=True)
    write(draw, (28, 79), subtitle, 23, MUTED)
    for i, (file, caption, subline) in enumerate(items):
        x = gutter+(i % columns)*(w_cell+gutter)
        y = h_start+(i//columns)*(h_cell+gutter)
        draw.rounded_rectangle((x,y,x+w_cell,y+h_cell), 22, "white", BORDER, width=2)
        with Image.open(file) as src:
            picture = thumb(src, (w_cell-34, picture_height-22))
        image.paste(picture, (x+(w_cell-picture.width)//2, y+(picture_height-picture.height)//2))
        write(draw, (x+19, y+picture_height+4), caption, 25, strong=True)
        write(draw, (x+19, y+picture_height+40), subline, 17, MUTED)
    image.save(path, quality=91, optimize=True)


if args.inspect:
    files = sorted(p for p in SRC.iterdir() if p.suffix.lower() in IMAGE_EXTS)
    grid([(f,f.stem,"") for f in files], "图片核验", "候选构图", ROOT/"work"/"course_candidates.jpg",
         columns=5, picture_height=180)
    raise SystemExit

boards_selected = []
for block in args.boards.split(";"):
    if not block:
        continue
    stem, caption, subtitle = block.split("|")
    boards_selected.append((SRC/stem,caption,subtitle))
grid(boards_selected, "P09 / P21 / P24  市售电机驱动器",
     "认实物、找动力输入、找电机输出、找控制端", OUT/"M02-market-drivers.jpg",
     columns=3 if len(boards_selected)>2 else 2, picture_height=430)

grid([
    (source("robot_arm"),"P03  底盘和上部设备","四麦克纳姆轮移动操作平台"),
    (source("differential"),"P04  差速轮","观察左、右驱动轮"),
    (source("ackermann"),"P04  阿克曼","看转向连杆与前轮"),
    (source("mecanum"),"P04–P05  麦克纳姆轮","看滚子及其安装方向"),
    (source("tracked", 2) or source("tracked"),"P04  履带式","观察履带接地形式"),
    (source("omni"),"P04  全向轮","观察全向轮的排布"),
    (source("spot_direct") or source("spot_alt") or source("spot"),"P04  足式","观察四条腿的支撑和运动"),
], "P03–P05  底盘类型与轮组", "通用底盘课的公开实物与结构素材",
     OUT/"M02-chassis-photos.jpg", picture_height=264)

grid([
    (source("motor"),"P07  有刷直流电机","辨认外壳、出轴和接线"),
    (source("gear_motor"),"P08  减速电机","看电机与减速箱组合"),
    (source("encoder"),"P10  编码器尾部","观察拆开尾盖后露出的传感器"),
    (source("stm32_direct") or source("stm32_vendor") or source("stm32"),"P11–P12  STM32 开发板","ST NUCLEO-F401RE"),
    (source("esp32",2) or source("esp32"),"P13  ESP32 开发板","ESP32-S3-DevKitC-1"),
], "P07–P13  电机、编码器与开发板", "公开产品照片与组件标注图",
     OUT/"M02-control-photos.jpg", picture_height=300)

grid([
    (source("meter_direct") or source("meter_alt") or source("multimeter"),"P15  万用表","从实物认表笔、量程和显示区"),
    (source("battery_direct") or source("battery_alt") or source("battery_vendor") or source("battery"),"P18  锂电池示例","看包装铭牌和引线"),
    (source("ldo"),"P19  LDO 模块","AMS1117 市售示例"),
    (source("buck"),"P19  开关降压模块","看电源输入、输出和 GND"),
], "P15–P19  测量与供电实物", "实物和厂商标注图",
     OUT/"M02-power-photos.jpg", columns=2, picture_height=303)

grid([
    (ORIGINAL/"P01_chassis.png", "P01  通用四麦克纳姆轮底盘", "用同一底盘提出横移问题"),
    (ORIGINAL/"P06_hardware_locations.png", "P06  部件定位图", "图上的部件都用功能名标注"),
    (ORIGINAL/"P14_controller_architectures.png", "P14  控制与通信架构", "对照两种常见布置"),
    (ORIGINAL/"P15_measurement_points.png", "P15  支路测量图", "同一回路定位电压和电流测点"),
], "课件原创静态图", "通用底盘与电气架构示意",
     OUT/"M02-original-diagrams.jpg", columns=2, picture_height=330)

for original_name, filename in (
    ("dc_motor_animation", "M02-P07-dc-motor.gif"),
    ("gear_animation", "M02-P08-planetary-gears.gif"),
):
    selected = source(original_name)
    if selected:
        with Image.open(selected) as image:
            if image.n_frames > 1:
                shutil.copyfile(selected, OUT/filename)


def original_motion_panel(title, motions, output):
    cell_w, cell_h, gap, top = 520, 334, 17, 79
    columns = 2
    rows = ceil(len(motions)/columns)
    canvas_w, canvas_h = columns*cell_w+3*gap, top+rows*(cell_h+gap)
    opened = []
    for caption, file in motions:
        with Image.open(file) as source_gif:
            content, times = [], []
            for idx in range(source_gif.n_frames):
                source_gif.seek(idx)
                content.append(source_gif.convert("RGB").resize((cell_w, 292), Image.Resampling.LANCZOS))
                times.append((times[-1] if times else 0) + source_gif.info.get("duration", 100))
        opened.append((caption, content, times))
    image_frames = []
    length = max(times[-1] for _, _, times in opened)
    for t in range(0, length, 130):
        image = Image.new("RGB", (canvas_w, canvas_h), BG)
        draw = ImageDraw.Draw(image)
        write(draw, (gap, 21), title, 35, strong=True)
        for i, (caption, content, times) in enumerate(opened):
            x, y = gap+(i%columns)*(cell_w+gap), top+(i//columns)*(cell_h+gap)
            index = next((j for j, moment in enumerate(times) if t < moment), len(times)-1)
            image.paste(content[index], (x,y+38))
            write(draw, (x+4,y+1), caption, 24, strong=True)
        image_frames.append(image.quantize(colors=80, dither=Image.Dither.NONE))
    image_frames[0].save(OUT/output, save_all=True, append_images=image_frames[1:],
                         duration=[130]*(len(image_frames)-1)+[950], loop=0, disposal=2, optimize=True)


original_motion_panel("底盘运动与控制反馈", [
    ("P05  车头方向和底盘运动", ORIGINAL/"P05_motion.gif"),
    ("P09  驱动器的三条连接", ORIGINAL/"P09_driver.gif"),
    ("P10  编码器脉冲", ORIGINAL/"P10_encoder.gif"),
], "M02-motion-and-control.gif")

original_motion_panel("电路、供电与上电检查", [
    ("P17  完整电流回路", ORIGINAL/"P17_complete_circuit.gif"),
    ("P20  动力与逻辑供电", ORIGINAL/"P20_power_paths.gif"),
    ("P22  供电、控制与反馈", OUT/"M02-05_P22_system_paths.gif"),
    ("P23  上电前检查", ORIGINAL/"P23_pre_power_checks.gif"),
], "M02-supply-and-check.gif")

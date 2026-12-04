from math import atan2, cos, pi, sin
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
MEDIA = ROOT / "work" / "m02_media"
MEDIA.mkdir(exist_ok=True)

W, H = 1200, 675
BG, WHITE = "#edf2f7", "#ffffff"
INK, MUTED, EDGE = "#10263d", "#426078", "#c2d2df"
BLUE, ORANGE, GREEN = "#1262b4", "#a94b09", "#087b62"
PALE_BLUE, PALE_ORANGE, PALE_GREEN = "#e8f3ff", "#fff1e3", "#e2f5ee"
FAINT = "#9db1c2"
FONT = Path("C:/Windows/Fonts/msyh.ttc")
BOLD = Path("C:/Windows/Fonts/msyhbd.ttc")
_f = {}


def font(size, bold=False):
    key = (size, bold)
    if key not in _f:
        _f[key] = ImageFont.truetype(str(BOLD if bold and BOLD.exists() else FONT), size)
    return _f[key]


def label(d, xy, value, size=24, fill=INK, bold=False, anchor="mm"):
    d.text(xy, value, font=font(size, bold), fill=fill, anchor=anchor)


def base(title, note=None):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((24, 20, W - 24, H - 20), 28, fill=WHITE, outline=EDGE, width=2)
    label(d, (60, 57), title, 36, bold=True, anchor="lm")
    d.line((60, 97, 1140, 97), fill=EDGE, width=2)
    if note:
        label(d, (60, 618), note, 20, MUTED, anchor="lm")
    return img, d


def arrow(d, points, fill=BLUE, width=6, style="solid", head=True):
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        dx, dy = x2 - x1, y2 - y1
        dist = (dx * dx + dy * dy) ** .5
        if dist == 0:
            continue
        if style == "solid":
            d.line((x1, y1, x2, y2), fill=fill, width=width)
        else:
            on, off = (13, 8) if style == "dash" else (3, 8)
            for offset in range(0, int(dist), on + off):
                end = min(offset + on, dist)
                d.line((x1 + dx * offset / dist, y1 + dy * offset / dist,
                        x1 + dx * end / dist, y1 + dy * end / dist), fill=fill, width=width)
    if head:
        (xa, ya), (x, y) = points[-2:]
        a = atan2(y - ya, x - xa)
        d.polygon([(x, y), (x - 16*cos(a) + 8*sin(a), y - 16*sin(a) - 8*cos(a)),
                   (x - 16*cos(a) - 8*sin(a), y - 16*sin(a) + 8*cos(a))], fill=fill)


def node(d, box, title, sub=None, tint=BG, stroke=EDGE):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, 14, fill=tint, outline=stroke, width=2)
    center = (x0+x1)/2
    label(d, (center, (y0+y1)/2 if not sub else y0+26), title, 24, bold=True)
    if sub:
        label(d, (center, y0+55), sub, 17, MUTED)


def chassis_img(angle=0, inside_labels=True):
    img = Image.new("RGBA", (310, 290))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((43, 19, 267, 273), 29, fill="#dce8f0", outline=INK, width=4)
    d.rounded_rectangle((86, 54, 224, 230), 16, outline=EDGE, width=3)
    for x, y, slash in [(14, 32, 1), (238, 32, -1), (14, 168, -1), (238, 168, 1)]:
        d.rounded_rectangle((x, y, x+58, y+89), 16, fill=INK, outline="#263e52", width=2)
        for oy in (14, 32, 50, 68):
            d.rounded_rectangle((x+8, y+oy-4, x+50, y+oy+8), 6, fill="#345471")
            d.line((x+11, y+oy+3+slash*5, x+46, y+oy+3-slash*5), fill="#8eacc3", width=3)
    arrow(d, [(155, 99), (155, 54)], BLUE, 7)
    if inside_labels:
        label(d, (155, 124), "车头", 22, BLUE, True)
        label(d, (155, 187), "底盘", 24, MUTED, True)
    return img.rotate(angle, Image.Resampling.BICUBIC, expand=True) if angle else img


def paste_chassis(img, center, angle=0, scale=1, inside_labels=True):
    shape = chassis_img(angle, inside_labels)
    if scale != 1:
        shape = shape.resize((round(shape.width*scale), round(shape.height*scale)), Image.Resampling.LANCZOS)
    img.paste(shape, (round(center[0]-shape.width/2), round(center[1]-shape.height/2)), shape)


def cover():
    img, d = base("通用四麦克纳姆轮底盘")
    for y in range(145, 565, 40):
        d.line((90, y, 1110, y), fill="#f0f5f8", width=1)
    for x in range(90, 1110, 40):
        d.line((x, 145, x, 545), fill="#f0f5f8", width=1)
    paste_chassis(img, (512, 355), scale=1.2)
    arrow(d, [(733, 352), (1020, 352)], BLUE, 9)
    label(d, (883, 317), "向右横移？", 36, BLUE, True)
    label(d, (903, 408), "观察车头方向", 22, MUTED)
    return img


def motion(mode, phase):
    modes = ("前进", "向右横移", "原地转向")
    img, d = base("对照车头方向与底盘运动")
    for x in range(270, 950, 40):
        d.line((x, 151, x, 552), fill=BG, width=2)
    for y in range(151, 550, 40):
        d.line((270, y, 930, y), fill=BG, width=2)
    d.ellipse((590, 383, 610, 403), fill=BLUE)
    label(d, (86, 184), "车头标记", 24, BLUE, bold=True, anchor="lm")
    label(d, (86, 219), "跟随底盘", 19, MUTED, anchor="lm")
    for i, name in enumerate(modes):
        x0 = 302+i*204
        node(d, (x0, 560, x0+188, 604), name, tint=PALE_BLUE if i == mode else BG,
             stroke=BLUE if i == mode else EDGE)
    if mode == 0:
        arrow(d, [(600, 390), (600, 177)], BLUE, 5)
        paste_chassis(img, (600, 390-150*phase), scale=.72)
    elif mode == 1:
        arrow(d, [(588, 392), (892, 392)], BLUE, 5)
        paste_chassis(img, (588+235*phase, 392), scale=.72)
    else:
        d.arc((440, 230, 760, 550), 212, 310, fill=BLUE, width=6)
        arrow(d, [(683, 253), (700, 264)], BLUE, 5)
        paste_chassis(img, (600, 392), angle=-90*phase, scale=.72)
    return img


def locations():
    img, d = base("通用底盘的硬件位置", "示意位置用于认模块，实际布局由机械安装和布线空间决定。")
    paste_chassis(img, (600, 351), scale=1.42, inside_labels=False)
    d.rounded_rectangle((531, 258, 669, 309), 10, fill=PALE_BLUE, outline=BLUE, width=2)
    d.rounded_rectangle((534, 323, 666, 371), 9, fill=PALE_ORANGE, outline=ORANGE, width=2)
    d.rounded_rectangle((526, 395, 674, 458), 10, fill=PALE_ORANGE, outline=ORANGE, width=2)
    d.rounded_rectangle((478, 372, 518, 405), 7, fill=PALE_GREEN, outline=GREEN, width=2)
    for x in (468, 676):
        for y in (224, 430):
            d.rounded_rectangle((x, y, x+50, y+27), 6, fill="#f1f5f8", outline=INK, width=2)
    for x in (463, 727):
        for y in (229, 435):
            d.ellipse((x-7, y, x+7, y+14), fill=GREEN, outline=INK, width=1)
    calls = [
        ((83, 170, 281, 226), "底盘控制器", [(281, 198), (349, 198), (349, 284), (530, 284)], BLUE),
        ((83, 313, 281, 369), "电源转换模块", [(281, 341), (348, 341), (348, 388), (478, 388)], GREEN),
        ((83, 476, 281, 532), "电池", [(281, 504), (352, 504), (352, 451), (526, 451)], ORANGE),
        ((919, 170, 1117, 226), "电机", [(919, 198), (841, 198), (841, 232), (712, 232)], INK),
        ((919, 313, 1117, 369), "电机驱动器", [(919, 341), (666, 341)], ORANGE),
        ((919, 476, 1117, 532), "编码器", [(919, 504), (821, 504), (821, 443), (733, 443)], GREEN),
    ]
    for box, title, points, color in calls:
        arrow(d, points, color, 3, head=False)
        node(d, box, title, tint=WHITE, stroke=color)
    return img


def driver(mode):
    img, d = base("驱动器连接控制器、电源和电机", "方向和停止状态由所选驱动器的控制方式决定。")
    node(d, (90, 277, 290, 368), "控制器", "控制端", PALE_BLUE)
    node(d, (451, 272, 720, 375), "电机驱动器", "输入电源并控制输出", PALE_ORANGE)
    node(d, (479, 125, 694, 202), "动力电源", tint=PALE_ORANGE)
    node(d, (913, 275, 1102, 371), "直流电机", tint=WHITE)
    arrow(d, [(290, 322), (451, 322)], BLUE, 7, "dash")
    arrow(d, [(587, 202), (587, 272)], ORANGE if mode else FAINT)
    arrow(d, [(720, 322), (913, 322)], ORANGE if mode else FAINT)
    label(d, (370, 287), "控制信号", 21, BLUE, True)
    label(d, (818, 286), "电机输出", 21, ORANGE, True)
    label(d, (611, 234), "动力输入", 19, ORANGE, anchor="lm")
    if mode != 0:
        start, end = ((953, 460), (1060, 460)) if mode == 1 else ((1060, 460), (953, 460))
        arrow(d, [start, end], BLUE, 7)
    label(d, (1005, 505), ("等待动作", "示例动作：正转", "示例动作：反转")[mode], 24, BLUE, True)
    return img


def encoder(mode, phase):
    img, d = base("轴的转动变成脉冲", "教学示意显示单通道脉冲。")
    d.ellipse((143, 200, 443, 500), fill=PALE_GREEN, outline=GREEN, width=4)
    center = (293, 350)
    for k in range(8):
        a = k*pi/4 + (phase*2*pi if mode else 0)
        x, y = center[0]+117*cos(a), center[1]+117*sin(a)
        d.ellipse((x-11, y-11, x+11, y+11), fill=GREEN)
    d.ellipse((273, 330, 313, 370), fill=INK)
    node(d, (450, 311, 581, 389), "传感器", tint=PALE_GREEN, stroke=GREEN)
    arrow(d, [(584, 350), (623, 350)], GREEN, 5, "dot")
    node(d, (638, 200, 1115, 500), "", tint=BG)
    label(d, (875, 249), "脉冲示意", 24, INK, bold=True)
    label(d, (1004, 462), "时间", 19, MUTED)
    arrow(d, [(677, 435), (1081, 435)], MUTED, 3)
    if mode:
        step = 88 if mode == 1 else 49
        shift = int(phase*step)
        pts = []
        for x in range(681, 1078):
            high = ((x - 681 + shift) % step) >= step/2
            y = 315 if high else 385
            if pts and pts[-1][1] != y:
                pts.append((x, pts[-1][1]))
            pts.append((x, y))
        d.line(pts, fill=GREEN, width=5)
    else:
        d.line((683, 385, 1076, 385), fill=GREEN, width=5)
    label(d, (293, 551), ("轴静止", "轴慢转", "轴快转")[mode], 28, GREEN, True)
    return img


def magnetic_encoder_level(sensor_angle, disk_angle):
    return int((sensor_angle - disk_angle) % 120 < 60)


def magnetic_encoder_frame(direction, progress):
    img, d = base(
        "磁式增量编码器的 A / B 相",
        "N 极记为 1，S 极记为 0（示意）。换向时，A、B 相跳变的先后顺序互换。",
    )
    center = (280, 336)
    initial_angle = -102 if direction > 0 else 138
    travel = direction * 240
    disk_angle = initial_angle + travel * progress
    sensors = ((-27, "A", BLUE, PALE_BLUE), (3, "B", GREEN, PALE_GREEN))
    label(d, (68, 144), "多极磁盘与霍尔传感器", 26, bold=True, anchor="lm")
    label(d, (553, 144), "同一时间轴上的 A / B 相", 26, bold=True, anchor="lm")
    d.line((510, 136, 510, 544), fill=EDGE, width=2)

    def disk_point(angle, radius):
        a = angle * pi / 180
        return (round(center[0] + radius * cos(a)), round(center[1] + radius * sin(a)))

    cx, cy = center
    for pole in range(6):
        start = disk_angle + pole * 60
        is_north = pole % 2 == 0
        outer = [disk_point(start + degree, 152) for degree in range(61)]
        inner = [disk_point(start + degree, 65) for degree in range(60, -1, -1)]
        d.polygon(outer + inner, fill="#B74E40" if is_north else "#506E96")
        d.line((disk_point(start, 65), disk_point(start, 152)), fill=WHITE, width=2)
        label(d, disk_point(start + 30, 102), "N" if is_north else "S", 30, WHITE, True)
    d.ellipse((cx-152, cy-152, cx+152, cy+152), outline=INK, width=3)
    d.ellipse((cx-65, cy-65, cx+65, cy+65), fill="#D5E1E9", outline="#4C657B", width=3)
    d.ellipse((cx-57, cy-57, cx+57, cy+57), fill="#B9CCD9", outline="#4C657B", width=3)
    d.ellipse((cx-36, cy-36, cx+36, cy+36), fill="#738EA3", outline=INK, width=2)
    d.line((center, disk_point(disk_angle + 21, 33)), fill=WHITE, width=4)
    turn_arc = [disk_point(degree, 177) for degree in range(143, 222, 5)]
    arrow(d, turn_arc if direction > 0 else turn_arc[::-1], ORANGE, 5)
    label(d, (280, 529), "顺时针" if direction > 0 else "逆时针", 27, ORANGE, True)

    x0, x1 = 604, 1118
    cursor = round(x0 + (x1-x0) * progress)
    for guide in range(5):
        x = round(x0 + (x1-x0) * guide / 4)
        d.line((x, 211, x, 488), fill=EDGE, width=1)
        label(d, (x, 516), str(guide), 17, MUTED)
    arrow(d, [(x0, 488), (1131, 488)], MUTED, 2)
    label(d, (1118, 549), "时间（秒）", 18, MUTED, anchor="rm")
    if cursor > x0:
        d.line((cursor, 211, cursor, 488), fill="#A0B2C2", width=2)

    for index, (angle, name, color, tint) in enumerate(sensors):
        on = magnetic_encoder_level(angle, disk_angle)
        sx, sy = disk_point(angle, 135)
        wire_y = 258 if index == 0 else 410
        d.line(((sx, sy), (443, sy), (461, wire_y)), fill=color, width=3)
        d.rounded_rectangle((sx-10, sy-10, sx+10, sy+10), 3, fill=color if on else WHITE,
                            outline=INK, width=2)
        label(d, (476, wire_y), name, 23, color, True)
        y0, y1 = (314, 249) if index == 0 else (460, 395)
        label(d, (572, y1+32), name, 26, color, True)
        d.line((x0, y0, x1, y0), fill=EDGE, width=2)
        points = []
        for x in range(x0, cursor + 1):
            angle_at_x = initial_angle + travel * (x-x0) / (x1-x0)
            y = y1 if magnetic_encoder_level(angle, angle_at_x) else y0
            if points and points[-1][1] != y:
                points.append((x, points[-1][1]))
            points.append((x, y))
        if len(points) > 1:
            d.polygon([(x0, y0), *points, (cursor, y0)], fill=tint)
            d.line(points, fill=color, width=5)
        y = points[-1][1]
        d.ellipse((cursor-5, y-5, cursor+5, y+5), fill=color, outline=WHITE, width=1)
        label(d, (1106, y1-24), f"{name} = {on}", 19, color, True, anchor="rm")

    first = "A 相先跳变" if direction > 0 else "B 相先跳变"
    label(d, (553, 549), first, 24, BLUE if direction > 0 else GREEN, True, anchor="lm")
    return img


def controls():
    img, d = base("底盘控制与通信的两种架构", "两种布置都要完成指令接收、底盘控制和反馈采集。")
    for x0, heading in ((62, "单控制器"), (616, "控制与通信分工")):
        d.rounded_rectangle((x0, 129, x0+522, 548), 24, fill=BG, outline=EDGE, width=2)
        label(d, (x0+261, 172), heading, 31, BLUE, True)
        node(d, (x0+121, 205, x0+401, 257), "上位机或遥控端", tint=WHITE)
        arrow(d, [(x0+261, 257), (x0+261, 283)], BLUE, 5, "dash")
        if x0 == 62:
            node(d, (x0+121, 283, x0+401, 416), "底盘控制器", "通信、控制与反馈采集", PALE_BLUE)
        else:
            node(d, (x0+121, 282, x0+401, 335), "通信模块", tint=PALE_BLUE)
            arrow(d, [(x0+261, 335), (x0+261, 361)], BLUE, 5, "dash")
            node(d, (x0+121, 361, x0+401, 416), "底盘控制器", tint=PALE_BLUE)
        arrow(d, [(x0+257, 416), (x0+257, 455), (x0+138, 455), (x0+138, 474)], BLUE, 5, "dash")
        arrow(d, [(x0+387, 474), (x0+387, 448), (x0+332, 448), (x0+332, 417)], GREEN, 5, "dot")
        node(d, (x0+34, 474, x0+235, 527), "电机驱动器", tint=WHITE)
        node(d, (x0+290, 474, x0+488, 527), "编码器", tint=WHITE)
    return img


def loop(closed, measure=False, flow_phase=None):
    title = "在支路上观察电压与电流" if measure else "电流要走完整回路"
    note = "电压表跨接在负载两端，电流表串接在示例支路中。" if measure else "箭头表示约定电流方向，电源负端是本示意电路的参考点。"
    if flow_phase is not None:
        note = "箭头表示常规电流方向，从电源正极经开关、负载回到电源负极。"
    img, d = base(title, note)
    color = ORANGE if closed else FAINT
    if closed and flow_phase is not None:
        color = "#D7AA83"
    d.line((266, 230, 480, 230), fill=color, width=7)
    d.line((584, 230, 939, 230, 939, 470, 266, 470), fill=color, width=7)
    d.line((266, 230, 266, 470), fill=color, width=7)
    d.line((487, 230, 576, 230 if closed else 179), fill=INK, width=7)
    for x in (480, 584):
        d.ellipse((x-7, 223, x+7, 237), fill=INK)
    node(d, (183, 308, 349, 397), "直流电源", tint=PALE_ORANGE)
    node(d, (856, 307, 1022, 397), "示例负载" if flow_phase is None else "负载",
         None if flow_phase is None else ("工作中" if closed else "已停止"),
         tint=PALE_ORANGE if closed else BG)
    label(d, (363, 302), "+", 31, INK)
    label(d, (362, 414), "−", 31, INK)
    if closed and flow_phase is None:
        for pts in ([(360, 230),(429, 230)], [(640,230),(705,230)],
                    [(939,411),(939,454)], [(829,470),(758,470)], [(535,470),(482,470)]):
            arrow(d, pts, ORANGE, 7)
    if closed and flow_phase is not None:
        segments = [
            ((266, 300), (266, 230)), ((266, 230), (939, 230)),
            ((939, 230), (939, 300)), ((939, 405), (939, 470)),
            ((939, 470), (266, 470)), ((266, 470), (266, 405)),
        ]
        walked = 0
        for (x0, y0), (x1, y1) in segments:
            length = abs(x1-x0) + abs(y1-y0)
            ux, uy = (x1-x0)/length, (y1-y0)/length
            for offset in range((flow_phase-walked) % 74, length, 74):
                if 14 <= offset <= length-14:
                    x, y = x0+ux*offset, y0+uy*offset
                    arrow(d, [(x-13*ux, y-13*uy), (x+11*ux, y+11*uy)], ORANGE, 5)
            walked += length
    if measure:
        for x, y, letter in ((741, 230, "A"), (761, 349, "V")):
            d.ellipse((x-25, y-25, x+25, y+25), fill=WHITE, outline=BLUE, width=3)
            label(d,(x,y),letter,24,BLUE,True)
        d.line((939,276,761,276,761,324), fill=BLUE, width=4)
        d.line((761,374,761,425,939,425), fill=BLUE, width=4)
        for y in (276,425):
            d.ellipse((933,y-6,945,y+6), fill=BLUE)
        label(d, (760, 522), "负载电压  U", 23, BLUE)
    else:
        state = "开关闭合" if closed else "开关断开"
        label(d, (532, 152), state, 26, ORANGE if closed else MUTED, True)
        if flow_phase is None:
            d.ellipse((260, 464, 272, 476), fill=INK)
            d.line((266, 476, 266, 505), fill=MUTED, width=2)
            label(d, (267, 523), "0 V 参考点", 22, MUTED)
        else:
            label(d, (600, 525), "有电流，负载工作" if closed else "回路断开，无持续电流",
                  28, ORANGE if closed else MUTED, True)
    return img


def architecture(phase, power_only=False):
    title = "动力与逻辑两条供电支路" if power_only else "一张图读懂供电、控制和反馈"
    note = "功能路径示意。实际电源回路、接口和额定参数按模块资料核对。"
    img, d = base(title, note)
    source = (90, 160, 270, 228)
    split = (329, 160, 528, 228)
    converter = (624, 160, 803, 228)
    legend_lines = (
        (ORANGE, "solid", "供电"),
        (BLUE, "dash", "控制"),
        (GREEN, "dot", "反馈"),
    )
    for i, (color, style, name) in enumerate(legend_lines):
        if power_only and i > 0:
            break
        x = 863+i*92
        arrow(d, [(x, 125), (x+22, 125)], color, 4, style, head=False)
        label(d, (x+30, 125), name, 17, color, anchor="lm")
    motor_on = phase >= 1
    logic_on = phase >= 2
    control_on = not power_only and phase >= 3
    feedback_on = not power_only and phase >= 4
    def path(points, enabled, color, style="solid"):
        arrow(d, points, color if enabled else FAINT, 6 if enabled else 3, style)
    path([(270,194),(329,194)], motor_on, ORANGE)
    path([(528,208),(624,208)], logic_on, ORANGE)
    path([(528,178),(559,178),(559,146),(828,146),(828,345)], motor_on, ORANGE)
    path([(711,228),(711,259),(584,259),(584,345)], logic_on, ORANGE)
    if not power_only:
        path([(274,382),(407,382)], control_on, BLUE, "dash")
        path([(634,382),(726,382)], control_on, BLUE, "dash")
    path([(930,382),(983,382)], motor_on, ORANGE)
    if not power_only:
        path([(1057,418),(1057,492),(945,492)], feedback_on, MUTED, "dash")
        path([(739,492),(497,492),(497,418)], feedback_on, GREEN, "dot")
        if feedback_on:
            label(d, (1001, 535), "机械转动", 16, MUTED)
    node(d, source, "电池", tint=PALE_ORANGE)
    node(d, split, "保护与分配", tint=PALE_ORANGE)
    node(d, converter, "电源转换", tint=PALE_ORANGE)
    if not power_only:
        node(d, (90,345,274,418), "指令来源", tint=PALE_BLUE)
    node(d, (407,345,634,418), "底盘控制器", tint=PALE_BLUE)
    node(d, (726,345,930,418), "电机驱动器", tint=PALE_ORANGE)
    node(d, (983,345,1130,418), "电机", tint=BG)
    if not power_only:
        node(d, (739,457,945,527), "编码器", tint=PALE_GREEN)
    captions = ("", "动力支路", "动力与逻辑支路", "加入控制路径", "加入编码器反馈")
    label(d, (595, 564), captions[phase], 25, INK, True)
    return img


def power_startup(step, motion_phase=0):
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    orange, blue = ORANGE, BLUE
    inactive = "#D1DCE5"
    lamp_on = "#1B9A5B"

    def route(points, enabled, color, control=False):
        ink = color if enabled else inactive
        arrow(d, points, ink, 5 if enabled else 3, "dash" if control else "solid")
        if enabled and not control:
            traveled = 0
            for (x0, y0), (x1, y1) in zip(points, points[1:]):
                length = abs(x1 - x0) + abs(y1 - y0)
                for offset in range((motion_phase*7 - traveled) % 46, length, 46):
                    if 5 < offset < length-13:
                        x = x0 + (x1-x0)*offset/length
                        y = y0 + (y1-y0)*offset/length
                        d.ellipse((x-2, y-2, x+2, y+2), fill=WHITE)
                traveled += length

    def device(box, title, detail, enabled, tint):
        x0, y0, x1, _ = box
        node(d, box, title, detail, tint=tint if enabled else BG)
        x, y = x1 - 15, y0 + 14
        d.ellipse((x-5, y-5, x+5, y+5), fill=lamp_on if enabled else inactive)

    label(d, (369, 104), "动力供电", 27, orange, True, anchor="lm")
    label(d, (368, 322), "逻辑供电", 27, blue, True, anchor="lm")
    d.line((370, 290, 840, 290), fill="#E5ECF2", width=2)

    # Two power rails share one switched battery node.
    route([(185, 330), (218, 330)], step >= 1, orange)
    route([(291, 330), (329, 330)], step >= 1, orange)
    route([(329, 330), (329, 194), (801, 194)], step >= 2, orange)
    route([(329, 330), (329, 424), (385, 424)], step >= 3, blue)
    route([(547, 424), (646, 424), (646, 369), (671, 369)], step >= 3, blue)
    route([(646, 424), (646, 514), (671, 514)], step >= 4, blue)
    route([(816, 514), (887, 514), (975, 514)], step >= 4, blue)
    route([(887, 514), (887, 264)], step >= 4, blue)
    route([(1053, 473), (1053, 309), (951, 309), (951, 264)],
          step >= 5, GREEN, control=True)
    route([(989, 195), (1036, 195)], step >= 6, orange)

    for x, y, color, active in ((329, 330, orange, step >= 1),
                                (646, 424, blue, step >= 3),
                                (887, 514, blue, step >= 4)):
        d.ellipse((x-6, y-6, x+6, y+6), fill=color if active else inactive, outline=WHITE)

    label(d, (254, 276), "电源开关", 21, bold=True)
    d.line((225, 330, 284, 330 if step >= 1 else 301),
           fill=orange if step >= 1 else INK, width=6)
    for x in (222, 288):
        d.ellipse((x-5, 325, x+5, 335), fill=INK)
    label(d, (254, 369), "闭合" if step >= 1 else "断开", 20, MUTED)

    device((52, 291, 184, 372), "电池", "12 V（示例）", step >= 1, PALE_ORANGE)
    device((386, 385, 546, 461), "DC-DC", "开关降压", step >= 3, PALE_BLUE)
    device((673, 333, 820, 404), "5 V 电路", "稳压供电", step >= 3, PALE_BLUE)
    device((672, 475, 815, 554), "LDO", "线性稳压", step >= 4, PALE_BLUE)
    device((977, 474, 1151, 553), "主控芯片", "3.3 V 供电", step >= 4, PALE_BLUE)
    d.rounded_rectangle((802, 154, 988, 263), 14,
                        fill=PALE_ORANGE if step >= 2 else BG, outline=EDGE, width=2)
    label(d, (895, 180), "电机驱动器", 23, bold=True)
    label(d, (814, 211), "VM", 17, orange if step >= 2 else MUTED, True, "lm")
    label(d, (887, 242), "VCC", 17, blue if step >= 4 else MUTED, True)
    label(d, (951, 242), "控制", 17, GREEN if step >= 5 else MUTED, True)
    d.ellipse((964, 164, 974, 174), fill=lamp_on if step >= 4 else inactive)

    label(d, (490, 172), "电池电压直达 VM", 21, orange if step >= 2 else MUTED, anchor="lm")
    label(d, (595, 402), "5 V", 20, blue if step >= 3 else MUTED, True)
    label(d, (857, 492), "3.3 V", 18, blue if step >= 4 else MUTED, True)
    label(d, (1000, 331), "启动指令", 18, GREEN if step >= 5 else MUTED)

    # The highlighted mark rotates with the shaft after the run command.
    motor_center = (1089, 195)
    d.ellipse((1036, 142, 1142, 248), fill=PALE_ORANGE if step >= 6 else BG,
              outline=orange if step >= 6 else EDGE, width=3)
    d.ellipse((1058, 164, 1120, 226), fill=WHITE, outline=MUTED, width=2)
    angle = motion_phase * pi / 8 if step >= 6 else 0
    tip = (motor_center[0] + 24*cos(angle), motor_center[1] + 24*sin(angle))
    d.line((motor_center, tip), fill=orange if step >= 6 else MUTED, width=5)
    cx, cy = motor_center
    d.ellipse((cx-6, cy-6, cx+6, cy+6), fill=INK)
    label(d, (1089, 270), "电机转动" if step >= 6 else "电机", 23,
          orange if step >= 6 else INK, True)

    captions = (
        "总开关断开",
        "闭合总开关",
        "动力支路接到驱动器 VM",
        "DC-DC 输出 5 V",
        "5 V 再经 LDO 稳到 3.3 V",
        "主控上电，发出启动指令",
        "各路上电，电机启动",
    )
    label(d, (600, 603), captions[step], 29, INK, True)
    label(d, (600, 643), "供电路径示意 · 本例驱动器 VCC 使用 3.3 V · 共地回线省略",
          17, MUTED)
    return img


def precheck(step):
    img, d = base("断电状态下的上电前检查", "用模块丝印和对应型号资料核对。")
    titles = ("核对极性", "确认插接", "检查固定")
    subs = ("辨认正、负端", "端子位置和接头到位", "留出运动空间")
    for index, x in enumerate((83, 432, 781)):
        active = index == step
        color = BLUE if active else MUTED
        card = (x, 156, x+335, 530)
        d.rounded_rectangle(card, 22, fill=PALE_BLUE if active else BG, outline=color, width=3)
        label(d, (x+167, 211), titles[index], 32, fill=color, bold=True)
        label(d, (x+167, 481), subs[index], 21, fill=MUTED)
        if index == 0:
            node(d, (x+71,275,x+264,398), "电源端子", tint=WHITE, stroke=color)
            label(d, (x+126, 372), "+", 42, ORANGE, True)
            label(d, (x+208, 372), "−", 42, INK, True)
        elif index == 1:
            d.rounded_rectangle((x+62,314,x+140,380), 8, fill=INK)
            d.rounded_rectangle((x+194,314,x+272,380), 8, fill=BLUE)
            arrow(d, [(x+185,349),(x+150,349)], color, 5)
            for y in (333,360):
                d.line((x+270,y,x+297,y), fill=INK, width=6)
        else:
            d.line((x+63,370,x+119,370,x+182,312,x+273,312), fill=INK, width=10)
            d.rounded_rectangle((x+167,307,x+198,351), 8, outline=color, width=5)
            d.ellipse((x+211,359,x+268,416), outline=MUTED, width=5)
    return img


def save_png(name, data):
    data.save(MEDIA / name, optimize=True)


def save_gif(name, items, directory=MEDIA):
    palette_frames = [image.quantize(colors=80, dither=Image.Dither.NONE) for image, _ in items]
    palette_frames[0].save(directory / name, save_all=True, append_images=palette_frames[1:],
                           duration=[duration for _, duration in items], loop=0, disposal=2, optimize=True)


def revision_canvas(page, title):
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    label(d, (56, 62), title, 43, bold=True, anchor="lm")
    label(d, (1144, 62), page, 19, MUTED, anchor="rm")
    return img, d


def revised_p20():
    img, d = revision_canvas("P20", "控制板亮了，驱动器有电吗？")
    label(d, (416, 150), "逻辑供电", 26, ORANGE, True, "lm")
    label(d, (416, 372), "动力供电", 26, ORANGE, True, "lm")

    arrow(d, [(240, 323), (306, 323)], ORANGE, 7, head=False)
    arrow(d, [(306, 323), (306, 232), (416, 232)], ORANGE, 7)
    arrow(d, [(627, 232), (779, 232)], ORANGE, 7)
    arrow(d, [(306, 323), (306, 443), (777, 443)], ORANGE, 7)
    d.ellipse((298, 315, 314, 331), fill=ORANGE)

    node(d, (56, 283, 240, 363), "电池与配电", tint=BG)
    node(d, (416, 190, 627, 274), "电源转换", tint=PALE_ORANGE)
    node(d, (779, 181, 1128, 284), "控制板", tint=PALE_GREEN, stroke=GREEN)
    d.ellipse((811, 223, 830, 242), fill=GREEN)
    node(d, (779, 393, 1128, 493), "电机驱动器", tint=PALE_ORANGE, stroke=ORANGE)
    label(d, (955, 316), "指示灯亮", 24, GREEN, True)
    label(d, (955, 528), "动力输入待确认", 24, ORANGE, True)
    d.rounded_rectangle((56, 576, 1128, 625), 10, fill=BG)
    label(d, (78, 601), "先核对驱动器动力输入端的供电", 24, bold=True, anchor="lm")
    return img


def revised_p22():
    img, d = revision_canvas("P22", "沿一只轮子读懂三条线路")
    d.rounded_rectangle((56, 144, 357, 559), 22, fill=BG)
    label(d, (207, 176), "向右横移", 28, BLUE, True)
    arrow(d, [(148, 212), (265, 212)], BLUE, 6)
    paste_chassis(img, (204, 348), scale=.78, inside_labels=False)
    label(d, (204, 335), "车头", 20, BLUE, True)
    d.rounded_rectangle((267, 254, 318, 329), 13, outline=BLUE, width=5)
    label(d, (207, 511), "右前轮组", 24, bold=True)
    label(d, (207, 540), "选一只轮子追线", 17, MUTED)

    lanes = (
        (140, "动力供电", ("电池", "电机驱动器", "电机"), ORANGE, PALE_ORANGE, "solid"),
        (285, "控制指令", ("上位机", "底盘控制器", "电机驱动器"), BLUE, PALE_BLUE, "dash"),
        (430, "转动反馈", ("电机轴转动", "编码器", "底盘控制器"), GREEN, PALE_GREEN, "dot"),
    )
    for y, title, items, color, tint, style in lanes:
        label(d, (415, y), title, 24, color, True, "lm")
        for index, item in enumerate(items):
            x = 415+index*251
            node(d, (x, y+31, x+195, y+96), item, tint=tint, stroke=color)
            if index < 2:
                mechanical = title == "转动反馈" and index == 0
                arrow(d, [(x+195, y+64), (x+251, y+64)],
                      MUTED if mechanical else color, 6, "solid" if mechanical else style)
    label(d, (416, 595), "四个轮组一起完成横移。图中展开一个轮组的功能路径。", 21, MUTED, anchor="lm")
    return img


def revised_p25():
    img, d = revision_canvas("P25", "换一块驱动板，你还能找到三类端子吗？")
    photos = ROOT / "work" / "public_course_media"
    for x, file, title, crop in (
        (58, "tao_tb_6.jpg", "TB6612FNG 市售板", (188, 187, 616, 616)),
        (435, "tao_drv_hoo_3.jpg", "DRV8833 市售板", (24, 120, 774, 769)),
    ):
        with Image.open(photos / file) as opened:
            photo = opened.crop(crop).convert("RGB")
        photo.thumbnail((355, 355), Image.Resampling.LANCZOS)
        img.paste(photo, (x+(355-photo.width)//2, 146+(355-photo.height)//2))
        label(d, (x+178, 538), title, 25, INK, True)
    d.line((827, 158, 827, 557), fill=EDGE, width=2)
    label(d, (863, 196), "在两块板上找", 26, bold=True, anchor="lm")
    for y, title, color in [(290, "动力输入", ORANGE), (367, "控制端", BLUE), (444, "电机输出", ORANGE)]:
        d.ellipse((864, y-5, 875, y+6), fill=color)
        label(d, (892, y), title, 33, bold=True, anchor="lm")
    label(d, (58, 607), "录播任务  给两块板各找一遍，再记下一项换板时要查的参数", 22, MUTED, anchor="lm")
    return img


if "--power-startup" in sys.argv:
    destination = ROOT / "底盘供电"
    destination.mkdir(exist_ok=True)
    frames = [(power_startup(0), 950)]
    frames += [(power_startup(step, phase), 90)
               for step, count in enumerate((8, 14, 15, 17, 12, 44), start=1)
               for phase in range(count)]
    save_gif("底盘两路供电与电机启动.gif", frames, destination)
    raise SystemExit


if "--dc-loop" in sys.argv:
    destination = ROOT / "直流回路"
    destination.mkdir(exist_ok=True)
    frames = [(loop(False, flow_phase=0), 1400)]
    frames += [(loop(True, flow_phase=index*4), 80) for index in range(56)]
    crop = (134, 117, 1098, 581)
    save_gif("直流回路_开关通断.gif",
             [(image.crop(crop), duration) for image, duration in frames], destination)
    raise SystemExit


if "--p10-magnetic" in sys.argv:
    destination = ROOT / "P10编码器"
    destination.mkdir(exist_ok=True)
    frames = [
        (magnetic_encoder_frame(direction, frame / 40),
         900 if frame == 0 else 1300 if frame == 40 else 100)
        for direction in (1, -1)
        for frame in range(41)
    ]
    save_gif("P10_磁式增量编码器_AB相原理.gif", frames, destination)
    raise SystemExit


if "--revised-lessons" in sys.argv:
    for key, draw_slide in (("P20", revised_p20), ("P22", revised_p22), ("P25", revised_p25)):
        draw_slide().save(OUT / f"M02-05_{key}_revised.png", optimize=True)
    raise SystemExit


save_png("P01_chassis.png", cover())
save_png("P05_motion_still.png", motion(1, .7))
save_png("P06_hardware_locations.png", locations())
save_png("P09_driver_still.png", driver(1))
save_png("P10_encoder_still.png", encoder(2, .2))
save_png("P14_controller_architectures.png", controls())
save_png("P15_measurement_points.png", loop(True, True))
save_png("P17_complete_circuit_still.png", loop(True))
save_png("P20_power_paths.png", architecture(2, True))
save_png("P22_system_paths.png", architecture(4))
save_png("P23_pre_power_checks_still.png", precheck(0))
save_gif("P05_motion.gif", [(motion(m, step/10), 700 if step == 0 else (1000 if step == 10 else 90))
                             for m in range(3) for step in range(11)])
save_gif("P09_driver.gif", [(driver(m), 1450) for m in range(3)])
save_gif("P10_encoder.gif", [(encoder(m, t/8), 140 if m == 2 else 230)
                              for m in range(3) for t in range(8)])
save_gif("P17_complete_circuit.gif", [(loop(on), 1500) for on in (False, True)])
save_gif("P20_power_paths.gif", [(architecture(m, True), 1650) for m in (1, 2)])
save_gif("P22_system_paths.gif", [(architecture(m), 1500 if m != 4 else 2200) for m in (2, 3, 4)])
save_gif("P23_pre_power_checks.gif", [(precheck(m), 1600) for m in range(3)])

preview = Image.new("RGB", (1200, 1119), BG)
draw = ImageDraw.Draw(preview)
label(draw, (32, 37), "M02-05 原创教学素材预览", 30, bold=True, anchor="lm")
tiles = [
    ("P01 通用底盘", cover()), ("P05 横移 GIF", motion(1, .7)),
    ("P06 部件定位", locations()), ("P09 驱动器 GIF", driver(1)),
    ("P10 编码器 GIF", encoder(2, .2)), ("P14 控制器分工", controls()),
    ("P15 测量位置", loop(True, True)), ("P17 回路 GIF", loop(True)),
    ("P20 供电分支 GIF", architecture(2, True)), ("P22 三条线路 GIF", architecture(4)),
    ("P23 上电前检查 GIF", precheck(1)),
]
for i, (caption, tile) in enumerate(tiles):
    x, y = 18+(i%3)*394, 63+(i//3)*252
    preview.paste(tile.resize((376, 212), Image.Resampling.LANCZOS), (x,y))
    label(draw, (x+12, y+230), caption, 20, anchor="lm")

preview.save(OUT / "M02-05_visual_preview.png", optimize=True)
(MEDIA / "P22_system_paths.gif").replace(OUT / "M02-05_P22_system_paths.gif")
with ZipFile(OUT / "M02-05_original_visuals.zip", "w", ZIP_DEFLATED) as bundle:
    for file in sorted(MEDIA.glob("*")):
        bundle.write(file, file.name)
    bundle.write(OUT / "M02-05_P22_system_paths.gif", "P22_system_paths.gif")

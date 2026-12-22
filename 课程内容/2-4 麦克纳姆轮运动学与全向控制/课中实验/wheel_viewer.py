"""Wheel kinematics viewer.

Pick a drive type, command a body velocity (vx forward, vy left, w turn left)
and watch how every wheel has to spin to make that motion happen.

  stripes moving on a wheel = it is rolling (they move the way the top of the tyre moves)
  green = spinning forward, red = spinning backward, grey = stopped
  purple arrow = sideways slip; orange = example traction; blue = resultant or velocity

Drive with the sliders or hold keys: W/S forward/back, A/D turn, Q/E strafe,
Space stop, R reset, M demo, P pause, V load verification example, 1-5 pick drive type.

    python wheel_viewer.py
"""
# MIT License
#
# Copyright (c) 2026 Md. Jawadul Karim
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

import math
from collections import deque

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
from matplotlib.text import Text
from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle
from matplotlib.transforms import Affine2D
from matplotlib.widgets import Button, RadioButtons, Slider, TextBox

R = 0.05            # wheel radius (m)
WW = 0.04           # wheel width, top view (m)
A, B = 0.18, 0.15   # half wheelbase (front/back), half track (left/right)
KIWI = 0.17         # omni wheel distance from centre
MAX_STEER = math.radians(35)
DT = 0.03

DEMO = [  # (label, vx, vy, w), 3 s each
    ("前进", 0.3, 0, 0),
    ("后退", -0.3, 0, 0),
    ("原地旋转", 0, 0, 1.5),
    ("向左转弯", 0.3, 0, 1.0),
    ("左移", 0, 0.3, 0),
    ("斜向移动", 0.25, 0.25, 0),
    ("横移并旋转", 0, 0.3, 1.0),
]


def wheel(name, x, y, kind, heading=0.0, s=0, r=R):
    return dict(name=name, pos=(x, y), kind=kind, heading=heading, s=s, r=r, last=heading)


def four(kind, s=(0, 0, 0, 0)):
    return [wheel("FL", A, B, kind, s=s[0]), wheel("FR", A, -B, kind, s=s[1]),
            wheel("RL", -A, B, kind, s=s[2]), wheel("RR", -A, -B, kind, s=s[3])]


ROBOTS = {
    "2-wheel differential": dict(
        drive="diff", body=("rect", 0.30, 0.23),
        wheels=[wheel("L", 0, B, "fixed"), wheel("R", 0, -B, "fixed"),
                wheel("caster", -0.12, 0, "caster", r=0.025)],
        eq="两轮差速底盘\n\n左轮 = (vx − Bω) / R\n右轮 = (vx + Bω) / R\n\n左右轮速差决定转向。万向轮不计驱动力。\n无法独立横移，忽略 vy。"),
    "4-wheel skid steer": dict(
        drive="skid", body=("rect", 2 * A + 0.06, 2 * B - 0.07),
        wheels=four("fixed"),
        eq="四轮滑移转向底盘\n\n左侧 = (vx − Bω) / R\n右侧 = (vx + Bω) / R\n\n紫色箭头表示侧滑，不计入牵引合力。\n忽略横移指令 vy。"),
    "4-wheel mecanum": dict(
        drive="holo", body=("rect", 2 * A + 0.06, 2 * B - 0.07),
        wheels=four("mecanum", (-1, 1, 1, -1)),
        eq=""),
    "3-wheel omni (kiwi)": dict(
        drive="holo", body=("circle", KIWI),
        wheels=[wheel(n, KIWI * math.cos(p), KIWI * math.sin(p), "omni", heading=p + math.pi / 2)
                for n, p in (("F", 0.0), ("BL", 2 * math.pi / 3), ("BR", -2 * math.pi / 3))],
        eq="三轮全向轮底盘\n\n轮速 = (−sinθ × vx + cosθ × vy + Lω) / R\n轮位角 θ 为 0°、120°、240°。\n\n滚子允许车轮沿侧向自由移动。"),
    "4-wheel car (Ackermann)": dict(
        drive="ackermann", body=("rect", 2 * A + 0.06, 2 * B - 0.07),
        wheels=[wheel("FL", A, B, "steer"), wheel("FR", A, -B, "steer"),
                wheel("RL", -A, B, "fixed"), wheel("RR", -A, -B, "fixed")],
        eq="阿克曼转向底盘\n\n曲率 = ω / vx （vx 非零）\n最大转向角为 35°。\n\n转向受车速限制，无法原地旋转。\n前轮按不同角度转向，忽略横移指令。\n示例按四轮驱动计算，不含轮胎侧向力。"),
}


def solve(robot, vx, vy, w):
    """Body command -> what each wheel does. Returns actual (vx, vy, w) and per wheel (heading, omega, slip)."""
    drive = robot["drive"]
    if drive in ("diff", "skid", "ackermann"):
        vy = 0.0
    if drive == "ackermann":
        k_max = math.tan(MAX_STEER) / (2 * A)
        w = float(np.clip(w, -abs(vx) * k_max, abs(vx) * k_max))
        vy = w * A  # body frame is at the centre, rear axle must not slide sideways

    out = []
    for wh in robot["wheels"]:
        px, py = wh["pos"]
        cx, cy = vx - w * py, vy + w * px  # ground speed of this wheel's contact point
        h = wh["heading"]
        if wh["kind"] in ("steer", "caster"):
            if math.hypot(cx, cy) > 1e-4:
                h = math.atan2(cy, cx)
                if wh["kind"] == "steer" and cx < 0:
                    h = math.atan2(-cy, -cx)  # reversing: keep the wheel facing forward
                wh["last"] = h
            h = wh["last"]
        roll = cx * math.cos(h) + cy * math.sin(h)
        slip = -cx * math.sin(h) + cy * math.cos(h)
        if wh["kind"] == "mecanum":
            roll, slip = cx + wh["s"] * cy, 0.0  # rollers take up the rest
        elif wh["kind"] != "fixed":
            slip = 0.0  # omni rollers, steering and casters absorb sideways motion
        out.append((h, roll / wh["r"], slip))
    return (vx, vy, w), out



def make_wheel(ax, body_tf, wh):
    """Create one wheel's artists once; update_wheel moves them every frame."""
    r = wh["r"]
    L, W = 2 * r, (0.02 if wh["kind"] == "caster" else WW)
    aff = Affine2D()
    tf = aff + body_tf
    rect = Rectangle((-L / 2, -W / 2), L, W, transform=tf, ec="black", lw=1, zorder=3, animated=True)
    ax.add_patch(rect)
    skew = math.radians(-45 * wh["s"]) if wh["kind"] == "mecanum" else 0.0
    dx = W / 2 * math.tan(skew)
    stripes = []
    for _ in range(7 if wh["kind"] == "mecanum" else 5):
        line = Line2D([], [], transform=tf, color="white", lw=1.4, zorder=4, animated=True)
        line.set_clip_path(rect)
        ax.add_line(line)
        stripes.append(line)
    arts = [rect, *stripes]
    if wh["kind"] == "omni":
        arts.append(ax.add_line(Line2D([-L / 2, L / 2], [0, 0], transform=tf, color="black",
                                       lw=0.6, ls=":", zorder=4, animated=True)))
    slip = FancyArrowPatch((0, 0), (0, 0), arrowstyle="-|>", mutation_scale=12, color="#863bb4",
                           lw=2, transform=tf, zorder=5, animated=True)
    ax.add_patch(slip)
    arts.append(slip)
    return dict(wh=wh, aff=aff, rect=rect, stripes=stripes, slip=slip, L=L, W=W, dx=dx,
                span=L + 2 * abs(dx)), arts


def update_wheel(w, h, phase, omega, slip):
    wh = w["wh"]
    w["aff"].clear().rotate(h).translate(*wh["pos"])
    w["rect"].set_facecolor(color_for(omega, "#616161"))
    n, span, dx, W = len(w["stripes"]), w["span"], w["dx"], w["W"]
    for k, line in enumerate(w["stripes"]):
        u = (k * span / n + phase * wh["r"]) % span - span / 2
        line.set_data([u - dx, u + dx], [-W / 2, W / 2])
    w["slip"].set_visible(abs(slip) > 0.01)
    w["slip"].set_positions((0, 0), (0, slip * 0.6))


def color_for(omega, idle):
    return "#2e7d32" if omega > 1e-9 else "#c62828" if omega < -1e-9 else idle


# key -> (axis, direction); axis 0 = vx, 1 = vy, 2 = w
DRIVE_KEYS = {"w": (0, 1), "up": (0, 1), "s": (0, -1), "down": (0, -1),
              "q": (1, 1), "e": (1, -1),
              "a": (2, 1), "left": (2, 1), "d": (2, -1), "right": (2, -1)}
MAX_CMD = (0.5, 0.5, 2.0)
ACCEL = (1.0, 1.0, 4.0)  # per second, so keys ramp up/down like an RC car
VIEW = 0.7               # half-size of the view around the robot (m)
GRID = 0.25


MEC = "4-wheel mecanum"
NAMES = ["两轮差速底盘", "四轮滑移转向底盘", "麦克纳姆轮底盘", "三轮全向轮底盘", "阿克曼转向底盘"]
LABELS = dict(FL="左前", FR="右前", RL="左后", RR="右后", L="左轮", R="右轮",
              F="前轮", BL="左后", BR="右后", caster="万向轮")
BASIC = [("前进", .3, 0, 0), ("后退", -.3, 0, 0), ("左移", 0, .3, 0),
         ("右移", 0, -.3, 0), ("左转", 0, 0, 1), ("右转", 0, 0, -1)]


def mecanum_model(r, a, b):
    """Build a local model so other chassis keep their original dimensions."""
    wheels = four("mecanum", (-1, 1, 1, -1))
    for wh, x, y in zip(wheels, (a, a, -a, -a), (b, -b, b, -b)):
        wh.update(pos=(x, y), r=r)
    return dict(ROBOTS[MEC], wheels=wheels, body=("rect", 2*a, max(b, 2*b - WW)))


RAD_PER_NEWTON = 10.0  # Illustrative mapping, not a physical motor model.


def force_command(robot, values, geometry):
    """Project illustrative wheel rates onto motion allowed by the chassis."""
    rates = np.asarray(values) * RAD_PER_NEWTON
    drive = robot["drive"]
    if robot["wheels"][0]["kind"] == "mecanum":
        command = forward(rates, *geometry)
    elif drive == "holo":
        # The three omni wheel axes are tangential and 120 degrees apart.
        axes = [wh["heading"] for wh in robot["wheels"]]
        vx = 2*R/3 * sum(v*math.cos(h) for v, h in zip(rates, axes))
        vy = 2*R/3 * sum(v*math.sin(h) for v, h in zip(rates, axes))
        command = (vx, vy, R*sum(rates)/(3*KIWI))
    else:
        # Left/right imbalance requests a turn. solve() constrains Ackermann steering.
        left = R * rates[::2].mean()
        right = R * rates[1::2].mean()
        command = ((left + right)/2, 0., (right - left)/(2*B))
    scale = max(1., *(abs(v)/bound for v, bound in zip(command, MAX_CMD)))
    return [float(v/scale) if abs(v)>1e-12 else 0. for v in command], scale


def resultant(wheels, signed_forces, headings=None):
    """Signed contact forces along unit traction axes, in body coordinates."""
    vectors = []
    fx = fy = moment = 0.
    if headings is None:
        headings = [wh["last"] for wh in wheels]
    if len(wheels) != len(signed_forces) or len(wheels) != len(headings):
        raise ValueError("轮位、牵引力和方向数量必须一致")
    for wh, value, heading in zip(wheels, signed_forces, headings):
        x, y = wh["pos"]
        if wh["kind"] == "mecanum":
            u = value / math.sqrt(2)
            v = wh["s"] * u
        elif wh["kind"] == "caster":
            u = v = 0.
        else:
            u, v = value * math.cos(heading), value * math.sin(heading)
        vectors.append((u, v))
        fx += u
        fy += v
        moment += x*v - y*u
    return vectors, (fx, fy), moment


def forward(rates, r, a, b):
    """Least-squares body velocity from signed FL, FR, RL, RR rates in rad/s."""
    fl, fr, rl, rr = rates
    return (r * (fl + fr + rl + rr) / 4,
            r * (-fl + fr + rl - rr) / 4,
            r * (-fl + fr - rl + rr) / (4 * (a + b)))


def calculate(command, geometry, model, rates=None):
    """Round trip from either three commands or four wheel rates, without rounding."""
    if rates is None:
        _, states = solve(model, *command)
        rates = tuple(om for _, om, _ in states)
        result = forward(rates, *geometry)
        errors = tuple(abs(u-v) for u, v in zip(command, result))
    else:
        result = forward(rates, *geometry)
        _, predicted = solve(model, *result)
        errors = tuple(abs(om-v) for (_, om, _), v in zip(predicted, rates))
    return rates, result, errors


class NumberBox(TextBox):
    def _resize(self, event):
        # ResizeEvent has no inaxes attribute (Matplotlib 3.11).
        self.stop_typing()

    def stop_typing(self):
        # Matplotlib otherwise redraws the entire figure for each unfocused box.
        if self.capturekeystrokes:
            super().stop_typing()


def build():
    # free up the keys matplotlib normally uses (s = save, q = quit, arrows = history...)
    for k in list(plt.rcParams):
        if k.startswith("keymap."):
            plt.rcParams[k] = []

    plt.rcParams.update({"font.family": ["Microsoft YaHei", "SimHei", "DejaVu Sans"],
                         "axes.unicode_minus": False, "toolbar": "None", "font.size": 10,
                         "text.color": "#173451", "axes.edgecolor": "#c7d6e2"})
    fig = plt.figure(figsize=(15, 8.6), facecolor="#eef3f8")
    fig.canvas.manager.set_window_title("第7课 · 机器人运动学实验室")
    ax = fig.add_axes([.245, .31, .409, .62])
    ax_bar = fig.add_axes([.705, .581, .272, .33])
    ax_txt = fig.add_axes([.684, .035, .307, .48])
    ax_detail = fig.add_axes([.684, .531, .307, .408])
    ax_detail.axis("off")
    ax_detail.set_visible(False)
    blue = "#105c91"
    buttons = {}

    def button(key, x, y, width, label, primary=False):
        btn = Button(fig.add_axes([x, y, width, .043]), label,
                     color=blue if primary else "white",
                     hovercolor="#1976ab" if primary else "#d7ecfa")
        btn.label.set(color="white" if primary else blue, fontsize=10)
        buttons[key] = btn
        return btn

    def heading(x, y, text):
        return fig.text(x, y, text, color=blue, fontsize=11, va="center")

    heading(.015, .96, "01   选择机器人底盘")
    heading(.25, .96, "02   运动仿真")
    heading(.685, .96, "03   运动学分析")
    button("vectors", .393, .94, .123, "切换到速度图")
    button("forces", .524, .94, .123, "设置轮力")
    force_panel = fig.add_axes([.684, .531, .307, .399])
    force_panel.axis("off")
    force_panel.text(.02, .94, "驱动轮牵引力  /  N", color=blue, fontsize=12)
    force_panel.text(.02, .755, "正值沿正转牵引方向，负值反向。\n点击应用后按等效轮速运动，自动解除暂停。")
    force_boxes, force_labels = [], []
    for i in range(4):
        x, y = .692 + .15*(i % 2), .742 - .074*(i // 2)
        force_labels.append(force_panel.text((x-.684)/.307, (y-.511)/.399, "", va="center"))
        force_boxes.append(NumberBox(fig.add_axes([x+.065, y, .074, .043]), "", initial="1"))
    button("use_force", .692, .605, .136, "应用手动力", True)
    button("auto_force", .842, .605, .136, "恢复随动示例")
    force_panel.text(.02, .04, "教学映射：1 N 对应 10 rad/s，超限等比缩放。", fontsize=9)

    radio = RadioButtons(fig.add_axes([.015, .72, .205, .206]),
                         [f"{i}   {n}" for i, n in enumerate(NAMES, 1)], active=2,
                         activecolor=blue, useblit=False)
    heading(.015, .682, "底盘几何参数  /  m")
    geom = []
    for i, (lab, val) in enumerate(zip(("半径 R", "半轴距 A", "半轮距 B"), (R, A, B))):
        x = .015 + .07*i
        fig.text(x, .636, lab, fontsize=9)
        geom.append(NumberBox(fig.add_axes([x, .578, .065, .044]), "", initial=str(val)))
    button("apply", .015, .521, .1, "应用尺寸", True)
    button("default", .12, .521, .1, "恢复默认")
    heading(.015, .48, "计算模式")
    button("inverse", .015, .405, .1, "逆解 · 车速")
    button("forward", .12, .405, .1, "正解 · 轮速")
    field_labels, fields = [], []
    for i in range(4):
        y = .348 - i*.054
        field_labels.append(fig.text(.015, y+.021, "", va="center", fontsize=9.5))
        fields.append(NumberBox(fig.add_axes([.12, y, .1, .042]), "", initial="0"))
    button("compute", .015, .127, .1, "计算并应用", True)
    button("example", .12, .127, .1, "实验三示例")
    status = fig.text(.015, .095, "", va="top", fontsize=9, color=blue)
    button("detail", .885, .942, .102, "展开计算", True)
    b_stop = button("stop", .25, .191, .094, "停止 / 清零")
    b_demo = button("demo", .351, .191, .094, "自动演示")
    b_reset = button("reset", .452, .191, .094, "位置复位")
    button("pause", .553, .191, .094, "暂停仿真", True)
    for i, (label, *_) in enumerate(BASIC):
        button(label, .25 + i*.067, .252, .062, label)
    sliders = [Slider(fig.add_axes([.335, y, .265, .019]), lab, -m, m, valinit=0.,
                      valfmt="%+.3f", color=blue)
               for y, lab, m in ((.15, "前进 vx (m/s)", .5), (.114, "左移 vy (m/s)", .5),
                                 (.078, "旋转 ω (rad/s)", 2.))]
    fig.text(.25, .022, "W/S 前后    Q/E 横移    A/D 转向    空格 停止    R 复位    P 暂停    V 示例", fontsize=9)
    # world view is drawn around the robot, so the axes limits never change and we can blit
    for a in (ax, ax_bar, ax_txt):
        a.set_xticks([])
        a.set_yticks([])
    ax.set_xlim(-VIEW, VIEW)
    ax.set_ylim(-VIEW, VIEW)
    ax.set_aspect("equal")
    ax_bar.set_xlim(-0.5, 3.5)
    ax_bar.set_ylim(-40, 40)
    ax_bar.set_yticks(range(-40, 41, 10))
    ax_bar.set_ylabel("角速度 (rad/s)")
    ax_bar.set_title("车轮转速    绿 · 正转    红 · 反转    灰 · 停止", fontsize=10)
    ax_bar.axhline(0, color="black", lw=0.8)
    ax_txt.axis("off")

    grid = LineCollection([], colors="#dddddd", lw=1, zorder=0, animated=True)
    ax.add_collection(grid)
    trail = ax.add_line(Line2D([], [], color="#90caf9", lw=1.5, zorder=1, animated=True))
    vel = FancyArrowPatch((0, 0), (0, 0), arrowstyle="-|>", mutation_scale=18, color="#1565c0",
                          lw=2.5, zorder=6, animated=True)
    ax.add_patch(vel)
    title = ax.text(0.5, 0.97, "", transform=ax.transAxes, ha="center", va="top", fontsize=13,
                    animated=True)
    # Keep arrow lengths on a common scale. Text remains upright as the chassis turns.
    orange = "#cb5100"
    arrows, tags = [], []
    for i in range(5):
        arrow = FancyArrowPatch((0, 0), (0, 0), arrowstyle="-|>", shrinkA=0, shrinkB=0,
                                color=orange if i < 4 else blue, mutation_scale=14 if i < 4 else 19,
                                lw=2.3 if i < 4 else 3.2, zorder=7+i*.1, animated=True)
        ax.add_patch(arrow)
        arrows.append(arrow)
        if i < 4:
            tags.append(ax.text(0, 0, "", color=orange, ha="center", va="center", fontsize=9,
                                bbox=dict(boxstyle="round,pad=.18", fc="#fff6e8", ec="none"),
                                zorder=9, animated=True))
    info = ax.text(.5, .905, "", ha="center", va="top", transform=ax.transAxes,
                   fontsize=9, color=blue, animated=True, zorder=10)
    legend = ax.text(.5, .075, "", ha="center", va="bottom", transform=ax.transAxes,
                     fontsize=9, color=orange, animated=True, zorder=10)
    leaders = LineCollection([], colors="#b88258", lw=.9, linestyles="dotted",
                             animated=True, zorder=2)
    ax.add_collection(leaders)
    force_arts = [leaders, *arrows, *tags, info, legend]

    def draw_forces(states, theta, limit):
        wheels = st["driven"]
        inputs = [states[i] for i in st["drive_indices"]]
        manual = st["forces"] is not None
        values = st["forces"] if manual else [rate / RAD_PER_NEWTON for _, rate, _ in inputs]
        vectors, total, moment = resultant(wheels, values, [h for h, _, _ in inputs])
        total = tuple(0. if abs(v) < 1e-10 else v for v in total)
        magnitude = math.hypot(*total)
        angle = math.degrees(math.atan2(total[1], total[0])) if magnitude > 1e-10 else None
        direction = f"{angle:+.1f}°" if angle is not None else "无方向"
        if abs(moment) < 1e-10:
            moment = 0.
        info.set_text(f"牵引合力 {magnitude:.2f} N   相对车头 {direction}   力矩 {moment:+.2f} N·m")
        source = "手动输入" if manual else "示意 10 rad/s 对应 1 N"
        legend.set_text(f"橙色 · 轮力    蓝色 · 合力    {source}    等比缩放")
        cs, sn = math.cos(theta), math.sin(theta)

        def rotate(x, y):
            return cs*x - sn*y, sn*x + cs*y

        # Fit all vectors with a single scale, preserving their relative lengths.
        radius = math.hypot(*wheels[0]["pos"])
        # Small forces remain visible without scaling any individual wheel independently.
        peak = max(map(abs, values))
        scale = limit / max(2.2, magnitude/.63, peak/min(.31, .70-radius/limit))
        positions = [rotate(*wh["pos"]) for wh in wheels]
        # Reserve the last (blue) arrow for the resultant even on 2/3-wheel models.
        count = len(wheels)
        for i in range(len(tags)):
            tags[i].set_visible(i < count)
            arrows[i].set_visible(False)
        active = arrows[:count] + [arrows[-1]]
        for arrow, (x, y), vec in zip(active, positions + [(0., 0.)], vectors + [total]):
            u, v = rotate(*vec)
            arrow.set_visible(math.hypot(u, v) > 1e-10)
            arrow.set_positions((x, y), (x + scale*u, y + scale*v))
        for i, ((x, y), tag) in enumerate(zip(positions, tags)):
            tag.set_text(f'{wheels[i]["name"]} {abs(values[i]):.2f} N')
            tag.set_position((.69*limit*x/radius, .61*limit*y/radius))
        leaders.set_segments([(pos, tag.get_position()) for pos, tag in zip(positions, tags)])

    def text_at(axis, x, y, size=10, color="#183449"):
        return axis.text(x, y, "", va="top", fontsize=size, color=color, animated=True,
                         transform=axis.transAxes, linespacing=1.48)

    summary = text_at(ax_txt, .01, .99, 11, blue)
    table = [text_at(ax_txt, x, .88) for x in (.01, .3, .56, .8)]
    check = text_at(ax_txt, .01, .41, 11, blue)
    comparison = [text_at(ax_txt, x, .31, 9.5) for x in (.01, .23, .49, .75)]
    details = text_at(ax_detail, .01, .99, 10)
    outputs = [summary, *table, check, *comparison]

    def show_results(robot, rates, body, errors):
        for artist in outputs:
            artist.set_text("")
        if st["name"] != MEC:
            summary.set_text(robot["eq"])
            return
        r, a, b = st["geometry"]
        k = a + b
        direct = st["forward"]
        summary.set_text(f"四轮速度    R = {r:g} m     A + B = {k:g} m")
        table[0].set_text("轮位\n左前 FL\n右前 FR\n左后 RL\n右后 RR")
        table[1].set_text("角速度 rad/s\n" + "\n".join(f"{v:+.3f}" for v in rates))
        table[2].set_text("转速 RPM\n" + "\n".join(f"{v*30/math.pi:+.2f}" for v in rates))
        table[3].set_text("方向\n" + "\n".join("停止" if abs(v)<1e-9 else
                                             "正转" if v>0 else "反转" for v in rates))
        ok = max(errors) < 1e-8
        check.set_color("#097453" if ok else "#af3d15")
        if direct:
            check.set_text("正解验证通过 · 轮速相容" if ok else "轮速不相容 · 下方为估计值")
            heads = ("分量", "正解估计", "轮位", "轮速残差 rad/s")
            rows = [["vx (m/s)", "vy (m/s)", "ω (rad/s)"], [f"{v:+.4f}" for v in body],
                    ["FL", "FR", "RL", "RR"], [f"{e:.6f}" for e in errors]]
        else:
            check.set_text("正逆解验证通过" if ok else "正逆解结果不一致")
            heads = ("分量", "输入", "正解反算", "绝对误差")
            rows = [["vx (m/s)", "vy (m/s)", "ω (rad/s)"],
                    [f"{v:+.4f}" for v in st["cmd"]], [f"{v:+.4f}" for v in body],
                    [f"{e:.6f}" for e in errors]]
        for artist, head, values in zip(comparison, heads, rows):
            artist.set_text("\n".join([head, *values]))
        if not st["detail"]:
            return
        x, y, w = body if direct else st["cmd"]
        fl, fr, rl, rr = rates
        inverse_lines = [f"逆解    K = A + B = {k:g} m，轮速 = (vx ± vy ± Kω) / R"]
        for name, dy, rot in zip(("FL", "FR", "RL", "RR"), (-y, y, y, -y), (-k*w, k*w, -k*w, k*w)):
            inverse_lines.append(f"{name}   ({x:.3f} {dy:+.3f} {rot:+.3f}) / {r:g} = {(x+dy+rot)/r:.3f}")
        forward_lines = ["正解    按 FL、FR、RL、RR 顺序代入轮速",
                         f"vx = {r:g} × ({fl:.2f} {fr:+.2f} {rl:+.2f} {rr:+.2f}) / 4",
                         f"vy = {r:g} × ({-fl:.2f} {fr:+.2f} {rl:+.2f} {-rr:+.2f}) / 4",
                         f"ω  = {r:g} × ({-fl:.2f} {fr:+.2f} {-rl:+.2f} {rr:+.2f}) / {4*k:g}",
                         f"结果    vx = {body[0]:.3f}    vy = {body[1]:.3f}    ω = {body[2]:.3f}"]
        sections = [inverse_lines, forward_lines]
        if direct:
            sections.reverse()
        details.set_text("\n\n".join("\n".join(lines) for lines in sections)
                         + "\n\n显示值已四舍五入，计算使用完整精度。")

    live = ax.text(0.02, 0.02, "", transform=ax.transAxes, va="bottom",
                   fontsize=9, animated=True)
    # Keep numeric readouts inside a blitted axes to avoid stale digits.
    readouts = fig.add_axes([.604, .07, .06, .105])
    readouts.axis("off")
    slider_arts = []
    for i, s in enumerate(sliders):
        s.valtext.set_visible(False)
        s.valtext = readouts.text(.02, (.089 - i*.036)/.105, "+0.000", va="center",
                                  fontsize=9, transform=readouts.transAxes)
        s.drawon = False  # we redraw them ourselves in the blit
        for a in (s.poly, s._handle, s.valtext):
            a.set_animated(True)
            slider_arts.append(a)
    fixed_arts = [grid, trail, vel, title, live, *outputs]

    body_aff = Affine2D()
    body_tf = body_aff + ax.transData
    st = dict(name=None, pose=[0.0, 0.0, 0.0], trail=deque(maxlen=600), cmd=[0.0, 0.0, 0.0],
              keyed=[False, False, False], held=set(), demo=False, t=0.0, step=-1,
              robot_arts=[], bar_arts=[], wheels=[], bars=[], phases=None)

    st.update(model=mecanum_model(R, A, B), geometry=(R, A, B), rates=(0.,)*4,
              forward=False, detail=False, paused=False, vectors=True, forces=None, settings=False)

    def pick(label):
        name = list(ROBOTS)[int(label[0])-1]
        robot = st["model"] if name == MEC else ROBOTS[name]
        st["drive_indices"] = [i for i, wh in enumerate(robot["wheels"]) if wh["kind"] != "caster"]
        st["driven"] = [robot["wheels"][i] for i in st["drive_indices"]]
        if name != st["name"]:
            cancel_drive()
            st["cmd"][:] = [0.]*3
            reset()
            st["forward"] = False
            layout_fields()
            change_view(False)
            st["forces"] = None
            fill(force_boxes, [1.] * len(st["driven"]))
        limit = VIEW
        if name == MEC:
            r, a, b = st["geometry"]
            limit = max(VIEW, 2.25*math.hypot(a, b), 1.65*(max(a, b)+r))
        ax.set_xlim(-limit, limit)
        ax.set_ylim(-limit, limit)
        st["limit"] = limit
        buttons["detail"].ax.set_visible(name == MEC)
        buttons["detail"].set_active(name == MEC)
        for a in st["robot_arts"] + st["bar_arts"]:
            a.remove()
        shape = robot["body"]
        if shape[0] == "rect":
            body = Rectangle((-shape[1] / 2, -shape[2] / 2), shape[1], shape[2], transform=body_tf,
                             fc="#eceff1", ec="#37474f", lw=1.5, zorder=2, animated=True)
            nose = shape[1] / 2
        else:
            body = Circle((0, 0), shape[1], transform=body_tf, fc="#eceff1", ec="#37474f", lw=1.5,
                          zorder=2, animated=True)
            nose = shape[1] * 0.8
        tip = Polygon([(nose - 0.06, 0.04), (nose - 0.06, -0.04), (nose, 0)], transform=body_tf,
                      fc="#37474f", zorder=2, animated=True)
        ax.add_patch(body)
        ax.add_patch(tip)
        arts, wheels = [body, tip], []
        for wh in robot["wheels"]:
            w, a = make_wheel(ax, body_tf, wh)
            wheels.append(w)
            arts += a

        bars, bar_arts = [], []
        for x, wh in zip(np.linspace(0, 3, len(robot["wheels"])), robot["wheels"]):
            rect = ax_bar.add_patch(Rectangle((x - 0.35, 0), 0.7, 0, animated=True))
            rpm = ax_bar.text(x, 0, "", ha="center", fontsize=8, animated=True)
            lab = ax_bar.text(x, .02, LABELS[wh["name"]], transform=ax_bar.get_xaxis_transform(),
                              ha="center", va="bottom", fontsize=9, animated=True)
            bars.append((x, rect, rpm))
            bar_arts += [rect, rpm, lab]


        fig.canvas.draw_idle()
        st.update(name=name, robot_arts=arts, wheels=wheels, bars=bars, bar_arts=bar_arts,
                  phases=np.zeros(len(robot["wheels"])))

    def fill(boxes, values):
        for box, value in zip(boxes, values):
            if not box.capturekeystrokes:
                text = f"{value:.10g}"
                if box.text != text:
                    box.text_disp.set_text(text)
                    box.cursor_index = len(text)
                    # A queued full draw after a blit would erase the moving layer.
                    canvas = fig.canvas
                    if canvas.supports_blit and box.ax.get_visible() and hasattr(canvas, "renderer"):
                        box.ax.draw_artist(box.ax.patch)
                        box.ax.draw_artist(box.text_disp)
                        canvas.blit(box.ax.bbox)
                    elif not canvas.supports_blit:
                        canvas.draw_idle()

    def message(text="", error=False):
        status.set(text=text, color="#ae3418" if error else blue)
        fig.canvas.draw_idle()

    guidance = fig.text(.25, .139, "正解模式   输入四轮角速度，再点击「计算并应用」。\n"
                        "轮速不相容时，轨迹采用最小二乘估计。", va="top", fontsize=10)

    def layout_fields():
        direct = st["forward"]
        labels = (["左前 FL", "右前 FR", "左后 RL", "右后 RR"] if direct else
                  ["前进 vx (m/s)", "左移 vy (m/s)", "旋转 ω (rad/s)"])
        for i, (box, lab) in enumerate(zip(fields, field_labels)):
            box.ax.set_visible(i < len(labels))
            box.set_active(i < len(labels))
            lab.set_text(labels[i] + (" (rad/s)" if direct else "") if i < len(labels) else "")
        for key in ("inverse", "forward"):
            btn = buttons[key]
            btn.color = "#c8e7f9" if direct == (key == "forward") else "white"
            btn.ax.set_facecolor(btn.color)
        guidance.set_visible(direct)
        readouts.set_visible(not direct)
        for s in sliders:
            s.set_active(not direct)
            s.ax.set_visible(not direct)
        fill(fields, st["rates"] if direct else st["cmd"])
        message("正解模式 · 输入四轮角速度" if direct else "逆解模式 · 输入车体速度")

    def vector_mode(enabled):
        st["vectors"] = enabled
        buttons["vectors"].label.set_text("切换到速度图" if enabled else "切换到受力图")
        fig.canvas.draw_idle()

    def force_settings(opened):
        st["settings"] = opened
        buttons["forces"].label.set_text("关闭设置" if opened else "设置轮力")
        force_panel.set_visible(opened)
        for i, (lab, box) in enumerate(zip(force_labels, force_boxes)):
            enabled = opened and i < len(st["driven"])
            lab.set_visible(enabled)
            box.ax.set_visible(enabled)
            box.set_active(enabled)
            if enabled:
                key = st["driven"][i]["name"]
                lab.set_text(f"{LABELS[key]} {key}")
        for obj in (buttons["use_force"], buttons["auto_force"]):
            obj.ax.set_visible(opened)
            obj.set_active(opened)
        ax_detail.set_visible(not opened and st["detail"])
        ax_bar.set_visible(not opened and not st["detail"])
        if opened:
            vector_mode(True)
        fig.canvas.draw_idle()

    def drive_forces(values):
        robot = st["model"] if st["name"] == MEC else ROBOTS[st["name"]]
        command, scale = force_command(robot, values, st["geometry"])
        st["cmd"][:] = command
        st["forces"] = values
        st["forward"] = False
        layout_fields()
        vector_mode(True)
        if robot["drive"] == "ackermann" and not command[0] and command[2]:
            message("阿克曼底盘无法原地转向，\n请让左右轮产生非零平均速度。")
        elif not any(command):
            message("轮力为零或相互抵消，车体静止。")
        elif scale > 1 + 1e-9:
            message(f"轮力驱动 · 速度等比缩放至 {100/scale:.2f}%")
        else:
            message("轮力驱动 · 1 N 对应 10 rad/s")

    def apply_forces(auto=False):
        if auto:
            previous = st.get("previous_drive")
            if st["forces"] is not None and previous:
                cancel_drive()
                st["cmd"][:], st["forward"], st["rates"] = previous
                layout_fields()
            vector_mode(True)
            message("已恢复随动示例")
        else:
            try:
                values = tuple(float(box.text) for box in force_boxes[:len(st["driven"])])
                if not all(math.isfinite(v) and abs(v) <= 10000 for v in values):
                    raise ValueError
            except ValueError:
                message("请填入 ±10000 N 以内的有效数值", True)
                return
            previous = st.get("previous_drive")
            if st["forces"] is None:
                previous = (st["cmd"].copy(), st["forward"], st["rates"])
            cancel_drive()
            st["previous_drive"] = previous
            if st["paused"]:
                pause()
            drive_forces(values)

    def change_view(detail):
        st["detail"] = detail
        force_settings(False)
        buttons["detail"].label.set_text("查看柱状图" if detail else "展开计算")
        fig.canvas.draw_idle()

    def cancel_drive():
        if st["forces"] is not None:
            st["forces"] = None
            st.pop("previous_drive", None)
            message("已退出手动轮力驱动")
        st.pop("sync", None)
        st["held"].clear()
        st["keyed"][:] = [False]*3
        st["demo"] = False
        b_demo.label.set_text("自动演示")

    def mode(direct):
        cancel_drive()
        if st["name"] != MEC:
            radio.set_active(2)
        if direct and not st["forward"]:
            _, states = solve(st["model"], *st["cmd"])
            st["rates"] = tuple(om for _, om, _ in states)
        if not direct and st["forward"]:
            values = forward(st["rates"], *st["geometry"])
            if any(abs(x) > m + 1e-10 for x, m in zip(values, MAX_CMD)):
                preset((0., 0., 0.))
                message("超出滑块范围，逆解输入已清零")
                return
            st["cmd"][:] = values
        st["forward"] = direct
        layout_fields()

    def geometry(default=False):
        try:
            values = (R, A, B) if default else tuple(float(box.text) for box in geom)
            if not all(math.isfinite(v) and v > 0 for v in values):
                raise ValueError
            r, a, b = values
            if not (0.001 <= r <= a and .01 <= a <= 10 and WW/2 < b <= 10):
                return message("尺寸需满足 0.001 ≤ R ≤ A，\n0.01 ≤ A ≤ 10，0.02 < B ≤ 10 m", True)
        except ValueError:
            return message("请填写有效的正数尺寸（米）", True)
        fill(geom, values)
        st["geometry"] = values
        st["model"] = mecanum_model(*values)
        if st["name"] == MEC:
            pick(radio.value_selected)
        else:
            radio.set_active(2)
        if st["forces"] is not None:
            drive_forces(st["forces"])
        else:
            message(f"尺寸已应用    A + B = {a+b:g} m")

    def compute():
        direct = st["forward"]
        try:
            values = tuple(float(box.text) for box in fields[:4 if direct else 3])
            if not all(math.isfinite(v) for v in values):
                raise ValueError
        except ValueError:
            return message("请输入有效数字", True)
        if any(abs(v) > m for v, m in zip(values, (10000,)*4 if direct else MAX_CMD)):
            return message("轮速范围 ±10000 rad/s" if direct else
                           "平移范围 ±0.5 m/s\n旋转范围 ±2 rad/s", True)
        cancel_drive()
        if direct:
            st["rates"] = values
            st["cmd"][:] = forward(values, *st["geometry"])
        else:
            st["cmd"][:] = values
        message("已应用输入参数")

    def preset(values):
        cancel_drive()
        st["forward"] = False
        st["cmd"][:] = values
        layout_fields()

    def example(_=None):
        cancel_drive()
        geometry(True)
        preset((.25, .25, 1.))
        reset()
        change_view(True)
        message("实验三 · 已载入示例参数")

    def pause(_=None):
        st["paused"] = not st["paused"]
        buttons["pause"].label.set_text("继续仿真" if st["paused"] else "暂停仿真")
        fig.canvas.draw_idle()

    def on_slider(i, v):
        cancel_drive()
        st["cmd"][i] = v
        fill(fields, st["cmd"])

    def stop(_=None):
        cancel_drive()
        st["cmd"][:] = [0.]*3
        st["rates"] = (0.,)*4
        layout_fields()

    def demo(_=None):
        enabled = not st["demo"]
        preset((0., 0., 0.))
        st.update(demo=enabled, t=0., step=-1)
        b_demo.label.set_text("结束演示" if enabled else "自动演示")
        fig.canvas.draw_idle()

    def reset(_=None):
        st["pose"][:] = [0.0, 0.0, 0.0]
        st["trail"].clear()

    def key_name(event):
        return (event.key or "").split("+")[-1].lower()

    def on_press(event):
        for box in geom + fields + force_boxes:
            if box.capturekeystrokes:
                if key_name(event) in ("enter", "return"):
                    box.stop_typing()
                    if box in force_boxes:
                        apply_forces()
                    elif box in geom:
                        geometry()
                    else:
                        compute()
                return
        k = key_name(event)
        if k == "p":
            pause()
        elif k == "v":
            example()
        elif k in DRIVE_KEYS:
            if st["forward"] or st["forces"] is not None:
                preset((0., 0., 0.))
            if st["demo"]:
                demo()
            st["held"].add(k)
        elif k in (" ", "space"):
            stop()
        elif k == "r":
            reset()
        elif k == "m":
            demo()
        elif k.isdigit() and 1 <= int(k) <= len(ROBOTS):
            radio.set_active(int(k) - 1)

    def on_release(event):
        st["held"].discard(key_name(event))

    buttons["vectors"].on_clicked(lambda _: vector_mode(not st["vectors"]))
    buttons["forces"].on_clicked(lambda _: force_settings(not st["settings"]))
    buttons["use_force"].on_clicked(lambda _: apply_forces())
    buttons["auto_force"].on_clicked(lambda _: apply_forces(True))
    buttons["apply"].on_clicked(lambda _: geometry())
    buttons["default"].on_clicked(lambda _: geometry(True))
    buttons["inverse"].on_clicked(lambda _: mode(False))
    buttons["forward"].on_clicked(lambda _: mode(True))
    buttons["compute"].on_clicked(lambda _: compute())
    buttons["example"].on_clicked(example)
    buttons["pause"].on_clicked(pause)
    buttons["detail"].on_clicked(lambda _: change_view(not st["detail"]))
    for label, *values in BASIC:
        buttons[label].on_clicked(lambda _, v=values: preset(v))
    radio.on_clicked(pick)
    b_stop.on_clicked(stop)
    b_demo.on_clicked(demo)
    b_reset.on_clicked(reset)
    for i, s in enumerate(sliders):
        s.on_changed(lambda v, i=i: on_slider(i, v))
    fig.canvas.mpl_connect("key_press_event", on_press)
    fig.canvas.mpl_connect("key_release_event", on_release)
    pick(radio.value_selected)

    def drive_from_keys():
        push = [0, 0, 0]
        for k in st["held"]:
            i, d = DRIVE_KEYS[k]
            push[i] += d
        for i in range(3):
            if push[i]:
                st["keyed"][i] = True
                target = math.copysign(MAX_CMD[i], push[i])
            elif st["keyed"][i]:
                target = 0.0
            else:
                continue  # this axis belongs to the slider
            step = ACCEL[i] * DT
            st["sync"] = True
            st["cmd"][i] += float(np.clip(target - st["cmd"][i], -step, step))
            if not push[i] and st["cmd"][i] == 0.0:
                st["keyed"][i] = False

    def update(_):
        label = ""
        dt = 0 if st["paused"] else DT
        if st["demo"]:
            st["t"] += dt
            i = int(st["t"] // 3) % len(DEMO)
            label = DEMO[i][0]
            if i != st["step"]:
                st["step"] = i
                st["cmd"][:] = DEMO[i][1:]
        elif not st["paused"]:
            drive_from_keys()
        if st["demo"] or st.pop("sync", False):
            fill(fields, st["cmd"])
        for s, v in zip(sliders, st["cmd"]):
            if not st["forward"] and abs(s.val - v) > 1e-6:
                s.eventson = False
                s.set_val(v)
                s.eventson = True

        if st["name"] == MEC:
            robot = st["model"]
            rates, body, errors = calculate(st["cmd"], st["geometry"], st["model"],
                                            st["rates"] if st["forward"] else None)
            states = [(0., om, 0.) for om in rates]
            if st["forward"]:
                st["cmd"][:] = body
            vx, vy, w = st["cmd"]
            show_results(robot, rates, body, errors)
        else:
            robot = ROBOTS[st["name"]]
            (vx, vy, w), states = solve(robot, *st["cmd"])
            show_results(robot, None, None, None)
        x, y, th = st["pose"]
        vwx, vwy = vx * math.cos(th) - vy * math.sin(th), vx * math.sin(th) + vy * math.cos(th)
        x, y, th = x + vwx * dt, y + vwy * dt, th + w * dt
        st["pose"][:] = [x, y, th]
        if dt or not st["trail"]:
            st["trail"].append((x, y))
        st["phases"] += np.array([om for _, om, _ in states]) * dt

        # the world scrolls past the robot
        limit = st["limit"]
        spacing = GRID * max(1, math.ceil(limit/VIEW))
        lines = np.arange(-limit-spacing, limit+2*spacing, spacing)
        grid.set_segments([[(g, -limit), (g, limit)] for g in lines - x % spacing] +
                          [[(-limit, g), (limit, g)] for g in lines - y % spacing])
        tr = np.array(st["trail"]) - (x, y)
        trail.set_data(tr[:, 0], tr[:, 1])
        body_aff.clear().rotate(th)
        for wart, (h, om, slip), ph in zip(st["wheels"], states, st["phases"]):
            update_wheel(wart, h, ph, om, slip)
        force_view = st["vectors"]
        if force_view:
            draw_forces(states, th, limit)
        vel.set_visible(not force_view and math.hypot(vwx, vwy) > 0.01)
        vel.set_positions((0, 0), (vwx * 0.8, vwy * 0.8))
        name = NAMES[list(ROBOTS).index(st["name"])]
        title.set_text(name + ("  ·  已暂停" if not dt else f"  ·  {label}" if label else ""))
        scale = max(40, math.ceil(max(abs(om) for _, om, _ in states)*1.4/10)*10)
        if ax_bar.get_ylim()[1] != scale:
            ax_bar.set_ylim(-scale, scale)
            ax_bar.set_yticks(np.linspace(-scale, scale, 9))
            fig.canvas.draw_idle()

        for (bx, rect, rpm), (_, om, _) in zip(st["bars"], states):
            rect.set_height(om)
            rect.set_facecolor(color_for(om, "#9e9e9e"))
            rpm.set_position((bx, om + (scale*.04 if om >= 0 else -scale*.04)))
            rpm.set_va("bottom" if om >= 0 else "top")
            rpm.set_text(f"{om * 60 / (2 * math.pi):.0f} rpm")

        note = ""
        if abs(st["cmd"][2] - w) > 1e-3:
            note = "\n(转向受底盘限制)"
        if robot["drive"] != "holo" and abs(st["cmd"][1]) > 1e-3:
            note += "\n(该底盘无法横移)"
        live.set_text(f"车体速度    vx {vx:+.3f}    vy {vy:+.3f} m/s    ω {w:+.3f} rad/s" + note)
        arts = fixed_arts + st["robot_arts"]
        if not st["forward"]:
            arts.extend(slider_arts)
        if force_view:
            arts.extend(force_arts)
        if not st["settings"]:
            arts.extend([details] if st["detail"] else st["bar_arts"])
        return arts

    # Fit the dashboard to the canvas when the window is resized for recording.
    sizes = {item: item.get_fontsize() for item in fig.findobj(Text)}

    def resize(event):
        width, height = fig.get_size_inches()
        factor = min(width/15, height/8.6)
        for item, size in sizes.items():
            item.set_fontsize(max(5, size*factor))

    fig.canvas.mpl_connect("resize_event", resize)
    anim = FuncAnimation(fig, update, interval=int(DT * 1000), blit=True, cache_frame_data=False)
    # Full widget redraws invalidate the previous slider and chart backgrounds.
    if fig.canvas.supports_blit:
        def restore_frame(event):
            # A widget click, typing or resize repaints static artists only. Cache
            # that clean background before restoring the last frame, without
            # advancing the simulation or requesting another canvas draw.
            anim._blit_cache.clear()
            if event.canvas.is_saving():
                return
            for artist in anim._drawn_artists:
                axis = artist.axes
                if axis is None or not axis.get_visible():
                    continue
                if axis not in anim._blit_cache:
                    anim._blit_cache[axis] = (axis._get_view(), event.canvas.copy_from_bbox(axis.bbox))
                axis.draw_artist(artist)

        fig.canvas.mpl_connect("draw_event", restore_frame)
    return dict(fig=fig, anim=anim, update=update, pick=pick, sliders=sliders, radio=radio,
                press=on_press, release=on_release, state=st, buttons=buttons, geom=geom, fields=fields, force_boxes=force_boxes)


if __name__ == "__main__":
    app = build()
    plt.show()

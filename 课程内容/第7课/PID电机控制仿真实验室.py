"""第七课 · 独立桌面版。Python 3.10+，安装 PySide6 后运行本文件。"""

import csv
import math
import sys
from pathlib import Path

from PySide6.QtCore import Qt, QPointF, QRectF, QTimer
from PySide6.QtGui import QColor, QFont, QImage, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QComboBox,
    QPushButton,
    QDoubleSpinBox,
    QCheckBox,
    QSlider,
    QScrollArea,
    QFileDialog,
    QLineEdit,
    QMessageBox,
)

INK, GRAY, GRID = "#ecf5ff", "#a4bcd7", "#233952"
CYAN, BLUE, GOLD, GREEN, PURPLE, RED = (
    "#4ce6ec",
    "#5daaff",
    "#ffb75e",
    "#55dfa5",
    "#c299ff",
    "#ff8592",
)
STYLE = """
QWidget {color:#e5f1ff;background:#091424;font:14px "Microsoft YaHei"}
QScrollArea,QWidget#panel {border:1px solid #233c56;border-radius:10px;background:#102136}
QLabel,QCheckBox,QSlider {background:transparent}
QLabel#heading {font-size:20px;font-weight:bold}
QLabel#section {font-weight:bold;color:#57e2ed;font-size:16px}
QLabel#details {background:#102136;padding:14px;border-radius:9px;color:#bdd4ed}
QPushButton,QComboBox,QLineEdit,QDoubleSpinBox {border:1px solid #34526d;border-radius:6px;background:#152940;padding:6px}
QPushButton:hover {background:#1f4559}
QPushButton:checked,QPushButton#run {color:#061525;background:#50dfeb;font-weight:bold}
QSlider::groove:horizontal {height:5px;background:#253f5d}
QSlider::sub-page:horizontal {background:#3ccdce}
QSlider::handle:horizontal {background:#6cf7ff;width:13px;margin:-5px 0;border-radius:6px}
QScrollBar:vertical {width:9px;background:#101f33}
QScrollBar::handle:vertical {background:#365775;min-height:18px}
"""


def button(text, fn):
    b = QPushButton(text)
    b.clicked.connect(lambda checked=False: fn())
    return b


def label(text, name=""):
    w = QLabel(text)
    w.setObjectName(name)
    w.setWordWrap(True)
    return w


class Plot(QWidget):
    """屏幕和 PNG 使用同一组逻辑坐标。"""

    def __init__(self, lab):
        super().__init__()
        self.lab = lab
        self.setMinimumSize(490, 320)
        self.setMouseTracking(True)

    def paintEvent(self, event):
        painter = QPainter(self)
        try:
            self.plot(painter, self.width(), self.height())
        finally:
            painter.end()

    def plot(self, painter, width, height):
        self.p = painter
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.scale = min(width / 960, height / 540)
        self.dx, self.dy = (width - 960 * self.scale) / 2, (height - 540 * self.scale) / 2
        painter.translate(self.dx, self.dy)
        painter.scale(self.scale, self.scale)
        if not getattr(self, "transparent", False):
            self.rect(0, 0, 960, 540, "#0c1b2e", 10)
        self.lab.draw(self)

    def mousePressEvent(self, event):
        self.lab.pick(
            (event.position().x() - self.dx) / self.scale,
            (event.position().y() - self.dy) / self.scale,
        )

    def rect(self, x, y, w, h, color, radius=0):
        self.p.setPen(Qt.PenStyle.NoPen)
        self.p.setBrush(QColor(color))
        self.p.drawRoundedRect(QRectF(x, y, w, h).normalized(), radius, radius)

    def text(self, x, y, value, color=INK, size=19, bold=False):
        self.p.setPen(QColor(color))
        font = QFont("Microsoft YaHei")
        font.setPixelSize(size)
        font.setBold(bold)
        self.p.setFont(font)
        self.p.drawText(QRectF(x - 500, y - 30, 1000, 60), Qt.AlignmentFlag.AlignCenter, str(value))

    def lines(self, points, color=GRID, width=1, dashed=False):
        pen = QPen(QColor(color), width)
        if dashed:
            pen.setStyle(Qt.PenStyle.DashLine)
        self.p.setBrush(Qt.BrushStyle.NoBrush)
        self.p.setPen(pen)
        self.p.drawPolyline(QPolygonF([QPointF(x, y) for x, y in points]))

    def arrow(self, x, y, u, v, color=CYAN):
        if math.hypot(u - x, v - y) < 1:
            return
        self.lines([(x, y), (u, v)], color, 3)
        a = math.atan2(v - y, u - x)
        for b in [a - 0.55, a + 0.55]:
            self.lines([(u, v), (u - 13 * math.cos(b), v - 13 * math.sin(b))], color, 3)


class Lab(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(self.title)
        self.setStyleSheet(STYLE)
        self.resize(1340, 808)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.root = QVBoxLayout(self)
        bar = QHBoxLayout()
        self.root.addLayout(bar)
        bar.addWidget(label(self.title, "heading"), 1)
        self.export_mode = QComboBox()
        self.export_mode.addItems(["1080p 深色", "4K 深色", "4K 透明"])
        bar.addWidget(self.export_mode)
        for t, fn in [("导出 PNG", self.png), ("导出 CSV", self.csv), ("全屏 / F", self.full)]:
            bar.addWidget(button(t, fn))
        self.nav = QHBoxLayout()
        self.root.addLayout(self.nav)
        for i, name in enumerate(self.pages):
            b = button(f"0{i+1}   {name}", lambda i=i: self.enter(i))
            b.setCheckable(True)
            self.nav.addWidget(b)
        body = QHBoxLayout()
        self.root.addLayout(body, 1)
        self.scroll = QScrollArea()
        self.scroll.setFixedWidth(264)
        self.scroll.setWidgetResizable(True)
        body.addWidget(self.scroll)
        middle = QVBoxLayout()
        body.addLayout(middle, 1)
        self.view = Plot(self)
        middle.addWidget(self.view, 1)
        self.transport = QHBoxLayout()
        middle.addLayout(self.transport)
        self.message = label("", "details")
        self.message.setMinimumHeight(74)
        middle.addWidget(self.message)
        self.stats = label("", "details")
        self.stats.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.stats.setFixedWidth(240)
        self.stats.setTextFormat(Qt.TextFormat.PlainText)
        self.stats.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        body.addWidget(self.stats)
        self.play = button("开始", self.toggle)
        self.play.setObjectName("run")
        self.transport.addWidget(self.play)
        self.rate = QComboBox()
        self.rate.addItems(["0.25×", "0.5×", "1×", "2×", "4×"])
        self.rate.setCurrentIndex(2)
        self.rate.currentIndexChanged.connect(self.adjust_rate)
        self.transport.addWidget(self.rate)
        self.clock = label("")
        self.transport.addWidget(self.clock)
        self.page = 0
        self.spin = {}

    def panel(self):
        for i in range(self.nav.count()):
            self.nav.itemAt(i).widget().setChecked(i == self.page)
        panel = QWidget()
        panel.setObjectName("panel")
        self.side = QVBoxLayout(panel)
        self.side.setSpacing(9)
        old = self.scroll.takeWidget()
        if old:
            old.deleteLater()
        self.scroll.setWidget(panel)
        self.spin.clear()

    def section(self, text):
        self.side.addWidget(label(text, "section"))

    def row(self, *widgets):
        layout = QHBoxLayout()
        for widget in widgets:
            layout.addWidget(widget)
        self.side.addLayout(layout)

    def option(self, text, state, fn):
        w = QCheckBox(text)
        w.setChecked(state)
        w.toggled.connect(fn)
        self.side.addWidget(w)
        return w

    def combo(self, items, selected, fn):
        w = QComboBox()
        w.addItems(items)
        w.setCurrentIndex(selected)
        w.currentIndexChanged.connect(fn)
        self.side.addWidget(w)
        return w

    def slider(self, k, title, value, lo, hi, step, fn):
        s = QDoubleSpinBox()
        s.setDecimals(0 if step >= 1 else 3 if step < 0.01 else 2)
        s.setRange(lo, hi)
        s.setSingleStep(step)
        s.setValue(value)
        s.setKeyboardTracking(False)
        self.spin[k] = s
        self.row(label(title), s)
        r = QSlider(Qt.Orientation.Horizontal)
        r.setRange(0, round((hi - lo) / step))
        r.setValue(round((value - lo) / step))

        def changed(n):
            r.blockSignals(True)
            r.setValue(round((n - lo) / step))
            r.blockSignals(False)
            fn(k, n)

        s.valueChanged.connect(changed)
        r.valueChanged.connect(lambda j: s.setValue(lo + j * step))
        self.side.addWidget(r)

    def full(self):
        show = self.isFullScreen()
        self.scroll.setVisible(show)
        self.stats.setVisible(show)
        self.showNormal() if show else self.showFullScreen()

    def keyPressEvent(self, e):
        if e.key() == Qt.Key.Key_F or (e.key() == Qt.Key.Key_Escape and self.isFullScreen()):
            self.full()
        elif e.key() == Qt.Key.Key_Space:
            self.toggle()
        elif e.key() == Qt.Key.Key_Right:
            self.step()
        else:
            super().keyPressEvent(e)

    def pause(self):
        self.timer.stop()
        self.play.setText(self.start_label)

    def adjust_rate(self):
        if self.timer.isActive():
            self.timer.setInterval(
                max(1, round(self.period() / (2 ** (self.rate.currentIndex() - 2))))
            )

    def toggle(self):
        if self.timer.isActive():
            self.pause()
        elif self.prepare():
            self.play.setText("暂停")
            self.timer.start(max(1, round(self.period() / (2 ** (self.rate.currentIndex() - 2)))))

    def step(self):
        self.pause()
        if self.prepare():
            self.tick()

    def export_image(self, filename):
        ix = self.export_mode.currentIndex()
        size = 3840 if ix else 1920
        im = QImage(size, size * 9 // 16, QImage.Format.Format_ARGB32)
        im.fill(Qt.GlobalColor.transparent)
        self.view.transparent = ix == 2
        p = QPainter(im)
        try:
            self.view.plot(p, im.width(), im.height())
        finally:
            p.end()
            self.view.transparent = False
            self.view.update()
        if not im.save(str(filename), "PNG"):
            raise OSError("图片保存失败")

    def save(self, extension, write):
        self.pause()
        file, _ = QFileDialog.getSaveFileName(
            self,
            "保存文件",
            str(Path.home() / (self.title + "." + extension)),
            extension.upper() + " (*." + extension + ")",
        )
        if file:
            try:
                write(file)
                self.message.setText("已导出 " + file)
            except OSError as error:
                QMessageBox.warning(self, "保存失败", str(error))

    def png(self):
        self.save("png", self.export_image)

    def csv(self):
        self.save("csv", self.export_csv)


BASE = dict(
    mode="PI",
    r=80.0,
    u=50.0,
    kp=2.0,
    ki=5.0,
    kd=0.04,
    dt=100,
    load=20.0,
    anti=True,
    quant=False,
    noise=0.0,
    delay=0,
    filter=0.0,
    motor=100.0,
)
PRESETS = [
    ("固定 50%", "开环", 0, 0, 0),
    ("P 小", "P", 0.8, 0, 0),
    ("P 中", "P", 2, 0, 0),
    ("P 大", "P", 4, 0, 0),
    ("PI", "PI", 2, 5, 0),
    ("PID", "PID", 2, 5, 0.04),
]
PALETTE = [BLUE, GREEN, GOLD, PURPLE, RED, CYAN]
PERIODS = [10, 20, 25, 40, 50, 100, 125, 200, 250, 500]


def preset(j):
    _, mode, p, i, d = PRESETS[j]
    return dict(BASE, mode=mode, kp=p, ki=i, kd=d)


class Model:
    """先采样，再控制，最后更新下一拍轮速。t 按毫秒计。"""

    def __init__(self):
        self.n = self.i = self.d = self.angle = 0.0
        self.prev = None
        self.delay = []

    def sample(self, c, t, load):
        n = self.n
        dt = c["dt"] / 1000
        seed = math.sin((t + 1) * 12.9898) * 43758.5453
        y = n + c["noise"] * (2 * (seed - math.floor(seed)) - 1)
        if c["quant"]:
            y = math.floor(y * 24 * dt + 0.5) / (24 * dt)
        self.delay = (self.delay + [y])[-11:]
        y = self.delay[max(0, len(self.delay) - 1 - int(c["delay"]))]
        e = c["r"] - y
        mode = c["mode"]
        p = c["kp"] * e if mode != "开环" else 0.0
        slope = 0.0 if self.prev is None else (e - self.prev) / dt
        d = ((1 - c["filter"]) * c["kd"] * slope + c["filter"] * self.d) if mode == "PID" else 0.0
        di = c["ki"] * e * dt if "I" in mode else 0.0
        candidate = self.i + di
        total = p + candidate + d
        blocked = c["anti"] and ((total > 100 and di > 0) or (total < 0 and di < 0))
        i = (self.i if blocked else candidate) if "I" in mode else 0.0
        raw = c["u"] if mode == "开环" else p + i + d
        u = min(100.0, max(0.0, raw))
        alpha = 1 - 0.9 ** (dt / 0.05 * 100 / c["motor"])
        nxt = max(0.0, n + alpha * (1.6 * u - n - load))
        row = dict(
            t=t,
            r=c["r"],
            n=n,
            y=y,
            e=e,
            p=p,
            i=i,
            d=d,
            u=u,
            raw=raw,
            load=load,
            angle=self.angle,
            prev=self.prev,
            old_i=self.i,
            blocked=blocked,
            next=nxt,
            cfg=c.copy(),
        )
        self.n, self.i, self.d, self.prev = nxt, i, d, e
        self.angle += math.pi * (n + nxt) * dt / 60
        return row


def run(c, saturation=False):
    model = Model()
    rows = []
    for t in range(0, 12001, c["dt"]):
        cfg = dict(c, r=200 if t < 5000 else 80) if saturation else c
        rows.append(model.sample(cfg, t, c["load"] if not saturation and 5000 <= t < 9000 else 0))
    return rows


def fixed(samples=(60, 65, 70, 80, 80, 90)):
    model = Model()
    rows = []
    for j, n in enumerate(samples):
        model.n = n
        rows.append(
            model.sample(dict(BASE, mode="PID", ki=6, kd=0.1, anti=False), 100 * (j + 1), 0)
        )
    return rows


def metrics(rows):
    r = rows[0]["r"]
    startup = [v for v in rows if v["t"] <= 5000]
    loaded = [v for v in rows if 5000 <= v["t"] <= 9000]

    def cross(q):
        return next((v["t"] for v in startup if r > 0 and v["n"] >= r * q), None)

    def settled(data, end):
        found = None
        if rows[-1]["t"] >= end:
            for v in reversed(data):
                if abs(v["n"] - r) > 0.02 * r + 1e-8:
                    break
                found = v["t"]
        return found

    lo, hi = cross(0.1), cross(0.9)
    peak = max(v["n"] for v in startup)
    stable, recovery = settled(startup, 5000), settled(loaded, 9000)
    before = loaded[0]["n"] if loaded else None
    low = min((v["n"] for v in loaded), default=None)
    return dict(
        before=before,
        low=low,
        drop=before - low if loaded else None,
        rec=None if recovery is None else (recovery - 5000) / 1000,
        rise=None if hi is None else (hi - lo) / 1000,
        peak=peak,
        over=100 * max(0, peak - r) / r if r else None,
        stable=None if stable is None else stable / 1000,
        err=r - before if loaded else None,
        ok=before is not None and abs(before - r) <= 0.02 * r + 1e-8,
    )


def fmt(x):
    return "—" if x is None else f"{x:.2f}"


class PIDLab(Lab):
    title = "PID 电机控制仿真实验室"
    pages = ["认识闭环", "PID 原理", "实时调参", "程序执行", "对比实验", "课后挑战"]
    start_label = "开始"
    topics = [
        ["车轮调速", "反馈回路", "控制与 PWM 周期"],
        [
            "P · 当前误差",
            "I · 面积累积",
            "D · 误差斜率",
            "PID 综合分析",
            "PWM 与限幅",
            "积分饱和",
            "纯 P 与 PI",
        ],
        ["自由调参", "响应指标示意"],
        ["逐行手算", "模型与实车", "模型单步"],
        [],
        ["手算第三拍", "独立调参", "噪声与延迟", "四轮目标"],
    ]
    code = [
        "n = read_speed()",
        "e = target - n",
        "P = Kp × e",
        "I_new = I + Ki × e × dt",
        "D = Kd × (e - prev) / dt",
        "I = accept(I_new)",
        "raw = P + I + D",
        "PWM = clamp(raw, 0, 100)",
        "prev = e",
    ]

    def __init__(self):
        super().__init__()
        self.saved = []
        self.samples = fixed()
        self.sat = [run(dict(BASE, anti=b), True) for b in (False, True)]
        self.bridge = [run(dict(preset(j), load=0))[:51] for j in (2, 4)]
        self.model_rows = run(BASE)
        self.chosen = [2, 4, 5]
        self.loop = False
        self.mouse = None
        for t, fn in [
            ("单步", self.step),
            ("复位", self.reset),
            ("跑完", self.finish),
            ("循环", self.repeat),
        ]:
            self.transport.addWidget(button(t, fn))
        self.enter(0)

    def live(self):
        return (self.page, self.sub) in [(0, 0), (2, 0), (5, 1), (5, 2)]

    def enter(self, page, sub=0):
        self.spin.clear()
        self.page, self.sub = page, sub
        self.loop = self.zoom = False
        self.cfg = dict(BASE)
        if page == 0:
            self.cfg["mode"] = "开环"
        if page == 5 and sub == 1:
            self.cfg.update(mode="P", kp=1.0, ki=0.0)
        if page == 5 and sub == 2:
            self.cfg.update(mode="PID", noise=2.0, delay=1)
        self.flags = dict(speed=True, duty=True, error=False, parts=False, raw=False)
        self.custom = dict(error=20, kp=2.0, prev=15, pwm=42)
        self.reset()
        self.index = {(1, 3): 8, (1, 5): 60, (1, 6): 50, (3, 0): 18}.get((page, sub), 0)
        if page == 4:
            self.compare()
        if page == 0 and not sub:
            for _ in range(55):
                self.advance()
        self.build()
        self.refresh()

    def build(self):
        self.panel()
        a, b = self.page, self.sub
        if self.topics[a]:
            self.section(self.pages[a])
            self.combo(self.topics[a], b, lambda i: self.enter(a, i))
        if self.live():
            if a == 0:
                self.combo(
                    ["手动 PWM", "自动 PI"],
                    int(self.cfg["mode"] == "PI"),
                    lambda i: self.mode(["开环", "PI"][i]),
                )
            else:
                modes = ["开环", "P", "PI", "PID"]
                self.combo(modes, modes.index(self.cfg["mode"]), lambda i: self.mode(modes[i]))
            specs = []
            if a != 5:
                specs.append(("r", "目标 r/min", 0, 160, 1))
            if self.cfg["mode"] == "开环":
                specs.append(("u", "PWM %", 0, 100, 0.5))
            elif a != 0:
                specs.append(("kp", "Kp 比例", 0, 10, 0.1))
                if "I" in self.cfg["mode"]:
                    specs.append(("ki", "Ki 积分", 0, 30, 0.1))
                if self.cfg["mode"] == "PID":
                    specs.append(("kd", "Kd 微分", 0, 1, 0.01))
            if a == 2:
                specs.append(("load", "负载", 0, 80, 1))
            for k, t, x, y, h in specs:
                self.slider(k, t, self.cfg[k], x, y, h, self.change)
            if a == 0:
                self.row(
                    button("模拟上坡", lambda: self.slope(True)),
                    button("恢复平路", lambda: self.slope(False)),
                )
                self.side.addWidget(
                    label("先以 50% 运行。加载后手动调回 80 r/min，再撤载。切换自动 PI 重复一次。")
                )
            elif a == 2:
                self.row(button("保存实验", self.keep), button("放大加载段", self.magnify))
                self.section("曲线与进阶设置")
                for k, t in zip(self.flags, ["轮速", "执行 PWM", "误差", "P、I、D", "限幅前输出"]):
                    self.option(t, self.flags[k], lambda v, k=k: self.curve(k, v))
                self.combo(
                    [f"控制周期  {t} ms" for t in PERIODS],
                    PERIODS.index(self.cfg["dt"]),
                    self.set_period,
                )
                for k, t in [("anti", "条件积分"), ("quant", "编码器量化")]:
                    self.option(t, self.cfg[k], lambda v, k=k: self.change(k, v))
                for k, t, x, y, h in [
                    ("noise", "测速噪声", 0, 10, 0.5),
                    ("delay", "延迟 / 拍", 0, 10, 1),
                    ("filter", "D 滤波", 0, 0.95, 0.05),
                    ("motor", "响应时间 %", 30, 300, 5),
                ]:
                    self.slider(k, t, self.cfg[k], x, y, h, self.change)
            else:
                self.row(button("检查本次挑战", self.score))
                self.side.addWidget(
                    label(
                        "5 s 达标，恢复时间 ≤ 1 s，超调 ≤ 10%。"
                        if b == 1
                        else "5 s 达标，最低轮速 ≥ 72，负载段 PWM 极差 ≤ 25。"
                    )
                )
        if a == 1:
            specs = {
                0: [("error", "误差", -40, 80, 1), ("kp", "Kp", 0, 6, 0.1)],
                2: [("prev", "上一拍误差", 0, 30, 1)],
                4: [("pwm", "计算输出 %", -30, 150, 1)],
            }
            for k, t, x, y, h in specs.get(b, []):
                self.slider(k, t, self.custom[k], x, y, h, self.manual)
            self.side.addWidget(
                label("用单步查看变化，复位从头开始。手算周期 0.1 s，系数 2 / 6 / 0.1。")
            )
            if b == 3:
                self.row(
                    button("高度 P", lambda: self.jump(6)),
                    button("面积 I", lambda: self.jump(7)),
                    button("斜率 D", lambda: self.jump(8)),
                )
                self.row(button("查看本拍 PWM", self.to_pwm))
            if b == 5:
                self.row(button("定位 6.0 s", lambda: self.jump(60)))
        if a == 3 and b != 1:
            for j in range(3):
                self.row(
                    button(
                        f"第 {j+1} 拍" if not b else f"{5+j*.1:.1f} s", lambda j=j: self.jump(j * 9)
                    )
                )
            self.row(button("执行本拍", lambda: self.jump(self.index // 9 * 9 + 8)))
        if a == 4:
            self.section("选择 2～6 组")
            self.checks = []
            for j, name in enumerate([x[0] for x in PRESETS] + [g[0] for g in self.saved]):
                self.checks.append(self.option(name, j in self.chosen, lambda v: None))
            self.row(button("运行对比", self.compare_checked), button("六组基准", self.all))
            self.row(button("放大 5.0～5.5 s", self.magnify))
        if a == 5 and b == 0:
            self.answers = []
            for name in ["误差一", "误差二", "误差三", "P", "I", "D", "PWM %", "CCR"]:
                ed = QLineEdit()
                self.answers.append(ed)
                self.row(label(name), ed)
            self.row(button("检查答案", self.grade))
        if a == 5 and b == 3:
            self.row(button("载入右前轮 23.9 r/min", self.fr))
        self.side.addStretch()

    def reset(self):
        self.pause()
        self.index = 0
        self.loaded = False
        self.mouse = None
        self.marks = []
        if self.page == 1 and self.sub in (0, 2, 4) and self.spin:
            key, value = {0: ("error", 0), 2: ("prev", 10), 4: ("pwm", 0)}[self.sub]
            if key in self.spin:
                self.spin[key].setValue(value)
        self.model = Model()
        self.rows = []
        self.feedback = ""
        if self.live():
            self.advance()
        if self.page != 4 or hasattr(self, "groups"):
            self.refresh()

    def period(self):
        return self.cfg["dt"] if self.live() else 100 if self.page == 1 and self.sub >= 5 else 650

    def limit(self):
        if self.live():
            return math.inf if self.page == 0 else 12000 // self.cfg["dt"]
        return [[0, 4, 4], [8, 5, 10, 17, 12, 120, 50], [0, 3], [26, 4, 26], [0], [0, 0, 0, 0]][
            self.page
        ][self.sub]

    def prepare(self):
        if not self.limit():
            self.message.setText("本页提供独立的练习或对比按钮。")
            return False
        if self.index >= self.limit():
            self.reset()
        self.mouse = None
        return True

    def advance(self):
        if self.live():
            t = self.rows[-1]["t"] + self.cfg["dt"] if self.rows else 0
            load = self.loaded if self.page == 0 else 5000 <= t < 9000
            self.rows.append(self.model.sample(self.cfg, t, self.cfg["load"] if load else 0))
            if self.page == 0 and len(self.rows) > 601:
                self.rows.pop(0)
            self.index = t // self.cfg["dt"]
        else:
            self.index += 1
            if self.page == 1 and self.sub in (0, 2, 4):
                key, start, step = {0: ("error", 0, 5), 2: ("prev", 10, 1), 4: ("pwm", 0, 10)}[
                    self.sub
                ]
                self.custom[key] = start + self.index * step
                self.spin[key].setValue(self.custom[key])

    def tick(self):
        self.advance()
        if self.index >= self.limit():
            if self.loop:
                self.reset()
                self.toggle()
            else:
                self.pause()
        self.refresh()

    def repeat(self):
        self.loop = not self.loop
        self.message.setText("循环播放" + ("已开启" if self.loop else "已关闭"))

    def finish(self):
        if not self.limit():
            return
        self.pause()
        self.mouse = None
        end = self.limit() if self.page else self.index + 50
        while self.index < end:
            self.advance()
        self.refresh()

    def jump(self, i):
        self.pause()
        self.index = i
        self.refresh()

    def manual(self, k, n):
        self.custom[k] = n
        self.refresh()

    def mode(self, mode):
        self.cfg.update(mode=mode, u=50.0)
        self.reset()
        self.build()

    def change(self, k, v):
        self.cfg[k] = v
        if self.index == 0 or self.index >= self.limit():
            self.reset()
        else:
            self.marks.append(self.rows[-1]["t"] + self.cfg["dt"])
        if self.page == 0 and not self.timer.isActive():
            self.toggle()

    def slope(self, on):
        self.loaded = on
        self.marks.append(self.rows[-1]["t"] + 100)
        if not self.timer.isActive():
            self.toggle()

    def set_period(self, i):
        self.cfg["dt"] = PERIODS[i]
        self.reset()

    def curve(self, k, v):
        self.flags[k] = v
        self.refresh()

    def to_pwm(self):
        value = self.samples[self.index // 3]["u"]
        self.enter(1, 4)
        self.spin["pwm"].setValue(value)

    def fr(self):
        self.enter(2)
        self.cfg.update(r=23.9, load=0.0)
        self.reset()
        self.build()

    def keep(self):
        if self.rows[-1]["t"] != 12000:
            self.message.setText("请先跑完 12 s 再保存。")
            return
        name = f"{self.cfg['mode']} #{len(self.saved)+1}" + (" Δ" if self.marks else "")
        self.saved.append((name, self.rows.copy()))
        self.message.setText("已保存 " + name + "，进入对比实验勾选记录。")

    def compare_checked(self):
        chosen = [i for i, b in enumerate(self.checks) if b.isChecked()]
        if not 2 <= len(chosen) <= 6:
            self.message.setText("请勾选 2～6 组。")
            return
        self.chosen = chosen
        self.compare()

    def all(self):
        self.chosen = list(range(6))
        self.compare()
        self.build()

    def compare(self):
        self.groups = [
            (PRESETS[j][0], run(preset(j))) if j < 6 else self.saved[j - 6] for j in self.chosen
        ]
        self.mouse = 5100
        self.refresh()

    def magnify(self):
        self.zoom = not self.zoom
        self.refresh()

    def grade(self):
        for j, (el, expected) in enumerate(zip(self.answers, [25, 15, 5, 10, 27, -10, 27, 270])):
            try:
                if math.isclose(float(el.text()), expected, abs_tol=1e-6):
                    continue
            except ValueError:
                pass
            el.setFocus()
            self.message.setText(
                f"检查第 {j+1} 项。"
                + (
                    ["目标减实测"] * 3
                    + [
                        "第三拍误差乘 Kp",
                        "三拍面积乘 Ki",
                        "相邻差分除以周期再乘 Kd",
                        "三项相加",
                        "(ARR + 1) × 占空比",
                    ]
                )[j]
            )
            return
        self.message.setText("全部正确！第三拍 PWM = 27%，CCR = 270。")

    def score(self):
        if self.marks or self.rows[-1]["t"] != 12000:
            self.message.setText("请复位，保持参数不变跑完 12 s。")
            return
        m = metrics(self.rows)
        u = [v["u"] for v in self.rows[50:91]]
        span = max(u) - min(u)
        good = (
            m["rec"] is not None and m["rec"] <= 1 and m["over"] <= 10
            if self.sub == 1
            else m["low"] >= 72 and span <= 25
        )
        self.message.setText(
            ("挑战成功！" if good and m["ok"] else "继续调整。") + f"加载段 PWM 极差 {span:.2f}"
        )

    def group_data(self):
        if self.page == 4:
            return self.groups
        if self.page == 1 and self.sub in (5, 6):
            data = self.sat if self.sub == 5 else self.bridge
            labels = ["持续积分", "条件积分"] if self.sub == 5 else ["P", "PI"]
            return [(name, rows[: self.index + 1]) for name, rows in zip(labels, data)]
        if self.live():
            return [(self.cfg["mode"], self.rows)]
        if self.page == 3 and self.sub == 2:
            return [("PI", self.model_rows[50:53])]
        if (self.page == 1 and self.sub in (1, 3)) or (self.page == 3 and self.sub == 0):
            return [
                (
                    "给定算例",
                    self.samples[
                        : (
                            3
                            if self.page == 3
                            else (self.index // 3 if self.sub == 3 else self.index) + 1
                        )
                    ],
                )
            ]
        return []

    def csv(self):
        if self.group_data():
            self.save("csv", self.export_csv)
        else:
            self.message.setText("本页为示意图或题目，可导出 PNG。请进入调参或对比实验导出采样。")

    def export_csv(self, file):
        with open(file, "w", encoding="utf-8-sig", newline="") as stream:
            out = csv.writer(stream)
            out.writerow(
                "run_id,source,t_ms,target_rpm,speed_rpm,error,p,i,d,duty_pct,load,measured_rpm,raw_pct,mode,kp,ki,kd,dt_ms,antiwindup,quant,noise,delay_steps,filter,motor_pct".split(
                    ","
                )
            )
            for name, rows in self.group_data():
                for v in rows:
                    c = v["cfg"]
                    out.writerow(
                        [
                            name,
                            "给定算例" if name == "给定算例" else "Python 仿真",
                            *[
                                v[k]
                                for k in (
                                    "t",
                                    "r",
                                    "n",
                                    "e",
                                    "p",
                                    "i",
                                    "d",
                                    "u",
                                    "load",
                                    "y",
                                    "raw",
                                )
                            ],
                            *[c[k] for k in ("mode", "kp", "ki", "kd", "dt")],
                            int(c["anti"]),
                            int(c["quant"]),
                            *[c[k] for k in ("noise", "delay", "filter", "motor")],
                        ]
                    )

    def pick(self, x, y):
        if self.page == 1 and self.sub == 2:
            self.spin["prev"].setValue(round((390 - y) / 9))
        elif self.live() or self.page == 4:
            start, end = self.span()
            self.mouse = (
                None
                if self.mouse is not None
                else round(start + min(1, max(0, (x - 80) / 840)) * (end - start))
            )
            self.refresh()

    def span(self):
        if self.zoom:
            return 5000, 5500
        end = max(12000, self.rows[-1]["t"]) if self.live() else 12000
        return end - 12000, end

    def current(self, rows):
        return rows[-1] if self.mouse is None else min(rows, key=lambda x: abs(x["t"] - self.mouse))

    def refresh(self):
        a, b, j = self.page, self.sub, self.index
        self.clock.setText(
            f"{self.rows[-1]['t']/1000:.2f} s"
            if self.live()
            else f"{j+1} / {self.limit()+1}" if self.limit() else ""
        )
        msg = "单步看变化。全屏展示时按 Esc 返回。"
        if self.live():
            v = self.current(self.rows)
            info = [
                "模型读数",
                f"时间    {v['t']/1000:.2f} s",
                f"目标    {v['r']:.1f} r/min",
                f"实际    {v['n']:.2f} r/min",
                f"误差    {v['e']:+.2f}",
                f"PWM   {v['u']:.2f}%",
                f"负载    {v['load']:.1f}",
            ]
            if a != 0:
                m = metrics(self.rows)
                info += [
                    "",
                    f"测量    {v['y']:.2f}",
                    f"P     {v['p']:.2f}",
                    f"I      {v['i']:.2f}" + ("  暂停积分" if v["blocked"] else ""),
                    f"D     {v['d']:.2f}",
                    f"限幅前   {v['raw']:.2f}%",
                    "",
                    "响应指标",
                    "上升时间   " + fmt(m["rise"]) + " s",
                    "峰值   " + fmt(m["peak"]),
                    "超调   " + fmt(m["over"]) + "%",
                    "调节时间   " + fmt(m["stable"]) + " s",
                    "5 s 偏差   " + fmt(m["err"]),
                    "最低轮速   " + fmt(m["low"]),
                    "恢复时间   "
                    + (
                        fmt(m["rec"]) + " s"
                        if m["rec"] is not None
                        else "未恢复" if v["t"] >= 9000 else "—"
                    ),
                ]
            msg = "点击曲线锁定或解除读数。" + (
                "参数已修改，正式比较前请复位重跑。" if self.marks else "单步按控制周期推进。"
            )
        elif a == 4:
            info = ["当前采样  /  轮速与 PWM", ""]
            lines = ["组别      5 s 轮速     最低轮速      恢复时间"]
            for name, rows in self.groups:
                v = self.current(rows)
                info += [f"{name}   {v['t']/1000:.2f} s", f"{v['n']:.2f} r/min   {v['u']:.2f}%", ""]
                m = metrics(rows)
                lines.append(
                    f"{name}      {m['before']:.2f}    {m['low']:.2f}      "
                    + (fmt(m["rec"]) + " s" if m["rec"] is not None else "未恢复")
                    + ("" if m["ok"] else "   加载前未达标")
                )
            msg = "\n".join(lines)
        else:
            info = [self.topics[a][b], ""]
            if a == 1:
                if b in (1, 3):
                    v = self.samples[j if b == 1 else j // 3]
                    info += [f"误差  {v['e']}", f"P   {v['p']}"]
                    if b == 1 or j % 3 >= 1:
                        info += [f"面积  {v['i']/6:.1f}", f"I    {v['i']:.1f}"]
                    if b == 3 and j % 3 == 2:
                        info += [f"D   {v['d']:.1f}", f"PWM   {v['u']:.1f}%"]
                elif b in (5, 6):
                    for name, rows in self.group_data():
                        v = rows[-1]
                        info += [
                            name,
                            f"t = {v['t']/1000:.1f} s",
                            f"n = {v['n']:.2f}",
                            f"I = {v['i']:.2f}",
                            f"计算值  {v['raw']:.2f}",
                            f"PWM  {v['u']:.2f}%",
                            "",
                        ]
                else:
                    info += ["P 看当前误差", "I 看历史累积", "D 看变化速度"]
            if a == 3 and b != 1:
                v = self.code_row()
                info += [
                    f"旧误差   {fmt(v['prev'])}",
                    f"旧积分   {fmt(v['old_i'])}",
                    "保存误差   " + fmt(v["e"] if j % 9 == 8 else v["prev"]),
                ]
            if a == 5:
                info += (
                    ["Kp = 2", "Ki = 6", "Kd = 0.1", "Δt = 0.1 s", "ARR = 999"]
                    if b == 0
                    else ["向左 0.15 m/s", "半径 0.06 m"]
                )
        self.stats.setText("\n".join(info))
        self.message.setText(msg)
        self.view.update()

    def code_row(self):
        return (self.samples if self.sub == 0 else self.model_rows[50:53])[self.index // 9]

    def chart(self, g, top, height, title, lines, span=None, load=False, band=False):
        start, end = span or self.span()
        series = [(v, k, col, name) for v, k, col, name in lines]
        data = [row[k] for rows, k, _, _ in series for row in rows if start <= row["t"] <= end]
        low, high = min([0] + data), max([1] + data)
        if self.zoom and data:
            low, high = min(data) - 1, max(data) + 1
        y0 = top + 43
        hh = height - 78

        def x(t):
            return 80 + 840 * (t - start) / (end - start)

        def y(v):
            return y0 + hh * (high - v) / (high - low)

        g.text(134, top + 17, title, INK, 17, True)
        left = 900
        for rows, k, col, name in reversed(series):
            g.text(left - 30, top + 17, name, col, 16)
            left -= max(86, len(name) * 14 + 12)
        for j in range(5):
            z = low + (high - low) * j / 4
            g.lines([(80, y(z)), (920, y(z))])
            g.text(39, y(z), f"{z:.1f}", GRAY, 14)
        for j in range(7):
            t = start + (end - start) * j / 6
            g.lines([(x(t), y0), (x(t), y0 + hh)], GRID, 1, True)
            g.text(x(t), y0 + hh + 17, f"{t/1000:.2f}", GRAY, 14)
        if band:
            r = series[0][0][0]["r"]
            if low <= r <= high:
                g.rect(
                    80,
                    y(min(high, r * 1.02)),
                    840,
                    y(max(low, 0.98 * r)) - y(min(high, 1.02 * r)),
                    "#3349dfae",
                )
        for t in ([5000, 9000] if load else []) + self.marks:
            if start <= t <= end:
                g.lines([(x(t), y0), (x(t), y0 + hh)], RED, 1.5, True)
        for rows, k, col, name in series:
            points = [(x(v["t"]), y(v[k])) for v in rows if start <= v["t"] <= end]
            if points:
                g.lines(points, col, 2.6, k == "r")
                u, v = points[-1]
                g.rect(u - 3, v - 3, 6, 6, col, 3)
        if self.mouse is not None and start <= self.mouse <= end:
            g.lines([(x(self.mouse), y0), (x(self.mouse), y0 + hh)], INK, 1.5, True)

    def graphs(self, g):
        a, b = self.page, self.sub
        groups = self.group_data()
        rows = groups[0][1]
        panels = []

        def series(k):
            return [(data, k, PALETTE[j], name) for j, (name, data) in enumerate(groups)]

        if a in (1, 4):
            panels.append(("轮速  r/min", [(rows, "r", GRAY, "目标")] + series("n")))
            if a == 1 and b == 5:
                panels.append(("积分输出", series("i")))
            if a == 1 and b == 6:
                pi = groups[1][1]
                panels.append(
                    (
                        "PI 控制分量",
                        [(pi, "p", GOLD, "P"), (pi, "i", GREEN, "I"), (pi, "u", CYAN, "PWM")],
                    )
                )
            else:
                panels.append(("占空比  %", series("u")))
        else:
            flags = self.flags
            if flags["speed"]:
                lines = [(rows, "r", GRAY, "目标"), (rows, "n", BLUE, "轮速")]
                if self.cfg["noise"] or self.cfg["delay"] or self.cfg["quant"]:
                    lines.append((rows, "y", PURPLE, "测量"))
                panels.append(("轮速  r/min", lines))
            out = []
            if flags["duty"]:
                out.append((rows, "u", CYAN, "PWM"))
            if flags["raw"]:
                out.append((rows, "raw", RED, "限幅前"))
            if out:
                panels.append(("占空比  %", out))
            if flags["error"]:
                panels.append(("误差  r/min", [(rows, "e", GOLD, "e")]))
            if flags["parts"]:
                panels.append(
                    (
                        "分量  百分点",
                        [(rows, "p", GOLD, "P"), (rows, "i", GREEN, "I"), (rows, "d", PURPLE, "D")],
                    )
                )
        if not panels:
            g.text(480, 270, "请勾选曲线")
        for j, (name, lines) in enumerate(panels):
            h = 510 / len(panels)
            self.chart(
                g,
                9 + j * h,
                h,
                name,
                lines,
                (0, 5000) if a == 1 and b == 6 else None,
                a != 1,
                name.startswith("轮速"),
            )
        g.text(480, 528, "模拟时间 / s", GRAY, 14)

    def motor(self, g):
        v = self.current(self.rows)
        g.rect(80, 88, 212, 112, "#527391", 18)
        g.rect(91, 101, 197, 13, "#92b6cf", 5)
        g.rect(91, 165, 197, 22, "#294965", 6)
        g.text(165, 139, "DC    FR", INK, 24, True)
        for r, col in [(111, "#37506a"), (100, "#081424"), (80, "#67849e"), (74, "#102641")]:
            g.rect(332 - r, 141 - r, r * 2, r * 2, col, r)
        for j in range(10):
            a = v["angle"] + math.tau * j / 10
            g.lines(
                [(332, 141), (332 + 78 * math.cos(a), 141 + 78 * math.sin(a))],
                CYAN if j == 0 else GRAY,
                9,
            )
        g.rect(306, 115, 52, 52, "#1a405c", 26)
        g.rect(320, 129, 24, 24, CYAN, 12)
        for j, (k, name, col) in enumerate(
            [
                ("r", "目标 r/min", INK),
                ("n", "实际 r/min", BLUE),
                ("e", "误差 r/min", GOLD),
                ("u", "PWM %", CYAN),
            ]
        ):
            u, z = 592 + j % 2 * 210, 70 + j // 2 * 112
            g.text(u, z, name, GRAY)
            g.text(u, z + 49, fmt(v[k]), col, 33, True)
        self.chart(
            g,
            284,
            246,
            "右前轮  r/min",
            [(self.rows, "r", GRAY, "目标"), (self.rows, "n", BLUE, "实际")],
        )

    def wave(self, g, duty):
        g.text(
            480,
            94,
            f"占空比 {duty:.1f}%       CCR = {10*duty:.0f}       高电平 {duty/100:.2f} ms",
            CYAN,
            25,
            True,
        )
        for j in range(4):
            x = 80 + 200 * j
            y = x + 2 * duty
            if 0 < duty < 100:
                g.lines([(x, 390), (x, 220), (y, 220), (y, 390), (x + 200, 390)], CYAN, 4)
            else:
                z = 220 if duty else 390
                g.lines([(x, z), (x + 200, z)], CYAN, 4)
            g.text(x, 430, f"{j} ms", GRAY)
        g.text(880, 430, "4 ms", GRAY)
        g.text(480, 489, "PWM 周期 1 ms    ·    100 个周期更新一次控制量", INK)

    def principle(self, g):
        b, j = self.sub, self.index
        if b in (5, 6):
            return self.graphs(g)
        if b == 0:
            e, k = self.custom["error"], self.custom["kp"]
            g.text(480, 60, f"P = {k:g} × {e:g} = {k*e:g}", GOLD, 30, True)
            for y, name, v, col in [(138, "误差", e, BLUE), (207, "P", e * k, GOLD)]:
                g.text(80, y, name)
                g.rect(361, y - 12, 190 * v / max(1, abs(e), abs(e * k)), 24, col, 4)
                g.text(760, y, fmt(v), col)
            r = run(dict(preset(2), kp=k, load=0))
            self.chart(
                g,
                265,
                260,
                "纯 P · r/min",
                [(r, "r", GRAY, "目标"), (r, "n", BLUE, "轮速")],
                (0, 3000),
            )
        elif b == 2:
            prev = self.custom["prev"]
            g.text(480, 46, "D = 0.1 × (10 − 上一拍误差) ÷ 0.1", INK, 24)
            for i in range(4):
                g.lines([(100, 390 - 90 * i), (840, 390 - 90 * i)])
                g.text(70, 390 - 90 * i, i * 10, GRAY)
            for n, col in [(11, BLUE), (prev, PURPLE)]:
                g.lines([(200, 390 - 9 * n), (770, 300)], col, 4)
                g.rect(191, 381 - 9 * n, 18, 18, col, 9)
            g.text(480, 459, f"斜率 {(10-prev)*10:+.1f}     D = {10-prev:+.1f}", PURPLE, 26)
            g.text(480, 505, "点击图面调整上一次误差", GRAY, 16)
        elif b == 4:
            self.wave(g, min(100, max(0, self.custom["pwm"])))
            g.text(480, 160, f"计算值 {self.custom['pwm']:.1f}%  →  限幅到 0～100%", GOLD)
        else:
            q = j if b == 1 else j // 3
            phase = 1 if b == 1 else j % 3
            v = self.samples[q]
            g.text(
                480,
                44,
                "当前误差高度  /  历史面积  /  最近斜率" if b == 3 else "积分累积 · 每拍宽 0.1 秒",
                INK,
                24,
            )
            for n in range(-10, 21, 5):
                y = 306 - 9 * n
                g.lines([(91, y), (890, y)], GRAY if n == 0 else GRID)
                g.text(62, y, n, GRAY)
            for i, row in enumerate(self.samples[: q + 1]):
                e = row["e"]
                x, y = 213 + 130 * i, 306 - 9 * e
                if phase >= 1:
                    g.rect(x - 126, 306, 125, -9 * e, "#315b51" if e >= 0 else "#673443")
                    if e:
                        g.text(x - 65, 306 - 4.5 * e, f"{e/10:.1f}")
                if i:
                    g.lines(
                        [(x - 130, 306 - 9 * row["prev"]), (x, y)],
                        PURPLE if phase == 2 and i == q else BLUE,
                        4,
                    )
                g.text(x, 424, f"{(i+1)*.1:.1f} s", GRAY, 16)
                g.rect(x - 5, y - 5, 10, 10, BLUE, 5)
            g.lines([(x, 306), (x, y)], GOLD, 4)
            for i, (k, col) in enumerate(zip("pid", [GOLD, GREEN, PURPLE])):
                if i <= phase:
                    g.text(216 + i * 260, 485, f"{k.upper()} = {v[k]:.1f}", col, 27, True)

    def draw(self, g):
        a, b, j = self.page, self.sub, self.index
        if a == 0 and b == 0:
            self.motor(g)
        elif a == 0 and b == 2:
            self.wave(g, 42)
            g.text(480, 155, f"当前控制时刻  {j*100} ms", GOLD)
        elif a == 1:
            self.principle(g)
        elif self.live() or a == 4:
            self.graphs(g)
        elif a == 2:
            g.text(480, 54, "指标示意 · 目标 80 r/min，目标带 ±2%", INK, 24)
            g.rect(80, 153, 800, 11, "#236350")
            pts = [
                (80, 430),
                (120, 403),
                (256, 185),
                (352, 131),
                (480, 172),
                (610, 165),
                (880, 165),
            ]
            g.lines(pts, BLUE, 4)
            g.lines([(80, 158), (880, 158)], GRAY, 2, True)
            for k in [[1, 2], [3], [6], []][j]:
                x, y = pts[k]
                g.lines([(x, y), (x, 430)], GOLD, 2, True)
                g.text(x, y - 24, f"{round((430-y)/3.4)}", GOLD)
            g.text(
                480,
                485,
                [
                    "上升时间  1.10 − 0.25 = 0.85 s",
                    "峰值 88，超调 10%",
                    "稳态偏差 80 − 78 = +2",
                    "最终未保持在 78.4～81.6 以内",
                ][j],
                CYAN,
                24,
            )
        elif a == 0 or (a == 3 and b == 1):
            for row in range(2 if a == 3 else 1):
                y = 156 + row * 227
                g.text(
                    480,
                    y - 80,
                    "真实机器人 · 编码器反馈" if row else "教学模型 · 单轮速度闭环",
                    INK,
                    23,
                )
                for k, name in enumerate(
                    ["目标轮速", "误差", "PID", "驱动与电机" if row else "电机模型", "测量"]
                ):
                    x = 111 + 184 * k
                    g.rect(x - 72, y - 30, 144, 60, "#136579" if j == k else GRID, 9)
                    g.text(x, y, name)
                    if k != 4:
                        g.arrow(x + 73, y, x + 109, y)
                g.lines([(847, y + 30), (847, y + 85), (295, y + 85)], GREEN, 2)
                g.arrow(295, y + 85, 295, y + 30, GREEN)
            if a == 0:
                g.text(
                    480,
                    370,
                    [
                        "希望车轮保持 80 r/min",
                        "目标 80 减去实测 60",
                        "控制器计算新的 PWM",
                        "电机受负载影响改变转速",
                        "把实测轮速送回比较点",
                    ][j],
                    CYAN,
                    25,
                )
        elif a == 3:
            v = self.code_row()
            g.text(480, 35, f"第 {j//9+1} 拍   ·   {v['t']} ms", CYAN, 22)
            for i, text in enumerate(self.code):
                y = 90 + 44 * i
                if j % 9 == i:
                    g.rect(37, y - 19, 886, 38, "#14475b", 6)
                g.text(74, y, i + 1, GRAY)
                g.text(413, y, text, INK, 19)
                if i <= j % 9:
                    g.text(845, y, fmt(v[("n", "e", "p", "i", "d", "i", "raw", "u", "e")[i]]), CYAN)
            if b == 2 and j % 9 == 8:
                g.text(480, 501, "模型下一拍轮速  " + fmt(v["next"]) + " r/min", GOLD, 23)
        elif b == 0:
            g.text(480, 95, "目标 80 r/min，计算第三拍的输出", INK, 25)
            for k, n in enumerate((55, 65, 75)):
                x = 207 + 270 * k
                g.rect(x - 110, 170, 220, 221, GRID, 12)
                g.text(x, 211, f"{(k+1)*100} ms", GRAY)
                g.text(x, 268, f"{n} r/min", BLUE, 28, True)
                g.text(x, 339, "误差 ？", GOLD)
            g.text(480, 462, "误差 → P、I、D → PWM → CCR", CYAN, 22)
        else:
            g.text(480, 52, "四轮目标   ·   向左横移 0.15 m/s", INK, 25)
            g.rect(305, 133, 350, 287, GRID, 20)
            g.arrow(480, 276, 350, 276)
            for i, name in enumerate(["FL", "FR", "RL", "RR"]):
                x = 275 if i % 2 == 0 else 685
                y = 180 if i < 2 else 374
                d = 1 if i in (1, 2) else -1
                g.rect(x - 28, y - 55, 56, 110, "#385975", 10)
                g.arrow(x, y + 35 * d, x, y - 35 * d, CYAN if d > 0 else GOLD)
                g.text(147 if x < 480 else 813, y, f"{name}  {d*23.9:+.1f}")
            g.text(480, 480, "单位  r/min", GRAY)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = PIDLab()
    window.show()
    sys.exit(app.exec())

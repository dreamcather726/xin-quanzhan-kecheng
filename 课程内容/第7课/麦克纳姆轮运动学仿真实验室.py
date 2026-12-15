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
            self.timer.start()
            self.adjust_rate()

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


WHEELS = ["FL", "FR", "RL", "RR"]
SIGNS = [-1, 1, 1, -1]
TURN = [-1, 1, -1, 1]
CASES = [
    ("静止", 0, 0, 0),
    ("前进", 0.24, 0, 0),
    ("左移", 0, 0.15, 0),
    ("左转", 0, 0, 0.5),
    ("组合", 0.3, 0.12, 0.6),
    ("右移", 0, -0.15, 0),
    ("后退", -0.24, 0, 0),
    ("右转", 0, 0, -0.5),
    ("反向组合", -0.3, -0.12, -0.6),
]
MODES = ["原始目标", "统一缩放", "单轮截断"]
COLORS = [GOLD, CYAN, PURPLE]


def forward(s, k):
    a, b, c, d = s
    return [(a + b + c + d) / 4, (-a + b + c - d) / 4, (-a + b - c + d) / (4 * k)]


def solve(vx, vy, w, r=0.06, L=0.16, W=0.14, S=0.45):
    """按车体前、左、逆时针为正，返回三组轮速与各自的反算速度。"""
    if not all(math.isfinite(v) for v in (vx, vy, w, r, L, W, S)) or min(r, L, W, S) <= 0:
        raise ValueError("参数需有限，尺寸与限幅值必须为正")
    k = L + W
    terms = [[vx, vy * i, k * w * j] for i, j in zip(SIGNS, TURN)]
    raw = [0.0 if abs(v) < 1e-12 else v for v in map(sum, terms)]
    m = max(map(abs, raw))
    scale = S / m if m > S else 1.0
    wheels = [raw, [x * scale for x in raw], [max(-S, min(S, x)) for x in raw]]
    return dict(k=k, terms=terms, scale=scale, wheels=wheels, body=[forward(s, k) for s in wheels])


def trajectory(body, heading=0):
    x, y, t = 0.0, 0.0, heading
    vx, vy, w = body
    points = [(x, y, t)]
    for _ in range(100):
        a = t + w * 0.005
        x += (vx * math.cos(a) - vy * math.sin(a)) * 0.01
        y += (vx * math.sin(a) + vy * math.cos(a)) * 0.01
        t += w * 0.01
        points.append((x, y, t))
    return points


def sign(x):
    return "0" if abs(x) < 1e-9 else "+" if x > 0 else "−"


class MecanumLab(Lab):
    title = "麦克纳姆轮运动学仿真实验室"
    pages = ["轮位辨认", "坐标与单位", "四轮分配", "反算与限幅", "接口核对", "独立实验"]
    start_label = "运行 1 秒"

    def __init__(self):
        super().__init__()
        self.logs = []
        self.locations = []
        for t, fn in [
            ("单步", self.step),
            ("回放", self.replay),
            ("停止", self.stop),
            ("复位", self.reset),
        ]:
            self.transport.addWidget(button(t, fn))
        self.enter(0)

    def enter(self, page):
        self.page = page
        self.cfg = dict(r=0.06, L=0.16, W=0.14, S=0.45)
        self.heading = 0
        self.show_pi = False
        self.follow = self.force = self.roller = self.reveal = False
        self.arrows = self.motion = self.trace = True
        self.focus = self.mode = 1
        self.task = self.stage = 0
        self.mapping = list(range(4))
        self.flip = [1] * 4
        self.choose(4 if page in (3, 4) else 5 if page == 5 else 2)

    def choose(self, j):
        self.action_id = j
        self.cfg.update(zip(("vx", "vy", "w"), CASES[j][1:]))
        self.axes = [True] * 3
        self.reveal = False
        self.guess = ["?"] * 4
        self.feedback = ""
        self.reset()
        self.build()

    def build(self):
        self.panel()
        if self.page != 5:
            self.section("车体指令")
            self.combo(
                [c[0] for c in CASES] + ["自定义"],
                self.action_id,
                lambda j: self.choose(j) if j < len(CASES) else None,
            )
            for k, name, limit in [
                ("vx", "前进 vx · m/s", 0.6),
                ("vy", "左移 vy · m/s", 0.6),
                ("w", "转向 ω · rad/s", 2),
            ]:
                self.slider(k, name, self.cfg[k], -limit, limit, 0.01, self.change)
        if self.page == 0:
            self.row(button("选同型对角轮", lambda: self.select(3 - self.focus)))
            self.option("突出被动滚子", self.roller, lambda b: self.setting("roller", b))
            self.row(button("回看第六课 PI", self.pi))
        if self.page == 1:
            self.row(button("车头朝右 / 朝上", self.rotate))
        if self.page == 2:
            for j, name in enumerate(["前进分量", "侧移分量", "旋转分量"]):
                self.option(name, self.axes[j], lambda b, j=j: self.component(j, b))
            self.predictors()
            self.row(button("揭晓 / 隐藏", self.show_answer))
        if self.page == 3:
            self.section("反算与轨迹对比")
            self.combo(MODES, self.mode, lambda j: self.change_mode(j))
        if self.page == 4:
            self.section("模拟接口")
            self.combo(
                ["输入", "分配", "缩放", "换算", "输出"],
                self.stage,
                lambda j: self.setting("stage", j),
            )
            for j, n in enumerate(WHEELS):
                cb = QComboBox()
                cb.addItems(WHEELS)
                cb.setCurrentIndex(self.mapping[j])
                cb.currentIndexChanged.connect(lambda k, j=j: self.swap(j, k))
                self.row(
                    label(n + " 取自"),
                    cb,
                    button("正向" if self.flip[j] == 1 else "反向", lambda j=j: self.invert(j)),
                )
            self.row(button("恢复映射", lambda: self.enter(4)))
        if self.page == 5:
            self.section("独立练习")
            self.combo(
                ["右移 15 cm", "修正后轮符号", "反向超限", "第八课的三个数"],
                self.task,
                self.set_task,
            )
            if self.task < 2:
                self.predictors()
                if self.task == 1:
                    self.row(button("演示错误 − + − +", lambda: self.verify(True)))
            if self.task == 2:
                self.inputs = []
                for j, n in enumerate(WHEELS):
                    ed = QLineEdit()
                    ed.setPlaceholderText("轮缘 m/s")
                    self.inputs.append(ed)
                    self.row(label(n), ed)
            if self.task != 3:
                self.row(button("检查并演示", self.verify))
            self.row(button("五组基准验算", self.bench))
        self.section("场地与箭头")
        for k, name in [
            ("follow", "跟车看"),
            ("arrows", "轮子方向"),
            ("force", "地面作用"),
            ("motion", "车体速度"),
            ("trace", "预测轨迹"),
        ]:
            self.option(name, getattr(self, k), lambda b, k=k: self.setting(k, b))
        if self.page != 5:
            self.section("几何与限幅")
            for k, n, a, b, step in [
                ("r", "半径 m", 0.02, 0.12, 0.005),
                ("L", "半轴距 m", 0.08, 0.3, 0.01),
                ("W", "半轮距 m", 0.08, 0.3, 0.01),
                ("S", "上限 m/s", 0.1, 0.9, 0.01),
            ]:
                self.slider(k, n, self.cfg[k], a, b, step, self.change)
        self.side.addStretch()

    def predictors(self):
        self.entries = []
        for j, n in enumerate(WHEELS):
            b = QComboBox()
            b.addItems(["?", "+", "0", "−"])
            b.setCurrentText(self.guess[j])
            b.currentTextChanged.connect(lambda t, j=j: self.predict(j, t))
            self.entries.append(b)
            self.row(label(n + " 方向"), b)

    def predict(self, j, t):
        self.guess[j] = t
        self.reveal = False
        self.feedback = ""
        self.reset()

    def set_task(self, j):
        self.task = j
        self.choose([5, 2, 8, 2][j])

    def change_mode(self, j):
        self.mode = j
        self.reset()

    def component(self, j, b):
        self.axes[j] = b
        self.reveal = True
        self.reset()

    def show_answer(self):
        self.reveal = not self.reveal
        self.refresh()

    def change(self, k, v):
        self.cfg[k] = v
        if k in ("vx", "vy", "w"):
            self.action_id = len(CASES)
            box = self.scroll.widget().findChild(QComboBox)
            box.setCurrentIndex(self.action_id)
        self.reset()

    def setting(self, k, v):
        setattr(self, k, v)
        self.refresh()

    def swap(self, j, k):
        i = self.mapping.index(k)
        self.mapping[j], self.mapping[i] = self.mapping[i], self.mapping[j]
        self.reset()
        self.build()

    def invert(self, j):
        self.flip[j] *= -1
        self.reset()
        self.build()

    def rotate(self):
        self.heading = 0 if self.heading else -math.pi / 2
        self.follow = False
        self.reset()
        self.build()

    def select(self, j):
        self.focus = j
        self.refresh()

    def pick(self, x, y):
        for j, (u, v) in enumerate(self.locations):
            if math.hypot(u - x, v - y) < 47:
                self.select(j)
                break

    def reset(self):
        self.pause()
        self.attempt = None
        self.stopped = False
        self.frame = 0
        self.feedback = ""
        self.recalc()

    def recalc(self):
        self.inputs_cfg = dict(self.cfg)
        for k, on in zip(("vx", "vy", "w"), self.axes):
            if not on:
                self.inputs_cfg[k] = 0
        self.model = solve(**self.inputs_cfg)
        s = self.model["wheels"][self.mode]
        self.wheels = self.attempt or [s[i] * v for i, v in zip(self.mapping, self.flip)]
        self.body = forward(self.wheels, self.model["k"])
        self.points = trajectory(self.body, self.heading)
        self.refresh()

    def replay(self):
        self.pause()
        self.stopped = False
        self.frame = 0
        self.refresh()
        self.toggle()

    def stop(self):
        self.pause()
        if self.frame and self.frame < 100 and not self.stopped:
            self.logs.append(self.record())
        self.stopped = True
        self.refresh()

    def period(self):
        return 10

    def hidden(self):
        return (self.page == 2 and not self.reveal) or (
            self.page == 5 and self.task < 3 and self.attempt is None
        )

    def prepare(self):
        if self.hidden():
            self.message.setText("请先完成方向预测并揭晓答案。")
            return False
        if self.frame == 100 or self.stopped:
            self.frame = 0
            self.stopped = False
        return True

    def tick(self):
        self.frame += 1
        if self.frame >= 100:
            self.pause()
            self.logs.append(self.record())
        self.refresh()

    def verify(self, wrong=False):
        try:
            vals = (
                [float(e.text()) for e in self.inputs]
                if self.task == 2
                else [dict(zip(["+", "0", "−"], [0.15, 0, -0.15]))[t] for t in self.guess]
            )
        except (ValueError, KeyError):
            vals = []
        if wrong:
            vals = [-0.15, 0.15, -0.15, 0.15]
        if len(vals) != 4 or not all(math.isfinite(v) and abs(v) <= 0.45 for v in vals):
            self.message.setText("填写完整轮速，范围 ±0.45 m/s。")
            return
        self.attempt = vals
        self.recalc()
        expected = self.model["body"][1]
        target = trajectory(expected)[-1]
        ok = all(
            abs(v - w) <= 0.001 and sign(v) == sign(w)
            for v, w in zip(vals, self.model["wheels"][1])
        )
        ok &= all(abs(v - w) <= 0.001 for v, w in zip(self.body, expected))
        ok &= math.dist(target[:2], self.points[-1][:2]) <= 0.001
        self.feedback = (
            "通过！符号、速度和位移均正确。"
            if ok
            else ("这是原地逆时针旋转，检查 RL 和 RR。" if wrong else "检查四轮符号、比例和单位。")
        )
        self.replay()

    def bench(self):
        self.pause()
        self.logs = []
        out = []
        for title, x, y, w in CASES[:5]:
            cfg = dict(vx=x, vy=y, w=w, r=0.06, L=0.16, W=0.14, S=0.45)
            m = solve(**cfg)
            v = m["body"][1]
            end = trajectory(v)[-1]
            self.logs.append(self.record(cfg, m, m["wheels"][1], v, end, 1000, title))
            out.append(
                f"{title}  "
                + "  ".join(f"{a:+.2f}" for a in m["wheels"][1])
                + f"    × {m['scale']:.2f}"
            )
        self.message.setText(
            "五组标准工况 · FL FR RL RR（m/s）与系数 · 可导出 CSV\n" + "\n".join(out)
        )

    def record(self, cfg=None, m=None, s=None, v=None, end=None, ms=None, name="实验"):
        if cfg is None:
            cfg, m, s, v, end, ms = (
                self.inputs_cfg,
                self.model,
                self.wheels,
                self.body,
                self.points[self.frame],
                10 * self.frame,
            )
        return [
            name,
            "理想仿真",
            ms,
            *[cfg[k] for k in ("r", "L", "W", "S", "vx", "vy", "w")],
            *m["wheels"][0],
            m["scale"],
            *m["wheels"][1],
            *s,
            *[x * 60 / (math.tau * cfg["r"]) for x in s],
            *v,
            *end,
        ]

    def export_csv(self, file):
        with open(file, "w", encoding="utf-8-sig", newline="") as stream:
            output = csv.writer(stream)
            output.writerow(
                "case,source,t_ms,r_m,L_m,W_m,S_m_s,vx,vy,omega,raw_FL,raw_FR,raw_RL,raw_RR,scale,scaled_FL,scaled_FR,scaled_RL,scaled_RR,actual_FL,actual_FR,actual_RL,actual_RR,rpm_FL,rpm_FR,rpm_RL,rpm_RR,est_vx,est_vy,est_w,X_m,Y_m,theta_rad".split(
                    ","
                )
            )
            output.writerows(self.logs or [self.record()])

    def pi(self):
        self.show_pi = not getattr(self, "show_pi", False)
        self.view.update()

    def refresh(self):
        self.clock.setText(f"{self.frame*.01:.2f} s")
        u = self.focus
        m = self.model
        a, b, c, d = self.wheels
        vals = [0] * 4 if self.stopped else self.wheels
        info = ["四轮目标   m/s   ·   r/min", ""]
        for name, v in zip(WHEELS, vals):
            info.append(
                name
                + "   "
                + ("？" if self.hidden() else f"{v:+.3f}    {v*60/(math.tau*self.cfg['r']):+.1f}")
            )
        if not self.hidden():
            info += [
                "",
                f"选中 {WHEELS[u]}  ·  原始分量",
                "  ".join(f"{v:+.3f}" for v in m["terms"][u]),
                f"合计  {m['wheels'][0][u]:+.3f} m/s",
                f"统一系数  {m['scale']:.3f}",
                "",
                "前后轮速度和不等 · 估计" if abs(a + b - c - d) > 1e-7 else "正运动学反算",
            ]
            info += [
                f"{k}   {v:+.4f} {unit}"
                for k, v, unit in zip(["vx", "vy", "ω"], self.body, ["m/s", "m/s", "rad/s"])
            ]
        if self.page == 3:
            info += ["", "三组轮速 / m/s"]
            for name, wheels in zip(MODES, m["wheels"]):
                info.extend([name, " ".join(f"{x:.2f}" for x in wheels)])
        if self.stopped:
            info = (
                ["停止 · 当前指令为零", ""]
                + [f"{n}   0.000 m/s" for n in WHEELS]
                + ["", "点击回放可复现原动作"]
            )
        self.stats.setText("\n".join(info))
        msg = [
            f"点击场地轮子。{WHEELS[u]} 与 {WHEELS[3-u]} 同型。轮毂主动转动，斜滚子被动滚动。",
            f"车头为 +x，左为 +y。周长 {math.tau*self.cfg['r']:.3f} m，转速 = 60 × 轮缘速度 ÷ 周长。",
            "依次选符号，再揭晓。"
            + (
                "  ".join(
                    n + sign(v) + (" ✓" if sign(v) == g else "")
                    for n, v, g in zip(WHEELS, self.wheels, self.guess)
                )
                if self.reveal
                else ""
            ),
            "\n".join(
                n + "    " + "   ".join(f"{v:+.4f}" for v in row) + "   (m/s, m/s, rad/s)"
                for n, row in zip(MODES, m["body"])
            ),
            [
                "输入三个车体速度",
                "按公式顺序分配四个轮速",
                "统一缩放，保留比例",
                "按半径换算转速",
                "交换通道、模拟反向后对照运动",
            ][self.stage]
            + "   ·   "
            + "  ".join(
                f"{n}←{v:+d}×{WHEELS[j]}" for n, v, j in zip(WHEELS, self.flip, self.mapping)
            ),
            self.feedback
            or [
                "右移 15 cm，请填写每只轮子的方向。",
                "先观察错误动作，再把符号改成左移。",
                "输入 −0.30、−0.12、−0.60，请填缩放后的四个目标。",
                "左移 0.15 m/s → 0、150、0，单位 mm/s、mm/s、mrad/s。",
            ][self.task],
        ][self.page]
        self.message.setText("停止 · 零指令，保留原轨迹。" if self.stopped else msg)
        self.view.update()

    def draw(self, g):
        pos = self.points[self.frame]
        x, y, t = pos
        h = t if self.follow else 0
        ox, oy = (x, y) if self.follow else (0, 0)
        radius = max(self.cfg["W"], self.cfg["L"])
        scale = min(
            530,
            192
            / (
                radius
                + 0.09
                + max(math.hypot(*self.body[:2]), math.hypot(self.cfg["vx"], self.cfg["vy"]))
            ),
        )

        def screen(point):
            a, b = point[:2]
            return (
                480 - scale * ((b - oy) * math.cos(h) - (a - ox) * math.sin(h)),
                248 - scale * ((a - ox) * math.cos(h) + (b - oy) * math.sin(h)),
            )

        g.text(
            480,
            29,
            f"X  {100*x:+.1f} cm         Y  {100*y:+.1f} cm         航向  {math.degrees(t):+.1f}°",
            CYAN,
            21,
            True,
        )
        g.p.save()
        g.p.setClipRect(QRectF(0, 56, 960, 380))
        for j in range(-32, 33):
            k = j / 10
            g.lines([screen((k, -4)), screen((k, 4))], GRID)
            g.lines([screen((-4, k)), screen((4, k))], GRID)
        if self.trace and not (self.page == 5 and self.hidden()):
            paths = (
                [trajectory(v, self.heading) for v in self.model["body"]]
                if self.page == 3
                else [self.points]
            )
            for pts, col in zip(paths, COLORS if self.page == 3 else [BLUE]):
                g.lines(list(map(screen, pts)), col, 3, True)
            g.lines(list(map(screen, self.points[: self.frame + 1])), GREEN, 4)
        cx, cy = screen(pos)
        g.p.save()
        g.p.translate(cx, cy)
        g.p.rotate(math.degrees(h - t))
        w, l = self.cfg["W"] * scale, self.cfg["L"] * scale
        g.rect(-w, -l, w * 2, l * 2, "#30506e", 12)
        g.rect(-w * 0.8, -l * 0.87, w * 1.6, l * 1.74, "#122439", 8)
        g.arrow(0, 0, 0, -l - 27, INK)
        g.text(0, -l - 41, "+x", INK, 15)
        if self.page == 1:
            g.arrow(0, 0, -w - 48, 0, GOLD)
            g.text(-w - 64, 0, "+y", GOLD)
        self.locations = []
        for j, v in enumerate(self.wheels):
            u, z = TURN[j] * w, (-1 if j < 2 else 1) * l
            self.locations.append(
                (
                    cx + u * math.cos(h - t) - z * math.sin(h - t),
                    cy + z * math.cos(h - t) + u * math.sin(h - t),
                )
            )
            g.p.save()
            g.p.translate(u, z)
            sz = min(1.3, scale / 400)
            g.p.scale(sz, sz)
            g.rect(-20, -35, 40, 70, CYAN if j == self.focus else GRID, 9)
            g.rect(-17, -32, 34, 64, "#061629", 8)
            d = 0 if self.hidden() or self.stopped or abs(v) < 1e-9 else math.copysign(1, v)
            for i in range(6):
                yy = (i * 10 - self.frame * 0.11 * v / self.cfg["r"]) % 60 - 25
                g.lines(
                    [(-12, yy + 10 * SIGNS[j]), (12, yy - 10 * SIGNS[j])],
                    GOLD if self.roller else GRAY,
                    6,
                )
            if d and self.arrows:
                g.arrow(30 * TURN[j], 22 * d, 30 * TURN[j], -31 * d, CYAN if d > 0 else GOLD)
            if d and self.force:
                g.arrow(0, 0, -42 * d * SIGNS[j], -42 * d, GREEN)
            g.p.restore()
        if self.motion and not self.hidden() and not self.stopped:
            vx, vy, omega = self.body
            m = math.hypot(vx, vy)
            if m > 1e-8:
                g.arrow(0, 0, -135 * vy / m, -135 * vx / m)
            if abs(omega) > 1e-9:
                arc = [
                    (39 * math.cos(i / 10), -math.copysign(1, omega) * 39 * math.sin(i / 10))
                    for i in range(40)
                ]
                g.lines(arc, PURPLE, 3)
                g.arrow(*arc[-4], *arc[-1], PURPLE)
        g.p.restore()
        for j, (u, v) in enumerate(self.locations):
            length = math.hypot(u - cx, v - cy)
            tx = u + 60 * (u - cx) / length
            ty = min(420, max(73, v + 56 * (v - cy) / length))
            g.rect(tx - 38, ty - 14, 76, 28, "#0b1826", 6)
            g.text(
                tx,
                ty,
                WHEELS[j]
                + " "
                + ("?" if self.hidden() else "0" if self.stopped else sign(self.wheels[j])),
                CYAN if j == self.focus else INK,
                17,
            )
        g.lines([(24, 417), (24 + scale * 0.1, 417)], GRAY, 3)
        g.text(53, 399, "10 cm", GRAY, 15)
        g.p.restore()
        if self.page == 3 and self.trace:
            g.rect(22, 74, 220, 192, "#10243b", 9)
            g.text(132, 95, "1 秒轨迹对照", INK, 17)
            xs = [-v[1] for pts in paths for v in pts]
            ys = [-v[0] for pts in paths for v in pts]
            left, top = min(xs), min(ys)
            k = 130 / max(0.01, max(xs) - left, max(ys) - top)
            for i, (pts, col) in enumerate(zip(paths, COLORS)):
                curve = [(66 + (-b - left) * k, 116 + (-a - top) * k) for a, b, _ in pts]
                g.lines(curve, col, 2.5, i == 2)
                x1, y1 = curve[-1]
                g.rect(x1 - 4, y1 - 4, 8, 8, col, 4)
            g.text(132, 281, "原始 / 统一 / 截断", GRAY, 15)
            for i, col in enumerate(COLORS):
                g.rect(54 + 55 * i, 295, 40, 4, col)
        limit = self.cfg["S"]
        peak = max(limit, *map(abs, self.wheels))
        for j, (name, s) in enumerate(zip(WHEELS, self.wheels)):
            center = 123 + j * 238
            g.text(
                center,
                465,
                name + "  " + ("?" if self.hidden() else f"{0 if self.stopped else s:+.3f} m/s"),
                INK,
                17,
            )
            g.rect(center - 100, 495, 200, 8, GRID, 4)
            if not self.hidden() and not self.stopped:
                g.rect(center, 495, s / peak * 100, 8, CYAN if s >= 0 else GOLD, 3)
            for d in (-1, 1):
                g.rect(center + d * 100 * limit / peak, 492, 2, 14, RED)
        if self.page == 0 and getattr(self, "show_pi", False):
            g.rect(24, 61, 400, 139, "#0f2539", 8)
            g.text(224, 82, "第六课 PI · 目标 80 r/min · 12 s", GRAY, 16)
            pts, n, i = [], 0.0, 0.0
            for j in range(121):
                pts.append((40 + 3 * j, 186 - n))
                e = 80 - n
                if not (2.5 * e + i > 100 and e > 0 or 2.5 * e + i < 0 and e < 0):
                    i += e * 0.5
                n += 0.19 * (1.6 * min(100, max(0, 2 * e + i)) - n - (20 if 50 <= j < 90 else 0))
            g.lines(pts, BLUE, 2)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MecanumLab()
    window.show()
    sys.exit(app.exec())

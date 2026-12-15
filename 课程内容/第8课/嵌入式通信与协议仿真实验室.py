"""第八课离线通信实验室。桌面组帧工具需要 PySide6，独立解析和自测仅依赖标准库。"""

import argparse
import struct
import sys
from pathlib import Path

COMMANDS = {
    0: "停止",
    1: "前进",
    2: "后退",
    3: "左移",
    4: "右移",
    5: "灯光",
    6: "蜂鸣器",
    129: "轮速反馈",
    130: "电量反馈",
}
TYPES = {1: "运动", 2: "停止", 3: "心跳", 4: "允许"}


def checksum(data, mode):
    if mode == "SUM8":
        return bytes([sum(data) & 255])
    crc = 0xFFFF if mode == "CRC16" else 0
    for b in data:
        crc ^= b
        if mode == "CRC16":
            for _ in range(8):
                crc = (crc >> 1) ^ (0xA001 if crc & 1 else 0)
    return crc.to_bytes(2 if mode == "CRC16" else 1, "little")


def decode(body, tcp):
    cmd, data = body[0], body[1:]
    if tcp:
        if cmd not in TYPES or len(data) != (7 if cmd == 1 else 1):
            raise ValueError("类型或长度不符")
        info = f"SEQ {data[0]} · {TYPES[cmd]}"
        if cmd == 1:
            x, y, w = struct.unpack("<hhh", data[1:])
            if abs(x) > 600 or abs(y) > 600 or abs(w) > 2000:
                raise ValueError("速度超过教学范围")
            info += f" · vx {x} mm/s · vy {y} mm/s · ω {w} mrad/s"
        return info
    if cmd not in COMMANDS:
        raise ValueError(f"课堂命令表未定义 {cmd:02X}")
    if len(data) != 1 or data[0] > {0: 0, 5: 1, 6: 1, 130: 100}.get(cmd, 255):
        raise ValueError("字段长度或范围不符")
    unit = "%" if cmd == 130 else " r/min" if cmd in (1, 2, 3, 4, 129) else ""
    return f"{COMMANDS[cmd]} {data[0]}{unit}"


def inspect_frames(raw, tcp=False, mode="SUM8", header=b"\xaa\x55"):
    """从粘贴的完整字节流中检查课堂帧结构，保留未收齐的尾部提示。"""
    if tcp:
        mode, header = "CRC16", b"\xaa\x55"
    checksum_size = 2 if mode == "CRC16" else 1
    offset = 0
    while offset < len(raw):
        start = raw.find(header, offset)
        if start < 0:
            yield "等待帧头第二字节" if raw.endswith(header[:1]) else "未找到帧头"
            return
        if start > offset:
            yield f"跳过 {start-offset} 字节"
        offset = start + 1
        if len(raw) - start < 3:
            yield "等待长度"
            return
        length = raw[start + 2]
        if not (2 if tcp else 1) <= length <= (34 if tcp else 33):
            yield f"+{start} 拒绝 · LEN {length} 越界"
            continue
        end = start + 3 + length
        if end + checksum_size > len(raw):
            yield f"+{start} 等待 {end+checksum_size-len(raw)} 字节"
            return
        crc = checksum(raw[start + 2 : end], mode)
        if crc != raw[end : end + checksum_size]:
            yield f"+{start} 拒绝 · {mode} 应为 {crc.hex(' ').upper()}"
            continue
        offset = end + checksum_size
        try:
            yield f"+{start} {mode} 通过 · {decode(raw[start+3:end],tcp)}"
        except ValueError as error:
            yield f"+{start} 拒绝 · {error}"


def self_test():
    cases = [
        ("AA5502013C3F", False, "前进 60 r/min"),
        ("AA5502033C41", False, "左移 60 r/min"),
        ("AA550201", False, "等待 2 字节"),
        ("AA5502013D3FAA5502050108AA5502000002", False, "拒绝|灯光 1|停止 0"),
        ("AA5502813CBFAA5502823CC0", False, "轮速反馈 60|电量反馈 60%"),
        ("AA55028265E9", False, "范围不符"),
        ("AA5508012AF0000000000033CE", True, "SEQ 42 · 运动 · vx 240"),
        ("AA5508012AF1000000000033CEAA5502022B917F", True, "拒绝|SEQ 43 · 停止"),
    ]
    for data, tcp, expected in cases:
        result = "\n".join(inspect_frames(bytes.fromhex(data), tcp))
        if not all(token in result for token in expected.split("|")):
            raise AssertionError((data, result))
    print(f"{len(cases)} 组报文自测通过")


def desktop():
    from PySide6.QtCore import QUrl
    from PySide6.QtGui import QDesktopServices
    from PySide6.QtWidgets import (
        QApplication,
        QWidget,
        QLabel,
        QComboBox,
        QSpinBox,
        QPushButton,
        QVBoxLayout,
        QHBoxLayout,
        QPlainTextEdit,
        QMessageBox,
    )

    app = QApplication.instance() or QApplication(sys.argv[:1])
    window = QWidget()
    window.resize(940, 700)
    window.setWindowTitle("第八课 · 嵌入式通信与协议仿真实验室")
    window.setStyleSheet("""
    QWidget{background:#091524;color:#ecf6ff;font:15px "Microsoft YaHei UI"}
    QPushButton,QSpinBox,QComboBox,QPlainTextEdit{padding:9px;border:1px solid #31516d;border-radius:6px;background:#12263c}
    QPushButton:hover{background:#215a78}
    QLabel#title{font-size:22px;font-weight:bold}
    QLabel#highlight,QPushButton#emphasis{color:#59e4ed;font-weight:bold}
    QLabel#highlight{font-size:17px}
    QPlainTextEdit{font:16px "Consolas","Microsoft YaHei UI"}
    """)
    layout = QVBoxLayout(window)
    layout.setContentsMargins(22, 22, 22, 22)
    layout.setSpacing(12)

    def row(*items):
        group = QHBoxLayout()
        for item in items:
            group.addWidget(item)
        layout.addLayout(group)

    def button(text, action, active=False):
        item = QPushButton(text)
        if active:
            item.setObjectName("emphasis")
        item.clicked.connect(action)
        return item

    def launch():
        page = Path(__file__).resolve().with_suffix(".html")
        if not page.is_file() or not QDesktopServices.openUrl(QUrl.fromLocalFile(str(page))):
            QMessageBox.information(window, "离线实验室", "请直接打开同名 HTML。")

    title = QLabel("M02 / 08    串口组帧与报文复核")
    title.setObjectName("title")
    row(title, button("打开完整 HTML 实验室 ↗", launch))
    layout.addWidget(
        QLabel("同样输入 60，为什么有时收到一个字节，有时收到两个？先改数值，比较下方两种传法。")
    )
    value = QSpinBox()
    value.setRange(0, 255)
    value.setValue(60)
    choice = QComboBox()
    for key, name in COMMANDS.items():
        choice.addItem(f"{key:02X}   {name}", key)
    choice.setCurrentIndex(1)
    method = QComboBox()
    method.addItems(["SUM8", "XOR", "CRC16"])
    row(QLabel("数据 · 十进制"), value, QLabel("命令"), choice, QLabel("校验"), method)
    encoding = QLabel()
    preview = QLabel()
    preview.setObjectName("highlight")
    layout.addWidget(encoding)
    layout.addWidget(preview)
    layout.addWidget(
        QLabel(
            "接收缓冲 · HEX      试一试分段接收、连发两帧、损坏后紧跟正常帧，观察接收端如何判断。"
        )
    )
    raw = QPlainTextEdit()
    raw.setMaximumHeight(110)
    layout.addWidget(raw)
    result = QPlainTextEdit()
    result.setReadOnly(True)
    protocol = QComboBox()
    protocol.addItems(["UART 课堂命令", "TCP 进阶三轴 · CRC16"])

    def verify():
        try:
            data = bytes.fromhex(raw.toPlainText())
            if len(data) > 4096:
                raise ValueError
        except ValueError:
            result.setPlainText("请检查 HEX，每个字节需两位，最多 4096 字节。")
            return
        if not data:
            result.setPlainText("等待帧头 AA 55")
            return
        lines = inspect_frames(data, protocol.currentIndex() == 1, method.currentText())
        result.setPlainText("\n".join(lines))

    def frame():
        body = bytes((2, choice.currentData(), value.value()))
        return b"\xaa\x55" + body + checksum(body, method.currentText())

    def show_packet():
        v = value.value()
        encoding.setText(
            f"二进制  {v:08b}      HEX  {v:02X}      文本 “{v}”  →  {str(v).encode().hex(' ').upper()}      文本占 {len(str(v))} 字节"
        )
        preview.setText(
            "课堂帧    " + frame().hex(" ").upper() + "      LEN = 02    命令和数据各占一字节"
        )
        protocol.setCurrentIndex(0)
        raw.setPlainText(frame().hex(" ").upper())

    def select_command():
        key = choice.currentData()
        value.setRange(0, {0: 0, 5: 1, 6: 1, 130: 100}.get(key, 255))
        value.setValue(0 if key == 0 else 1 if key in (5, 6) else 60)
        show_packet()

    def example(kind):
        data = frame()
        if kind == "tcp":
            protocol.setCurrentIndex(1)
            data = bytes.fromhex("AA 55 08 01 2A F0 00 00 00 00 00 33 CE")
        else:
            protocol.setCurrentIndex(0)
            if kind == "partial":
                data = data[:4]
            if kind == "pair":
                data = data + data
            if kind == "bad":
                data = data[:4] + bytes([data[4] ^ 1]) + data[5:] + data
            if kind == "next":
                try:
                    old = bytes.fromhex(raw.toPlainText())
                except ValueError:
                    old = b""
                data = data[: len(old) + 1] if data.startswith(old) and old != data else data[:1]
        raw.setPlainText(data.hex(" ").upper())

    row(
        button("完整帧", show_packet, True),
        button("先收 4 字节", lambda: example("partial")),
        button("再收 1 字节", lambda: example("next")),
        button("连发两帧", lambda: example("pair")),
        button("损坏 + 正常", lambda: example("bad")),
        button("进阶样例", lambda: example("tcp")),
    )
    row(
        QLabel("解析规则"),
        protocol,
        button("清空缓冲", raw.clear),
        button("复制 HEX", lambda: app.clipboard().setText(raw.toPlainText())),
    )
    layout.addWidget(result)
    layout.addWidget(
        QLabel("离线复核只检查帧结构和字段。请在 HTML 实验室中观察方向、许可、超时和执行反馈。")
    )
    raw.textChanged.connect(verify)
    protocol.currentIndexChanged.connect(verify)
    choice.currentIndexChanged.connect(select_command)
    value.valueChanged.connect(show_packet)
    method.currentIndexChanged.connect(show_packet)
    show_packet()
    return app, window


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--hex", help="独立复核课堂 HEX 字节流")
    group.add_argument("--self-test", action="store_true", help="执行内置报文测试")
    parser.add_argument("--tcp", action="store_true", help="使用三轴 TCP 预设")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    elif args.hex is not None:
        try:
            raw = bytes.fromhex(args.hex)
        except ValueError:
            parser.error("HEX 每个字节需要两位十六进制数字")
        if not raw:
            parser.error("需要至少一个字节")
        print(*inspect_frames(raw, args.tcp), sep="\n")
    else:
        try:
            app, window = desktop()
        except ImportError as error:
            raise SystemExit(
                "桌面版依赖 PySide6，请运行 python -m pip install PySide6 或直接打开 HTML。"
            ) from error
        window.show()
        sys.exit(app.exec())


if __name__ == "__main__":
    main()

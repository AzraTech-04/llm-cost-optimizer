"""Generate a branded report preview PNG without external image libraries."""

import struct
import zlib
from decimal import Decimal

WIDTH = 1200
HEIGHT = 630
FONT: dict[str, tuple[str, ...]] = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "10010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "10000", "11110", "00001", "00001", "11110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00100", "01000", "10110", "00110", "00000"),
    ",": ("00000", "00000", "00000", "00000", "00110", "00100", "01000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00110", "00110"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}


class _Canvas:
    def __init__(self) -> None:
        self.pixels = bytearray(WIDTH * HEIGHT * 3)
        self.rectangle(0, 0, WIDTH, HEIGHT, (16, 43, 51))

    def rectangle(
        self, x: int, y: int, width: int, height: int, color: tuple[int, int, int]
    ) -> None:
        row = bytes(color) * width
        for row_index in range(max(0, y), min(HEIGHT, y + height)):
            start = (row_index * WIDTH + max(0, x)) * 3
            end = start + len(row)
            self.pixels[start:end] = row[: end - start]

    def glyph(self, x: int, y: int, scale: int, color: tuple[int, int, int]) -> None:
        index = (y * WIDTH + x) * 3
        self.pixels[index : index + 3] = bytes(color)

    def text(self, value: str, x: int, y: int, scale: int, color: tuple[int, int, int]) -> None:
        cursor = x
        for character in value.upper():
            glyph = FONT.get(character, FONT[" "])
            for row_index, row in enumerate(glyph):
                for column_index, bit in enumerate(row):
                    if bit != "1":
                        continue
                    for offset_y in range(scale):
                        for offset_x in range(scale):
                            self.glyph(
                                cursor + column_index * scale + offset_x,
                                y + row_index * scale + offset_y,
                                scale,
                                color,
                            )
            cursor += 6 * scale

    def png(self) -> bytes:
        scanlines = bytearray()
        stride = WIDTH * 3
        for row in range(HEIGHT):
            scanlines.append(0)
            start = row * stride
            scanlines.extend(self.pixels[start : start + stride])
        header = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
        return (
            b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", header)
            + _chunk(b"IDAT", zlib.compress(bytes(scanlines), level=9))
            + _chunk(b"IEND", b"")
        )


def _chunk(kind: bytes, payload: bytes) -> bytes:
    return (
        struct.pack(">I", len(payload))
        + kind
        + payload
        + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
    )


def generate_report_og_png(monthly_savings: Decimal, savings_percent: Decimal) -> bytes:
    """Return a 1200x630 PNG showing only TokenWise branding and report savings."""
    canvas = _Canvas()
    canvas.rectangle(0, 0, WIDTH, 14, (24, 166, 106))
    canvas.rectangle(820, 14, 380, HEIGHT - 14, (11, 32, 39))
    canvas.rectangle(816, 110, 7, 400, (24, 166, 106))
    canvas.rectangle(80, 80, 8, 58, (24, 166, 106))
    canvas.text("TOKENWISE", 112, 82, 5, (255, 255, 255))
    canvas.text("LLM COST REPORT", 112, 205, 4, (184, 204, 198))
    canvas.text("POTENTIAL MONTHLY SAVINGS", 112, 285, 3, (64, 210, 146))
    canvas.text(f"${monthly_savings:,.2f}", 112, 350, 7, (255, 255, 255))
    canvas.text("USD PER MONTH", 114, 440, 3, (184, 204, 198))
    canvas.text("SAVINGS RATE", 874, 205, 3, (184, 204, 198))
    canvas.rectangle(866, 270, 270, 140, (24, 166, 106))
    percent = f"{savings_percent:.1f}%"
    scale = 6 if len(percent) <= 6 else 4
    text_width = len(percent) * 6 * scale - scale
    canvas.text(percent, 866 + max(8, (270 - text_width) // 2), 318, scale, (255, 255, 255))
    canvas.text("TOKENWISE REPORT", 866, 470, 2, (184, 204, 198))
    canvas.rectangle(80, 530, 1056, 1, (48, 79, 84))
    canvas.text("SPEND LESS ON LLMS. BUILD MORE.", 80, 555, 2, (184, 204, 198))
    return canvas.png()

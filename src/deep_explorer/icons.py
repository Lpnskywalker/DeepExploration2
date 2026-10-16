from __future__ import annotations

import tkinter as tk

from PIL import Image, ImageDraw, ImageTk

from .theme import COLORS


class IconLibrary:
    """Original, resolution-independent toolbar icons with a DCC-style weight."""

    def __init__(self, master: tk.Misc, size: int = 18) -> None:
        self.master = master
        self.size = size
        self._images: dict[tuple[str, str], ImageTk.PhotoImage] = {}

    def get(self, name: str, color: str | None = None) -> ImageTk.PhotoImage:
        tint = color or COLORS["text"]
        key = (name, tint)
        if key not in self._images:
            self._images[key] = self._render(name, tint)
        return self._images[key]

    def _render(self, name: str, color: str) -> ImageTk.PhotoImage:
        scale = 3
        image = Image.new("RGBA", (self.size * scale, self.size * scale), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        width = 2 * scale

        def line(points: list[tuple[int, int]], fill: str = color, w: int = width) -> None:
            draw.line([(x * scale, y * scale) for x, y in points], fill=fill, width=w, joint="curve")

        def rect(box: tuple[int, int, int, int], outline: str = color, fill: str | None = None, w: int = width) -> None:
            draw.rounded_rectangle(tuple(value * scale for value in box), radius=2 * scale, outline=outline, fill=fill, width=w)

        def ellipse(box: tuple[int, int, int, int], outline: str = color, fill: str | None = None, w: int = width) -> None:
            draw.ellipse(tuple(value * scale for value in box), outline=outline, fill=fill, width=w)

        if name in {"open", "folder"}:
            draw.polygon([(2 * scale, 6 * scale), (7 * scale, 6 * scale), (9 * scale, 8 * scale),
                          (16 * scale, 8 * scale), (15 * scale, 15 * scale), (2 * scale, 15 * scale)],
                         fill="#c58a36", outline=color)
            draw.rectangle((3 * scale, 4 * scale, 8 * scale, 7 * scale), fill="#e1a64d")
        elif name == "export":
            rect((3, 3, 14, 15)); line([(9, 1), (9, 11)]); line([(5, 7), (9, 11), (13, 7)])
        elif name in {"undo", "redo"}:
            points = [(14, 13), (13, 8), (10, 5), (5, 5), (2, 8)]
            if name == "redo":
                points = [(18 - x, y) for x, y in points]
            line(points)
            line([(2, 8), (2, 3), (7, 7)] if name == "undo" else [(16, 8), (16, 3), (11, 7)])
        elif name == "select":
            draw.polygon([(3 * scale, 2 * scale), (14 * scale, 10 * scale), (9 * scale, 11 * scale),
                          (7 * scale, 16 * scale)], fill=color)
        elif name in {"move", "gizmo", "pan"}:
            line([(9, 2), (9, 16)]); line([(2, 9), (16, 9)])
            line([(9, 2), (6, 5)]); line([(9, 2), (12, 5)]); line([(16, 9), (13, 6)]); line([(16, 9), (13, 12)])
        elif name == "rotate":
            draw.arc((3 * scale, 3 * scale, 15 * scale, 15 * scale), 35, 325, fill=color, width=width)
            draw.polygon([(14 * scale, 2 * scale), (16 * scale, 7 * scale), (11 * scale, 6 * scale)], fill=color)
        elif name == "scale":
            line([(3, 15), (14, 4)]); rect((10, 2, 16, 8)); rect((2, 12, 6, 16), fill=color)
        elif name in {"frame", "bounds"}:
            line([(2, 7), (2, 2), (7, 2)]); line([(11, 2), (16, 2), (16, 7)])
            line([(16, 11), (16, 16), (11, 16)]); line([(7, 16), (2, 16), (2, 11)])
        elif name == "quad":
            rect((2, 2, 16, 16)); line([(9, 2), (9, 16)]); line([(2, 9), (16, 9)])
        elif name in {"wireframe", "solid", "texture"}:
            polygon = [(9 * scale, 2 * scale), (15 * scale, 6 * scale), (14 * scale, 14 * scale),
                       (7 * scale, 16 * scale), (2 * scale, 11 * scale), (3 * scale, 5 * scale)]
            draw.polygon(polygon, outline=color, fill=color if name == "solid" else None)
            if name != "solid":
                line([(3, 5), (9, 9), (15, 6)]); line([(9, 9), (7, 16)]); line([(9, 2), (9, 9)])
            if name == "texture":
                ellipse((6, 6, 11, 11), fill=COLORS["accent"], outline=COLORS["accent"])
        elif name == "batch":
            rect((2, 3, 13, 14)); rect((6, 6, 16, 16)); line([(9, 10), (13, 10)]); line([(9, 13), (13, 13)])
        elif name == "grid":
            rect((2, 2, 16, 16)); line([(7, 2), (7, 16)]); line([(12, 2), (12, 16)])
            line([(2, 7), (16, 7)]); line([(2, 12), (16, 12)])
        elif name == "light":
            ellipse((5, 4, 13, 12), fill="#f2b84b", outline="#f2b84b"); line([(7, 15), (11, 15)])
            line([(2, 8), (4, 8)]); line([(14, 8), (16, 8)]); line([(9, 1), (9, 3)])
        elif name == "render":
            rect((2, 4, 16, 14)); ellipse((6, 6, 12, 12), outline=COLORS["accent"])
            line([(5, 4), (7, 2), (11, 2), (13, 4)])
        elif name in {"back", "forward"}:
            points = [(12, 3), (6, 9), (12, 15)]
            line(points if name == "back" else [(18 - x, y) for x, y in points])
        elif name == "up":
            line([(3, 11), (9, 5), (15, 11)]); line([(9, 5), (9, 16)])
        elif name == "refresh":
            draw.arc((3 * scale, 3 * scale, 15 * scale, 15 * scale), 35, 320, fill=color, width=width)
            draw.polygon([(13 * scale, 2 * scale), (17 * scale, 5 * scale), (12 * scale, 7 * scale)], fill=color)
        elif name == "add":
            ellipse((2, 2, 16, 16)); line([(9, 5), (9, 13)]); line([(5, 9), (13, 9)])
        elif name in {"delete", "close"}:
            line([(4, 4), (14, 14)]); line([(14, 4), (4, 14)])
        elif name == "star":
            points = [(9, 1), (11, 6), (17, 7), (13, 11), (14, 17),
                      (9, 14), (4, 17), (5, 11), (1, 7), (7, 6)]
            draw.polygon([(x * scale, y * scale) for x, y in points], fill="#e6a73b")
        elif name == "search":
            ellipse((3, 3, 12, 12)); line([(11, 11), (16, 16)])
        elif name == "visible":
            draw.arc((2 * scale, 5 * scale, 16 * scale, 14 * scale), 180, 360, fill=color, width=width)
            draw.arc((2 * scale, 4 * scale, 16 * scale, 13 * scale), 0, 180, fill=color, width=width)
            ellipse((7, 7, 11, 11), fill=color)
        elif name == "list":
            for y in (4, 9, 14):
                ellipse((2, y - 1, 4, y + 1), fill=color); line([(6, y), (16, y)])
        elif name == "thumbnail":
            for x, y in ((2, 2), (10, 2), (2, 10), (10, 10)):
                rect((x, y, x + 6, y + 6), w=scale)
        else:
            ellipse((3, 3, 15, 15)); line([(9, 6), (9, 12)])

        image = image.resize((self.size, self.size), Image.Resampling.LANCZOS)
        return ImageTk.PhotoImage(image, master=self.master)

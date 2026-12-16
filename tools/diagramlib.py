# -*- coding: utf-8 -*-
"""Small diagram kit: renders flowcharts to PNG (matplotlib) and .drawio (XML)."""
from dataclasses import dataclass, field
from xml.sax.saxutils import escape

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patches
from matplotlib.font_manager import FontProperties

THAI = FontProperties(fname=r"C:\Windows\Fonts\tahoma.ttf")
THAI_BOLD = FontProperties(fname=r"C:\Windows\Fonts\tahomabd.ttf")

KIND_STYLE = {
    "start": "rounded=1;arcSize=50;whiteSpace=wrap;html=1;fillColor=#d5e8d4;strokeColor=#82b366;",
    "process": "rounded=0;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;",
    "decision": "rhombus;whiteSpace=wrap;html=1;fillColor=#fff2cc;strokeColor=#d6b656;",
    "note": "shape=note;whiteSpace=wrap;html=1;size=14;fillColor=#fff2cc;strokeColor=#d6b656;",
    "rect": "rounded=0;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#b3b3b3;",
    "card": "rounded=1;arcSize=4;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#d7dee8;",
    "section": "rounded=0;whiteSpace=wrap;html=1;fillColor=#f7f7f7;strokeColor=#d0d0d0;",
    "label": "text;html=1;align=left;verticalAlign=middle;whiteSpace=wrap;rounded=0;strokeColor=none;fillColor=none;",
    "ctext": "text;html=1;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;strokeColor=none;fillColor=none;",
}

KIND_COLOR = {
    "start": ("#d5e8d4", "#82b366"),
    "process": ("#dae8fc", "#6c8ebf"),
    "decision": ("#fff2cc", "#d6b656"),
    "note": ("#fff2cc", "#d6b656"),
    "rect": ("#ffffff", "#b3b3b3"),
    "card": ("#ffffff", "#d7dee8"),
    "section": ("#f7f7f7", "#d0d0d0"),
    "label": (None, None),
    "ctext": (None, None),
}


@dataclass
class Node:
    id: str
    x: float
    y: float
    w: float
    h: float
    text: str
    kind: str = "process"
    fs: int = 12
    align: str = "center"
    fill: str = None
    stroke: str = None
    bold: bool = False
    color: str = None


@dataclass
class Edge:
    src: str
    dst: str
    label: str = ""
    dashed: bool = False
    from_side: str = None
    to_side: str = None
    waypoints: list = field(default_factory=list)
    fs: int = 10


class Diagram:
    def __init__(self, name, width=1100, height=900, page=(1169, 826)):
        self.name = name
        self.w = width
        self.h = height
        self.page = page
        self.nodes = {}
        self.order = []
        self.edges = []

    def node(self, id, x, y, w, h, text, kind="process", **kw):
        n = Node(id, x, y, w, h, text, kind, **kw)
        self.nodes[id] = n
        self.order.append(n)
        return n

    def edge(self, src, dst, **kw):
        self.edges.append(Edge(src, dst, **kw))

    # ---------------- PNG ----------------
    def render_png(self, path):
        fig = plt.figure(figsize=(self.w / 100, self.h / 100), dpi=100)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, self.w)
        ax.set_ylim(self.h, 0)
        ax.axis("off")
        ax.set_facecolor("white")
        fig.patch.set_facecolor("white")

        for e in self.edges:
            self._draw_edge(ax, e)
        for n in self.order:
            self._draw_node(ax, n)

        fig.savefig(path, dpi=100, facecolor="white")
        plt.close(fig)

    def _draw_node(self, ax, n):
        fill, stroke = KIND_COLOR[n.kind]
        fill = n.fill or fill
        stroke = n.stroke or stroke

        if n.kind == "label":
            ha = n.align if n.align in ("left", "center", "right") else "left"
            tx = n.x if ha == "left" else (n.x + n.w if ha == "right" else n.x + n.w / 2)
            ax.text(tx, n.y + n.h / 2, n.text, ha=ha, va="center",
                    fontsize=n.fs, fontproperties=THAI_BOLD if n.bold else THAI,
                    color=n.color or "#333333", linespacing=1.25)
            return

        if n.kind == "ctext":
            ax.text(n.x + n.w / 2, n.y + n.h / 2, n.text, ha="center", va="center",
                    fontsize=n.fs, fontproperties=THAI_BOLD if n.bold else THAI,
                    color=n.color or "#333333", linespacing=1.25)
            return

        if n.kind == "decision":
            cx, cy = n.x + n.w / 2, n.y + n.h / 2
            pts = [(cx, n.y), (n.x + n.w, cy), (cx, n.y + n.h), (n.x, cy)]
            ax.add_patch(patches.Polygon(pts, closed=True, facecolor=fill,
                                         edgecolor=stroke, linewidth=1.4))
        elif n.kind == "start":
            ax.add_patch(patches.FancyBboxPatch(
                (n.x, n.y), n.w, n.h,
                boxstyle="round,pad=0,rounding_size=18",
                facecolor=fill, edgecolor=stroke, linewidth=1.4))
        elif n.kind == "card":
            ax.add_patch(patches.FancyBboxPatch(
                (n.x, n.y), n.w, n.h,
                boxstyle="round,pad=0,rounding_size=8",
                facecolor=fill, edgecolor=stroke, linewidth=1.1))
        else:
            ax.add_patch(patches.Rectangle((n.x, n.y), n.w, n.h,
                                           facecolor=fill, edgecolor=stroke,
                                           linewidth=1.2))
        ax.text(n.x + n.w / 2, n.y + n.h / 2, n.text, ha="center", va="center",
                fontsize=n.fs, fontproperties=THAI_BOLD if n.bold else THAI,
                color=n.color or "#1a1a1a", linespacing=1.3)

    def _anchors(self, e):
        s, t = self.nodes[e.src], self.nodes[e.dst]
        scx, scy = s.x + s.w / 2, s.y + s.h / 2
        tcx, tcy = t.x + t.w / 2, t.y + t.h / 2
        fs, ts = e.from_side, e.to_side
        if fs is None or ts is None:
            dx, dy = tcx - scx, tcy - scy
            if abs(dx) >= abs(dy):
                fs = "right" if dx >= 0 else "left"
                ts = "left" if dx >= 0 else "right"
            else:
                fs = "bottom" if dy >= 0 else "top"
                ts = "top" if dy >= 0 else "bottom"
        return _pt(s, fs), _pt(t, ts), fs, ts

    def _draw_edge(self, ax, e):
        start, end, fs, ts = self._anchors(e)
        pts = [start] + list(e.waypoints) + [end]
        if not e.waypoints:
            px, py = start
            qx, qy = end
            if fs in ("bottom", "top") and ts in ("top", "bottom"):
                if abs(px - qx) > 1:
                    my = (py + qy) / 2
                    pts = [start, (px, my), (qx, my), end]
            elif fs in ("left", "right") and ts in ("left", "right"):
                if abs(py - qy) > 1:
                    mx = (px + qx) / 2
                    pts = [start, (mx, py), (mx, qy), end]
            elif fs in ("bottom", "top") and ts in ("left", "right"):
                pts = [start, (px, qy), end]
            elif fs in ("left", "right") and ts in ("top", "bottom"):
                pts = [start, (qx, py), end]

        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        ax.plot(xs, ys, color="#5b6b7f", linewidth=1.3,
                linestyle=(0, (4, 3)) if e.dashed else "solid",
                solid_capstyle="round", zorder=1)
        ax.annotate("", xy=pts[-1], xytext=pts[-2],
                    arrowprops=dict(arrowstyle="-|>", color="#5b6b7f",
                                    lw=1.3, shrinkA=0, shrinkB=0), zorder=2)
        if e.label:
            mx, my = _midpoint(pts)
            ax.text(mx, my, e.label, ha="center", va="center", fontsize=e.fs,
                    fontproperties=THAI, color="#333333",
                    bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.9),
                    zorder=3)

    # ---------------- DRAWIO ----------------
    def render_drawio(self, path):
        parts = []
        parts.append(
            '<mxfile host="app.diagrams.net" modified="2026-12-15T00:00:00.000Z" '
            'agent="opencode" version="24.7.17" type="device">'
        )
        parts.append(
            f'  <diagram id="{escape(self.name)}" name="{escape(self.name)}">'
        )
        parts.append(
            f'    <mxGraphModel dx="1200" dy="900" grid="1" gridSize="10" guides="1" '
            f'tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" '
            f'pageWidth="{self.page[0]}" pageHeight="{self.page[1]}" math="0" shadow="0">'
        )
        parts.append("      <root>")
        parts.append('        <mxCell id="0" />')
        parts.append('        <mxCell id="1" parent="0" />')
        for n in self.order:
            style = KIND_STYLE[n.kind]
            if n.fill:
                style += f"fillColor={n.fill};"
            if n.stroke:
                style += f"strokeColor={n.stroke};"
            style += f"fontSize={n.fs};"
            if n.bold:
                style += "fontStyle=1;"
            if n.color:
                style += f"fontColor={n.color};"
            if n.kind == "label":
                align = n.align if n.align in ("left", "center", "right") else "left"
                style += f"align={align};verticalAlign=middle;spacingLeft=0;"
            val = _esc(n.text)
            parts.append(
                f'        <mxCell id="{n.id}" value="{val}" style="{style}" vertex="1" parent="1">'
            )
            parts.append(
                f'          <mxGeometry x="{n.x:g}" y="{n.y:g}" width="{n.w:g}" height="{n.h:g}" as="geometry" />'
            )
            parts.append("        </mxCell>")
        for idx, e in enumerate(self.edges, 1):
            start, end, fs, ts = self._anchors(e)
            style = (
                "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;"
                "jettySize=auto;html=1;endArrow=classic;endFill=1;strokeWidth=1.3;"
                f"fontSize={e.fs};"
            )
            if e.dashed:
                style += "dashed=1;"
            style += (
                f"exitX={_fx(fs):g};exitY={_fy(fs):g};exitDx=0;exitDy=0;"
                f"entryX={_fx(ts):g};entryY={_fy(ts):g};entryDx=0;entryDy=0;"
            )
            parts.append(
                f'        <mxCell id="e{idx}" value="{_esc(e.label)}" style="{style}" '
                f'edge="1" parent="1" source="{e.src}" target="{e.dst}">'
            )
            if e.waypoints:
                parts.append('          <mxGeometry relative="1" as="geometry">')
                parts.append('            <Array as="points">')
                for x, y in e.waypoints:
                    parts.append(f'              <mxPoint x="{x:g}" y="{y:g}" />')
                parts.append("            </Array>")
                parts.append("          </mxGeometry>")
            else:
                parts.append('          <mxGeometry relative="1" as="geometry" />')
            parts.append("        </mxCell>")
        parts.append("      </root>")
        parts.append("    </mxGraphModel>")
        parts.append("  </diagram>")
        parts.append("</mxfile>")
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(parts))


def _pt(n, side):
    if side == "top":
        return (n.x + n.w / 2, n.y)
    if side == "bottom":
        return (n.x + n.w / 2, n.y + n.h)
    if side == "left":
        return (n.x, n.y + n.h / 2)
    return (n.x + n.w, n.y + n.h / 2)


def _fx(side):
    return {"left": 0, "right": 1}.get(side, 0.5)


def _fy(side):
    return {"top": 0, "bottom": 1}.get(side, 0.5)


def _midpoint(pts):
    total = 0
    segs = []
    for a, b in zip(pts, pts[1:]):
        d = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
        segs.append((a, b, d))
        total += d
    half = total / 2
    acc = 0
    for a, b, d in segs:
        if acc + d >= half and d > 0:
            t = (half - acc) / d
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        acc += d
    return pts[len(pts) // 2]


def _esc(s):
    return escape(s).replace("\n", "&lt;br&gt;")

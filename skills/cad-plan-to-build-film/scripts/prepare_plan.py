#!/usr/bin/env python3
"""Convert a semantic, single-floor ASCII DXF into the film's plan JSON."""

import argparse
import json
import math
from pathlib import Path


METERS_PER_UNIT = {
    "in": 0.0254,
    "ft": 0.3048,
    "mm": 0.001,
    "cm": 0.01,
    "m": 1.0,
    "yd": 0.9144,
    "dm": 0.1,
    "us-ft": 1200 / 3937,
}
DXF_UNITS = {1: "in", 2: "ft", 4: "mm", 5: "cm", 6: "m", 10: "yd", 14: "dm", 21: "us-ft"}
RECTANGLE_LAYERS = ("FOOTPRINT", "COURTYARD", "WALLS", "GLAZING", "DOORS", "FIXTURES")
TOLERANCE = 1e-6  # meters


def read_dxf(path, encoding):
    data = path.read_bytes()
    if data.startswith(b"AutoCAD Binary DXF"):
        raise ValueError("需要 ASCII DXF。请在 CAD 中重新导出。")
    lines = data.decode(encoding).splitlines()
    if len(lines) % 2:
        raise ValueError("DXF 的组代码和值必须逐行成对。")
    tags = []
    for index in range(0, len(lines), 2):
        try:
            code = int(lines[index])
        except ValueError as error:
            raise ValueError(f"第 {index + 1} 行出现无效的 DXF 组代码。") from error
        tags.append((code, lines[index + 1].strip()))
    sections = {}
    section = None
    for index, tag in enumerate(tags):
        if tag == (0, "SECTION") and index + 1 < len(tags) and tags[index + 1][0] == 2:
            section = tags[index + 1][1]
            sections[section] = []
        elif tag == (0, "ENDSEC"):
            section = None
        elif section is not None:
            sections[section].append(tag)
    if "ENTITIES" not in sections:
        raise ValueError("未找到 DXF 的 ENTITIES 段。")
    return sections


def source_units(header, explicit):
    if explicit:
        return explicit
    for index, tag in enumerate(header[:-1]):
        if tag == (9, "$INSUNITS") and header[index + 1][0] == 70:
            units = DXF_UNITS.get(int(header[index + 1][1]))
            if units:
                return units
            break
    raise ValueError("DXF 未给出支持的 $INSUNITS。请用 --units 明确实际单位。")


def entities(tags):
    kind, attributes = None, []
    for code, value in tags:
        if code == 0:
            if kind is not None:
                yield kind, attributes
            kind, attributes = value, []
        elif kind is not None:
            attributes.append((code, value))
    if kind is not None:
        yield kind, attributes


def first(attributes, code, default=None):
    return next((value for group, value in attributes if group == code), default)


def number(value):
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("坐标必须是有限数值。")
    return result


def point(attributes, x_code, y_code, scale):
    x, y = first(attributes, x_code), first(attributes, y_code)
    if x is None or y is None:
        raise ValueError("缺少二维坐标。")
    return number(x) * scale, number(y) * scale


def rectangle(attributes, scale):
    if not int(first(attributes, 70, "0")) & 1:
        raise ValueError("矩形必须是闭合 LWPOLYLINE。")
    if any(number(value) for code, value in attributes if code in (38, 39, 40, 41, 42, 43)):
        raise ValueError("矩形需位于 Z=0，并且线宽、厚度与圆弧凸度均为 0。")
    x_values = [number(value) * scale for code, value in attributes if code == 10]
    y_values = [number(value) * scale for code, value in attributes if code == 20]
    if len(x_values) != len(y_values):
        raise ValueError("矩形顶点的 X/Y 坐标数量不一致。")
    vertices = list(zip(x_values, y_values))
    if len(vertices) == 5 and math.dist(vertices[0], vertices[-1]) <= TOLERANCE:
        vertices.pop()
    if len(vertices) != 4:
        raise ValueError("矩形需有 4 个顶点。")
    left, bottom, right, top = min(x_values), min(y_values), max(x_values), max(y_values)
    if right - left <= TOLERANCE or top - bottom <= TOLERANCE:
        raise ValueError("矩形的宽和高必须大于 0。")
    corners = {(left, bottom), (right, bottom), (right, top), (left, top)}
    for vertex, following in zip(vertices, vertices[1:] + vertices[:1]):
        matching = next((corner for corner in corners if math.dist(corner, vertex) <= TOLERANCE), None)
        straight = abs(vertex[0] - following[0]) <= TOLERANCE or abs(vertex[1] - following[1]) <= TOLERANCE
        if matching is None or not straight:
            raise ValueError("矩形需沿 XY 轴依次绘制 4 个不同角点。")
        corners.remove(matching)
    return [left, bottom, right, top]


def contains(outer, inner):
    a, b, c, d = outer
    left, bottom, right, top = inner
    return (left >= a - TOLERANCE and bottom >= b - TOLERANCE
            and right <= c + TOLERANCE and top <= d + TOLERANCE)


def overlaps(a, b):
    return (min(a[2], b[2]) - max(a[0], b[0]) > TOLERANCE
            and min(a[3], b[3]) - max(a[1], b[1]) > TOLERANCE)


def extract_plan(sections, name, scale, wall_height):
    rectangles = {layer: [] for layer in RECTANGLE_LAYERS}
    lines, annotations = [], []
    for kind, attributes in entities(sections["ENTITIES"]):
        layer = first(attributes, 8, "0").upper()
        if layer not in rectangles and layer not in ("DETAIL", "ANNOTATIONS"):
            continue
        if first(attributes, 67, "0") == "1":
            continue
        handle = first(attributes, 5, "无句柄")
        try:
            extrusion = tuple(number(first(attributes, code, fallback))
                              for code, fallback in ((210, "0"), (220, "0"), (230, "1")))
            if extrusion != (0.0, 0.0, 1.0):
                raise ValueError("实体需使用平面 XY 坐标。")
            if layer in rectangles and kind == "LWPOLYLINE":
                rectangles[layer].append(rectangle(attributes, scale))
            elif layer == "DETAIL" and kind == "LINE":
                lines.append([*point(attributes, 10, 20, scale), *point(attributes, 11, 21, scale)])
            elif layer == "ANNOTATIONS" and kind == "TEXT":
                x, y = point(attributes, 10, 20, scale)
                annotations.append({"label": first(attributes, 1, ""), "x": x, "y": y})
            else:
                expected = "LWPOLYLINE" if layer in rectangles else {"DETAIL": "LINE", "ANNOTATIONS": "TEXT"}[layer]
                raise ValueError(f"该层需要 {expected}，收到 {kind}。")
        except ValueError as error:
            raise ValueError(f"图层 {layer} 的 {kind}（{handle}）：{error}") from error

    if len(rectangles["FOOTPRINT"]) != 1 or not rectangles["WALLS"]:
        raise ValueError("需提供 1 个 FOOTPRINT 外轮廓和至少 1 个 WALLS 墙体矩形。")
    if len(rectangles["COURTYARD"]) > 1:
        raise ValueError("可使用 1 处 COURTYARD 或留空。")
    footprint = rectangles["FOOTPRINT"][0]
    courtyard = next(iter(rectangles["COURTYARD"]), None)
    if courtyard and (not contains(footprint, courtyard) or
                      any(abs(a - b) <= TOLERANCE for a, b in zip(footprint, courtyard))):
        raise ValueError("COURTYARD 必须完全位于 FOOTPRINT 内，四侧保留进深。")
    for layer in ("WALLS", "GLAZING", "DOORS", "FIXTURES"):
        for shape in rectangles[layer]:
            if not contains(footprint, shape):
                raise ValueError(f"{layer} 矩形须位于 FOOTPRINT 内：{shape}")
            if layer != "FIXTURES" and courtyard and overlaps(courtyard, shape):
                raise ValueError(f"{layer} 矩形伸入 COURTYARD 净空：{shape}")
    for doorway in rectangles["DOORS"]:
        if any(overlaps(doorway, solid) for solid in rectangles["WALLS"] + rectangles["GLAZING"]):
            raise ValueError(f"DOORS 必须占据墙体与玻璃之间的净空：{doorway}")

    origin_x, origin_y = footprint[:2]

    def local(shape):
        return [round(value - origin, 8)
                for value, origin in zip(shape, (origin_x, origin_y) * 2)]

    local_annotations = []
    for item in annotations:
        x, y = local([item["x"], item["y"]])
        local_annotations.append({"label": item["label"], "x": x, "y": y})

    return {
        "name": name,
        "footprint": local(footprint),
        "courtyard": local(courtyard) if courtyard else None,
        "walls": [local(shape) for shape in rectangles["WALLS"]],
        "glazing": [local(shape) for shape in rectangles["GLAZING"]],
        "doors": [local(shape) for shape in rectangles["DOORS"]],
        "fixtures": [local(shape) for shape in rectangles["FIXTURES"]],
        "annotations": local_annotations,
        "detail_lines": [local(line) for line in lines],
        "wall_height": wall_height,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dxf", type=Path)
    parser.add_argument("--output", type=Path, help="不指定时输出到标准输出。")
    units_group = parser.add_mutually_exclusive_group()
    units_group.add_argument("--units", choices=METERS_PER_UNIT, help="源图长度单位。默认读取 $INSUNITS。")
    units_group.add_argument("--meters-per-unit", type=float, help="用已知长度校准每个绘图单位对应的米数。")
    parser.add_argument("--wall-height", type=float, default=2.85, help="概念墙高，单位为米。")
    parser.add_argument("--encoding", default="utf-8-sig", help="可为旧版中文 DXF 指定 gbk。")
    args = parser.parse_args()
    try:
        if not math.isfinite(args.wall_height) or args.wall_height <= 0:
            raise ValueError("墙高必须为正数。")
        if args.output and args.output.resolve() == args.dxf.resolve():
            raise ValueError("输出路径需与源 DXF 不同。")
        sections = read_dxf(args.dxf, args.encoding)
        scale = args.meters_per_unit
        if scale is None:
            scale = METERS_PER_UNIT[source_units(sections.get("HEADER", []), args.units)]
        if not math.isfinite(scale) or scale <= 0:
            raise ValueError("每个绘图单位对应的米数必须为正数。")
        plan = extract_plan(sections, args.dxf.stem, scale, args.wall_height)
        serialized = json.dumps(plan, ensure_ascii=False, indent=2) + "\n"
        if args.output:
            args.output.write_text(serialized, encoding="utf-8")
        else:
            print(serialized, end="")
    except UnicodeError:
        parser.error("无法按指定编码读取 DXF。请核实 ASCII DXF 的文本编码并设置 --encoding。")
    except (OSError, ValueError, LookupError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

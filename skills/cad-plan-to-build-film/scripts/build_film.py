"""Build an editable animated Blender scene from normalized plan geometry."""

import argparse
import json
import math
import random
import re
import sys
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector


WHITE = (0.88, 0.86, 0.80, 1)
INK = (0.028, 0.035, 0.038, 1)
TEAL = (0.025, 0.84, 0.40, 1)
GOLD = (1.00, 0.56, 0.045, 1)
BLUE = (0.070, 0.32, 1.00, 1)
PAPER_Z = 0
INK_Z = 0.008
FLOOR_Z = 0.065


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan', type=Path, help='Normalized plan JSON')
    parser.add_argument('--output', required=True, type=Path, help='Output .blend file')
    parser.add_argument('--frames', type=Path, help='Render frames directory')
    parser.add_argument('--width', type=int, default=960)
    parser.add_argument('--height', type=int, default=540)
    parser.add_argument('--fps', type=int, default=24)
    parser.add_argument('--duration', type=float, default=28)
    parser.add_argument('--samples', type=int, default=12)
    parser.add_argument('--font', type=Path, help='Room-label and sheet-title font (TTF, OTF or TTC)')
    parser.add_argument('--demo-furniture', action='store_true', help='Furnish the bundled demo house')
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    args = parser.parse_args(argv)
    if min(args.width, args.height) < 16 or args.fps < 1 or args.duration < 1 or args.samples < 1:
        parser.error('Use positive image, frame rate, duration and sample settings.')
    if args.font and not args.font.is_file():
        parser.error(f'Font file not found: {args.font}')
    return args


def mix(a, b, factor):
    return a + (b - a) * factor


def smooth(factor):
    factor = max(0.0, min(1.0, factor))
    return factor * factor * (3 - 2 * factor)


def middle(rect):
    return ((rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2)


def rect_segments(rect):
    x0, y0, x1, y1 = rect
    return [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)]


def prism_mesh(name, vertices, faces, material):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    return obj


def add_box(vertices, faces, rect, bottom, top):
    x0, y0, x1, y1 = rect
    start = len(vertices)
    vertices += [(x0, y0, bottom), (x1, y0, bottom), (x1, y1, bottom), (x0, y1, bottom),
                 (x0, y0, top), (x1, y0, top), (x1, y1, top), (x0, y1, top)]
    faces += [tuple(start + i for i in face) for face in (
        (3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]


def boxes(name, rects, material):
    vertices, faces = [], []
    for rect, bottom, top in rects:
        add_box(vertices, faces, rect, bottom, top)
    if vertices:
        return prism_mesh(name, vertices, faces, material)
    return None


def box(name, rect, bottom, top, material, bevel=0):
    obj = boxes(name, [(rect, 0, top - bottom)], material)
    obj.location.z = bottom
    if bevel:
        edge = obj.modifiers.new('Soft edges', 'BEVEL')
        edge.width = bevel
        edge.segments = 2
        obj.modifiers.new('Face normals', 'WEIGHTED_NORMAL')
    return obj


def segments(name, lines, width, height, material):
    vertices, faces = [], []
    for line in lines:
        x0, y0, x1, y1 = line
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        if length < 0.00001:
            continue
        nx, ny = -dy * width / length / 2, dx * width / length / 2
        first = len(vertices)
        vertices.extend([(x0-nx, y0-ny, height), (x1-nx, y1-ny, height),
                         (x1+nx, y1+ny, height), (x0+nx, y0+ny, height)])
        faces.append(tuple(range(first, first + 4)))
    if vertices:
        return prism_mesh(name, vertices, faces, material)
    return None


def material(name, color, roughness=0.5, metallic=0, emission=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = color
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = color
    shader.inputs['Roughness'].default_value = roughness
    shader.inputs['Metallic'].default_value = metallic
    shader.inputs['Emission Color'].default_value = color
    shader.inputs['Emission Strength'].default_value = emission
    return mat


def text_label(name, body, x, y, size, mat, align='LEFT', angle=0, font=None):
    curve = bpy.data.curves.new(name, 'FONT')
    curve.body = str(body)
    curve.size = size
    curve.align_x = align
    if font:
        curve.font = font
    curve.materials.append(mat)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = (x, y, INK_Z + 0.002)
    obj.rotation_euler.z = angle
    return obj


class Film:
    def __init__(self, plan, args):
        self.plan, self.args = plan, args
        self.footprint = plan['footprint']
        self.court = plan.get('courtyard')
        self.center = middle(self.footprint)
        self.anchor = middle(self.court) if self.court else self.center
        self.width, self.depth = self.footprint[2] - self.footprint[0], self.footprint[3] - self.footprint[1]
        self.size = max(self.width, self.depth)
        self.unit = self.size / 12
        self.top = plan.get('wall_height', 2.85) + FLOOR_Z
        self.roof_rise = 0.34 * self.unit
        self.rng = random.Random(88)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.scene = bpy.context.scene
        self.scene.render.engine = 'BLENDER_EEVEE'
        self.scene.eevee.taa_render_samples = args.samples
        self.scene.render.resolution_x, self.scene.render.resolution_y = args.width, args.height
        self.scene.render.resolution_percentage = 100
        self.scene.render.fps = args.fps
        self.scene.render.image_settings.file_format = 'PNG'
        self.scene.render.image_settings.color_mode = 'RGB'
        self.scene.frame_end = round(args.duration * args.fps)
        self.scene.view_settings.view_transform = 'AgX'
        self.scene.view_settings.look = 'AgX - Medium High Contrast'
        self.scene.view_settings.exposure = -0.08
        self.origin = bpy.data.objects.new('Courtyard reveal origin', None)
        bpy.context.collection.objects.link(self.origin)
        self.origin.location = (*self.anchor, 0)

    def frame(self, sec):
        return 1 + round(sec / 28 * (self.scene.frame_end - 1))

    def key(self, owner, path, t, index=-1):
        owner.keyframe_insert(data_path=path, index=index, frame=self.frame(t))

    def scale(self, obj, start_time, end_time, start_scale, vector=(1, 1, 1)):
        for sec, value in [(start_time, start_scale), (end_time, 1.0)]:
            obj.scale = tuple(mix(1.0, value, axis) for axis in vector)
            self.key(obj, 'scale', sec)

    def visibility(self, obj, start=None, end=None):
        for time, hide in [(start, False), (end, True)]:
            if time is None:
                continue
            frame = self.frame(time)
            for f, hidden in [(max(1, frame-1), not hide), (frame, hide)]:
                obj.hide_render = hidden
                obj.hide_viewport = hidden
                obj.keyframe_insert(data_path='hide_render', frame=f)
                obj.keyframe_insert(data_path='hide_viewport', frame=f)

    def radial(self, nodes, links, ground=False):
        coords = nodes.new('ShaderNodeTexCoord')
        coords.object = self.origin
        axes = nodes.new('ShaderNodeVectorMath')
        axes.operation = 'MULTIPLY'
        axes.inputs[1].default_value = (1, 1, 0.22)
        links.new(coords.outputs['Object'], axes.inputs[0])
        distance = nodes.new('ShaderNodeVectorMath')
        distance.operation = 'LENGTH'
        links.new(axes.outputs['Vector'], distance.inputs[0])
        grain = nodes.new('ShaderNodeTexNoise')
        grain.inputs['Scale'].default_value = 1.7
        grain.inputs['Detail'].default_value = 2.2
        links.new(coords.outputs['Object'], grain.inputs['Vector'])
        rough_edge = nodes.new('ShaderNodeMath')
        rough_edge.operation = 'MULTIPLY_ADD'
        rough_edge.inputs[1].default_value = 0.28 * self.unit
        rough_edge.inputs[2].default_value = -0.14 * self.unit
        links.new(grain.outputs['Fac'], rough_edge.inputs[0])
        edge = nodes.new('ShaderNodeMath')
        edge.operation = 'ADD'
        links.new(distance.outputs['Value'], edge.inputs[0])
        links.new(rough_edge.outputs[0], edge.inputs[1])
        radius = nodes.new('ShaderNodeValue')
        radius.label = 'Radius of finished materials (m)'
        schedule = [(0, -1), (13.52, -0.35), (13.94, 1.95), (14.52, 6.5), (15.2, 17), (16.9, 270)]
        if ground:
            schedule = [(0, -1), (13.88, -1), (14.5, 5.4), (15.1, 10.5), (16.35, 38), (17, 280)]
        for sec, value in schedule:
            radius.outputs[0].default_value = value * self.unit
            self.key(radius.outputs[0], 'default_value', sec)
        subtract = nodes.new('ShaderNodeMath')
        subtract.operation = 'SUBTRACT'
        links.new(radius.outputs[0], subtract.inputs[0])
        links.new(edge.outputs[0], subtract.inputs[1])
        ramp = nodes.new('ShaderNodeMapRange')
        ramp.interpolation_type = 'SMOOTHSTEP'
        ramp.inputs['From Min'].default_value = -0.55 * self.unit
        ramp.inputs['From Max'].default_value = 0.55 * self.unit
        links.new(subtract.outputs[0], ramp.inputs['Value'])
        return ramp.outputs['Result']

    def texture(self, nodes, links, coord, color_a, color_b, stretch):
        vector = nodes.new('ShaderNodeVectorMath')
        vector.operation = 'MULTIPLY'
        vector.inputs[1].default_value = stretch
        links.new(coord, vector.inputs[0])
        noise = nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 1.0
        noise.inputs['Detail'].default_value = 2.8
        links.new(vector.outputs['Vector'], noise.inputs['Vector'])
        ramp = nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = 0.24
        ramp.color_ramp.elements[0].color = color_a
        ramp.color_ramp.elements[1].position = 0.76
        ramp.color_ramp.elements[1].color = color_b
        links.new(noise.outputs['Fac'], ramp.inputs[0])
        return ramp.outputs['Color'], noise.outputs['Fac']

    def finish(self, name, color, dark=None, stretch=None, roughness=0.55, metallic=0, white=WHITE):
        mat = material(name, color, roughness)
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        shader = nodes.get('Principled BSDF')
        factor = self.radial(nodes, links)
        # A narrow warm fringe travels with the material boundary, including on sloped roofs.
        inverse = nodes.new('ShaderNodeMath')
        inverse.operation = 'SUBTRACT'
        inverse.inputs[0].default_value = 1
        links.new(factor, inverse.inputs[1])
        rim = nodes.new('ShaderNodeMath')
        rim.operation = 'MULTIPLY'
        links.new(inverse.outputs[0], rim.inputs[0])
        links.new(factor, rim.inputs[1])
        shader.inputs['Emission Color'].default_value = (3.0, 1.32, .24, 1)
        links.new(rim.outputs[0], shader.inputs['Emission Strength'])
        color_mix = nodes.new('ShaderNodeMixRGB')
        color_mix.inputs[1].default_value = white
        color_mix.inputs[2].default_value = color
        links.new(factor, color_mix.inputs[0])
        if stretch:
            coord = nodes.new('ShaderNodeTexCoord')
            coord.object = self.origin
            tint, grain = self.texture(nodes, links, coord.outputs['Object'], dark, color, stretch)
            links.new(tint, color_mix.inputs[2])
            bump = nodes.new('ShaderNodeBump')
            bump.inputs['Strength'].default_value = 0.16
            bump.inputs['Distance'].default_value = 0.012
            links.new(grain, bump.inputs['Height'])
            links.new(bump.outputs['Normal'], shader.inputs['Normal'])
        links.new(color_mix.outputs[0], shader.inputs['Base Color'])
        if metallic:
            metal = nodes.new('ShaderNodeMath')
            metal.operation = 'MULTIPLY'
            metal.inputs[1].default_value = metallic
            links.new(factor, metal.inputs[0])
            links.new(metal.outputs[0], shader.inputs['Metallic'])
        return mat

    def stationery(self, name, color, roughness=0.68):
        mat = material(name, color, roughness)
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        factor = self.radial(nodes, links, ground=True)
        transparent = nodes.new('ShaderNodeBsdfTransparent')
        mix_node = nodes.new('ShaderNodeMixShader')
        links.new(factor, mix_node.inputs[0])
        links.new(nodes.get('Principled BSDF').outputs[0], mix_node.inputs[1])
        links.new(transparent.outputs[0], mix_node.inputs[2])
        links.new(mix_node.outputs[0], nodes.get('Material Output').inputs['Surface'])
        return mat

    def lighting(self):
        world = bpy.data.worlds.new('Blue sky')
        self.scene.world = world
        world.use_nodes = True
        background = world.node_tree.nodes.get('Background')
        background.inputs['Color'].default_value = (.57, .68, .83, 1)
        background.inputs['Strength'].default_value = 0.65
        sun = bpy.data.lights.new('Afternoon sun', 'SUN')
        sun.energy, sun.angle = 2.15, math.radians(5)
        sun.color = (1, 0.90, 0.76)
        sun_obj = bpy.data.objects.new(sun.name, sun)
        sun_obj.rotation_euler = (math.radians(26), math.radians(-20), math.radians(-34))
        bpy.context.collection.objects.link(sun_obj)
        self.area('Soft skylight', (*self.center, 13 * self.unit), (*self.center, 0), 720 * self.unit**2,
                  13 * self.unit, (0.95, 0.97, 1))
        if self.court:
            self.area('Courtyard bounce', (*self.anchor, self.top - 0.20), (self.court[2]+2, self.anchor[1], 1.05),
                      37 * self.unit**2, 2.2 * self.unit, (1, 0.88, 0.69))

    def area(self, name, loc, target, energy, size, color):
        lamp = bpy.data.lights.new(name, 'AREA')
        lamp.energy, lamp.shape, lamp.size, lamp.color = energy, 'DISK', size, color
        obj = bpy.data.objects.new(name, lamp)
        bpy.context.collection.objects.link(obj)
        obj.location = loc
        obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()
        return obj

    def terrain(self):
        mat = material('Wood table to meadow', (0.39, 0.20, 0.09, 1))
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        coords = nodes.new('ShaderNodeTexCoord')
        coords.object = self.origin
        wood, _ = self.texture(nodes, links, coords.outputs['Object'], (0.17, 0.067, 0.029, 1),
                               (0.46, 0.235, 0.101, 1), (.75, 17, 13))
        grass, grain = self.texture(nodes, links, coords.outputs['Object'], (0.080, 0.12, 0.039, 1),
                                    (0.28, 0.34, 0.114, 1), (0.60, 0.60, 4))
        colors = nodes.new('ShaderNodeMixRGB')
        links.new(self.radial(nodes, links, ground=True), colors.inputs[0])
        links.new(wood, colors.inputs[1])
        links.new(grass, colors.inputs[2])
        shader = nodes.get('Principled BSDF')
        links.new(colors.outputs[0], shader.inputs['Base Color'])
        bump = nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = 0.10
        bump.inputs['Distance'].default_value = 0.012
        links.new(grain, bump.inputs['Height'])
        links.new(bump.outputs['Normal'], shader.inputs['Normal'])
        cx, cy = self.center
        radius = 115 * self.unit
        box('Table and site', (cx-radius, cy-radius, cx+radius, cy+radius), -0.23, -0.075, mat)

    def drawing(self):
        x0, y0, x1, y1 = self.footprint
        u = self.unit
        page = (x0-1.52*u, y0-1.65*u, x1+1.15*u, y1+1.00*u)
        box('Ivory drawing paper', page, -0.068, PAPER_Z, self.stationery('Drawing paper', (0.9, 0.87, 0.79, 1)))
        ink = self.stationery('Printed ink', (0.007, 0.008, 0.007, 1))
        light = self.stationery('Fine printed lines', (0.071, 0.078, 0.073, 1))
        grid = self.stationery('Drawing grid', (0.71, 0.69, 0.61, 1))
        accent = self.stationery('Courtyard hatch', (0.27, 0.31, 0.23, 1))
        outlines, details, gridlines = [], [], []
        for rect in self.plan.get('walls', []):
            outlines.extend(rect_segments(rect))
        for rect in self.plan.get('glazing', []):
            details.extend(rect_segments(rect))
        for rect in self.plan.get('doors', []):
            details.extend(rect_segments(rect))
        for rect in self.plan.get('fixtures', []):
            details.extend(rect_segments(rect))
        details.extend(self.plan.get('detail_lines', []))
        if self.court:
            a, b, c, d = self.court
            hatch = [(x, b, x, d) for x in (a + k * 0.16*u for k in range(1, int((c-a)/(.16*u)) + 1))]
            segments('Courtyard hatch', hatch, 0.011*u, 0.003, accent)
        border = (page[0]+.27*u, page[1]+.27*u, page[2]-.27*u, page[3]-.27*u)
        for i in range(25):
            x = mix(x0, x1, i/24)
            gridlines.append((x, y0, x, y1))
        for i in range(19):
            y = mix(y0, y1, i/18)
            gridlines.append((x0, y, x1, y))
        segments('Gridded plan', gridlines, 0.007*u, 0.003, grid)
        segments('CAD wall outlines', outlines + rect_segments(border), 0.049*u, 0.013, ink)
        segments('CAD aperture and furniture symbols', details, 0.024*u, 0.016, light)
        font = self.drawing_font()
        annotations = self.plan.get('annotations', [])
        dims = [(border[0], y0-1.03*u, border[2], y0-1.03*u)]
        has_dimensions = any(re.fullmatch(r'\s*[0-9]+(?:[.,][0-9]+)?\s*(?:mm|cm|m)\s*',
                                          row.get('label', ''), re.I) for row in annotations)
        if not has_dimensions:
            dims += [(x0,y0-.65*u,x1,y0-.65*u),(x0-.62*u,y0,x0-.62*u,y1),
                     (x0,y0-.87*u,x0,y0-.44*u),(x1,y0-.87*u,x1,y0-.44*u),
                     (x0-.84*u,y0,x0-.42*u,y0),(x0-.84*u,y1,x0-.42*u,y1)]
            for x,y in [(x0,y0-.65*u),(x1,y0-.65*u),(x0-.62*u,y0),(x0-.62*u,y1)]:
                dims.append((x-.065*u,y-.065*u,x+.065*u,y+.065*u))
            text_label('Horizontal dimension', f'{self.width:.2f} m', self.center[0], y0-.58*u, .22*u, ink, 'CENTER')
            text_label('Vertical dimension', f'{self.depth:.2f} m', x0-.69*u, self.center[1], .22*u, ink, 'CENTER', math.pi/2)
        segments('Dimensions and title rule', dims, 0.022*u, 0.006, ink)
        title = self.plan.get('name', 'FLOOR PLAN').replace('-', ' ').upper()
        if font or title.isascii():
            text_label('Sheet heading', title, x0-1.06*u, y0-1.28*u, .24*u, ink, font=font)
        text_label('Drawing type', 'FLOOR PLAN   /   01', x1+.65*u, y0-1.27*u, .15*u, light, 'RIGHT')
        for annotation in annotations:
            label = annotation.get('label', '')
            if font or label.isascii():
                text_label('CAD room tag', label.upper(), annotation['x'], annotation['y'], .21*u, ink, font=font)
        shaft = self.stationery('Drafting lead holder', (0.019, 0.027, 0.032, 1), 0.32)
        trim = self.stationery('Drafting lead holder metal', (0.32, 0.37, 0.39, 1), 0.35)
        px, py = x1+1.57*u, self.center[1]-.62*u
        box('Mechanical pencil', (px-.057*u, py-1.42*u, px+.057*u, py+1.35*u), -.066, .063*u, shaft, .04*u)
        box('Pencil nib', (px-.031*u, py-1.59*u, px+.031*u, py-1.39*u), -.037, .024*u, trim, .02*u)
        box('Pencil clip', (px-.087*u, py+.41*u, px-.040*u, py+1.33*u), .039*u, .069*u, trim, .01*u)

    def drawing_font(self):
        if self.args.font:
            candidates = [self.args.font]
        else:
            labels = [self.plan.get('name', '')] + [row.get('label', '') for row in self.plan.get('annotations', [])]
            if all(label.isascii() for label in labels):
                return None
            candidates = [Path(path) for path in (
                '/System/Library/Fonts/Supplemental/Arial Unicode.ttf',
                '/System/Library/Fonts/PingFang.ttc',
                '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
                'C:/Windows/Fonts/msyh.ttc',
            )]
        for path in candidates:
            if path.is_file():
                try:
                    return bpy.data.fonts.load(str(path.resolve()), check_existing=True)
                except RuntimeError:
                    continue
        if self.args.font:
            raise ValueError(f'Blender could not load font: {self.args.font}')
        print('Some CAD text was skipped. Supply --font with a font that supports the drawing language.')
        return None

    def scan(self, obj, rect, start, end, palette):
        x0, y0, x1, y1 = rect
        width, depth = x1-x0, y1-y0
        self.visibility(obj, start=start)
        self.scale(obj, start, end, 0.01, (0, 0, 1))
        # A luminous face climbs just ahead of the finished wall. Thin shards
        # continue past the parapet and disappear before the roof pass.
        u = self.unit
        pad = .009 * u
        band = box('Wall scan front', (x0-pad, y0-pad, x1+pad, y1+pad), 0, self.top*.44, palette)
        self.visibility(band, start=start, end=end+.28)
        for sec, bottom, thickness in [(start, .07, .02), (start+.35, .07, .79),
                                       (end-.2, self.top*.4, 1), (end+.28, self.top+.12, .01)]:
            band.location.z = bottom
            band.scale.z = thickness
            self.key(band, 'location', sec, 2)
            self.key(band, 'scale', sec, 2)
        count = min(34, max(3, int(max(width, depth) / u * 7)))
        bits = []
        for i in range(count):
            p = (i + 0.5) / count
            x, y = (mix(x0, x1, p), mix(y0, y1, 0.5)) if width > depth else (mix(x0, x1, .5), mix(y0, y1, p))
            half_width = self.rng.uniform(0.014, .066) * u
            height = self.rng.uniform(.36, 1.63) * u
            base = self.rng.uniform(0, .57) * u
            bits.append(((x-half_width, y-half_width, x+half_width, y+half_width), base, base+height))
        streaks = boxes('Construction streaks', bits, palette)
        streaks.location.z = 0.05
        self.visibility(streaks, max(0, start-.13), end+.39)
        for sec, z, zscale in [(start-.13, 0.05, .04), (start+.12, self.top*.20, .68),
                                (end-.13, self.top*.83, 1), (end+.39, self.top*1.50, .04)]:
            streaks.location.z, streaks.scale.z = z, zscale
            self.key(streaks, 'location', sec, 2)
            self.key(streaks, 'scale', sec, 2)

    def glazing(self, rect, frame_mat, glass, start, end):
        x0,y0,x1,y1 = rect
        u = self.unit
        w, d = x1-x0, y1-y0
        post = min(.055*u, max(w,d)*0.16)
        long_x = w > d
        posts = [(x0, y0, x0+post, y1), (x1-post, y0, x1, y1)] if long_x else [
            (x0,y0,x1,y0+post), (x0,y1-post,x1,y1)]
        panel_top = self.top-.035*u
        if self.court:
            a,b,c,d = self.court
            cx,cy = middle(rect)
            courtyard_edge = a-.22*u <= cx <= c+.22*u and b-.22*u <= cy <= d+.22*u
            if courtyard_edge:
                panel_top += self.roof_rise
        groups = [boxes('Glazed opening | frame', [(p, FLOOR_Z, panel_top) for p in posts] + [
            (rect,FLOOR_Z,FLOOR_Z+post),(rect,panel_top-.06*u,panel_top)], frame_mat)]
        cx, cy = middle(rect)
        pane = (x0,cy-.007*u,x1,cy+.007*u) if long_x else (cx-.007*u,y0,cx+.007*u,y1)
        groups.append(box('Glazed opening | glass', pane, FLOOR_Z+.035*u, panel_top-.04*u, glass))
        for obj in groups:
            self.visibility(obj, start=start)
            self.scale(obj, start, end, .01, (0,0,1))

    def mesh_roof(self, name, points, mat, thickness):
        vertices = [*points, *[(x, y, z-thickness) for x,y,z in points]]
        faces = [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
        return prism_mesh(name, vertices, faces, mat)

    def roof(self, surface, seam, neon):
        x0, y0, x1, y1 = self.footprint
        u = self.unit
        z = self.top + .14*u
        outside = [(x0-.20*u,y0-.20*u,z),(x1+.20*u,y0-.20*u,z),
                   (x1+.20*u,y1+.20*u,z),(x0-.20*u,y1+.20*u,z)]
        if self.court:
            a,b,c,d = self.court
            inside = [(x,y,z+self.roof_rise) for x,y in [(a,b),(c,b),(c,d),(a,d)]]
        else:
            cy = self.center[1]
            inside = [(x0-.20*u,cy,z+self.roof_rise),(x1+.20*u,cy,z+self.roof_rise),
                      (x1+.20*u,cy,z+self.roof_rise),(x0-.20*u,cy,z+self.roof_rise)]
        order = [0,1,2,3] if self.court else [0,2]
        for order_index, index in enumerate(order):
            adjacent = (index + 1) % 4
            a,b,c,d = outside[index], outside[adjacent], inside[adjacent], inside[index]
            count = max(4, int((Vector(b)-Vector(a)).length/(.36*u)))
            chunks = 12
            for section in range(chunks):
                t0, t1 = section/chunks, (section+1)/chunks
                points = [Vector(a).lerp(Vector(b), t0), Vector(a).lerp(Vector(b), t1),
                          Vector(d).lerp(Vector(c), t1), Vector(d).lerp(Vector(c), t0)]
                roof = self.mesh_roof('Roof skin', points, surface, .14*u)
                # A single travelling sweep lets the trusses and skins overlap
                # naturally on all slopes, including the edges of a courtyard.
                progress = (sum(p.x for p in points)/4 - x0) / self.width
                arrival = 8.40 + 2.42 * progress
                self.visibility(roof, start=arrival+1.19)
                for sec,jump in [(arrival+1.19,.12*u), (arrival+1.68,0)]:
                    roof.location.z = jump
                    self.key(roof, 'location', sec, 2)
                for phase, (tint, delay, length, width) in enumerate([
                        (neon[1], 0, .68, .72), (neon[0], .37, .83, .12), (neon[2], .92, .73, .9)]):
                    vertices, faces = [], []
                    for j in range(3):
                        left = (j+.5-width/2)/3
                        right = (j+.5+width/2)/3
                        outer = [points[0].lerp(points[1], t) for t in (left, right)]
                        inner = [points[3].lerp(points[2], t) for t in (left, right)]
                        offset = self.rng.uniform(.01,.12)*u
                        start = len(vertices)
                        vertices.extend(p + Vector((0,0,offset)) for p in [*outer,*reversed(inner)])
                        faces.append(tuple(range(start, start+4)))
                        # Shorter reflected fragments travel above the main rib.
                        shard = self.rng.uniform(.17,.77)
                        pts = [outer[0].lerp(inner[0], shard), outer[1].lerp(inner[1], shard),
                               outer[1].lerp(inner[1], shard+.13), outer[0].lerp(inner[0], shard+.13)]
                        lift = self.rng.uniform(.4,1.9)*u
                        vertices.extend(p + Vector((0,0,lift)) for p in pts)
                        faces.append(tuple(range(start+4, start+8)))
                    tick = prism_mesh('Roof assembly | ' + ('battens','rafters','panels')[phase], vertices, faces, tint)
                    begin = arrival + delay
                    self.visibility(tick, begin, begin+length)
                    for sec, jump in [(begin, (1.07-.17*phase)*u), (begin+length, -.09*u)]:
                        tick.location.z = jump
                        self.key(tick, 'location', sec, 2)
            verts, faces = [], []
            for i in range(1, count):
                p = i/count
                near, far = Vector(a).lerp(Vector(b),p), Vector(d).lerp(Vector(c),p)
                flat = Vector((far.x-near.x, far.y-near.y, 0))
                if flat.length < .02:
                    continue
                side = flat.normalized().cross(Vector((0,0,1))) * .010*u
                lift = Vector((0,0,.021*u))
                start = len(verts)
                verts += [near-side+lift, near+side+lift, far+side+lift, far-side+lift]
                faces.append(tuple(range(start,start+4)))
            if verts:
                ribs = prism_mesh('Standing seams', verts, faces, seam)
                self.visibility(ribs, start=12.47)
        if self.court:
            x0,y0,x1,y1 = self.court
            edge = .055*u
            rim = [(x0-edge,y0-edge,x1+edge,y0),(x0-edge,y1,x1+edge,y1+edge),
                   (x0-edge,y0,x0,y1),(x1,y0,x1+edge,y1)]
            frame = boxes('Opening coping', [(rect,z+self.roof_rise-.18*u,z+self.roof_rise+.07*u) for rect in rim], seam)
            self.visibility(frame, start=12.25)

    def building(self):
        x0, y0, x1, y1 = self.footprint
        u = self.unit
        self.neon = [material('Construction amber', GOLD, emission=1.7),
                     material('Construction green', TEAL, emission=1.65),
                     material('Construction blue', BLUE, emission=1.55)]
        outside = self.finish('Weathered cedar', (0.55, .282, .119, 1), (.255, .11, .05, 1), (16,16,1.5))
        inside = self.finish('Warm lime plaster', (.79,.74,.62,1))
        floor = self.finish('Quarter sawn oak', (.58,.38,.24,1), (.28,.15,.082,1), (16,.8,8))
        slab = self.finish('Low limestone plinth', (.54,.50,.43,1), (.37,.33,.26,1), (1.3,1.3,1.3))
        frame = self.finish('Dark bronze fenestration', (.072,.053,.038,1), metallic=.48)
        roof = self.finish('Graphite standing seam', (.046,.081,.089,1), (.026,.046,.055,1), (2,6,3), roughness=.39, metallic=.58)
        seam = self.finish('Graphite seam ridge', (.028,.047,.052,1), roughness=.41, metallic=.42)
        glass = material('Low-e glass', (.47,.67,.70,1), .24)
        glass.surface_render_method = 'BLENDED'
        self.window_glass = glass
        nodes, links = glass.node_tree.nodes, glass.node_tree.links
        blend = nodes.new('ShaderNodeMixShader')
        blend.inputs[0].default_value = .13
        links.new(nodes.new('ShaderNodeBsdfTransparent').outputs[0], blend.inputs[1])
        links.new(nodes.get('Principled BSDF').outputs[0], blend.inputs[2])
        links.new(blend.outputs[0], nodes.get('Material Output').inputs['Surface'])
        if self.court:
            a,b,c,d = self.court
            spans = [(x0,y0,a,y1),(c,y0,x1,y1),(a,y0,c,b),(a,d,c,y1)]
            patio = box('Open courtyard paving', self.court, -.035, .04, slab)
            self.visibility(patio, start=2.94)
        else:
            spans = [self.footprint]
        for rect in spans:
            ceiling = box('Plaster soffit', rect, self.top-.015, self.top+.013, inside)
            self.visibility(ceiling, start=12.48)
            # Keep the original linework visible in front of the moving floor sweep.
            left, bottom, right, upper = rect
            sections = max(1, round((right-left)/self.width*28))
            for j in range(sections):
                a = mix(left, right, j/sections)
                b = mix(left, right, (j+1)/sections)
                piece = (a, bottom, b, upper)
                arrival = 2.80 + 2.38*((a+b)/2-x0)/self.width
                plinth = box('Grounded plinth', piece, -.062, .022, slab)
                self.visibility(plinth, start=arrival)
                deck = box('Continuous floor', piece, .022, FLOOR_Z, floor)
                self.visibility(deck, start=arrival)
        for step in range(44):
            cut = x0 + (x1-x0)*step/44
            if self.court and self.court[0] <= cut <= self.court[2]:
                ys = [(y0,self.court[1]),(self.court[3],y1)]
            else:
                ys = [(y0,y1)]
            stripes = [((cut,y_start,cut+.127*u,y_end), .069, .080) for y_start,y_end in ys]
            stripe = boxes('Floor plan activation', stripes, self.neon[0])
            self.visibility(stripe, 2.38 + step*.057, 3.39 + step*.057)
        for wall in self.plan.get('walls', []):
            x,y = middle(wall)
            progress = .65*(x-x0)/self.width + .35*(y-y0)/self.depth
            start = 3.91 + 3.2*progress
            obj = box('CAD wall', wall, FLOOR_Z, self.top, inside, .016*u)
            obj.data.materials.append(outside)
            tolerance = .042*u
            outer = [wall[1] <= y0+tolerance, wall[2] >= x1-tolerance,
                     wall[3] >= y1-tolerance, wall[0] <= x0+tolerance]
            for j, exposed in enumerate(outer, start=2):
                if exposed:
                    obj.data.polygons[j].material_index = 1
            self.scan(obj, wall, start, start+1.05, self.neon[1 if progress < .55 else 2])
        for window in self.plan.get('glazing', []):
            x,y = middle(window)
            start = 5.45 + 1.78*(x-x0)/self.width + .46*(y-y0)/self.depth
            self.glazing(window, frame, glass, start, start+.86)
        self.roof(roof, seam, self.neon)
        if self.args.demo_furniture:
            self.demo_furniture()

    def soft(self, name, x, y, w, d, h, z, mat, bevel):
        return box(name, (x-w/2, y-d/2, x+w/2,y+d/2), z, z+h, mat, bevel)

    def demo_furniture(self):
        cloth = self.finish('Tobacco linen', (.34,.18,.097,1), (.24,.12,.065,1), (23,23,23))
        rust = self.finish('Rust and ochre cushions', (.54,.215,.075,1))
        pillow = self.finish('Natural linen cushions', (.69,.60,.44,1))
        rug = self.finish('Light woven rug', (.67,.59,.47,1), (.59,.46,.35,1), (24,34,10))
        timber = self.finish('Solid walnut furniture', (.32,.166,.081,1), (.16,.08,.039,1), (17,.9,6))
        ceramics = self.finish('Oatmeal ceramics', (.57,.52,.40,1))
        dark = self.finish('Blackened steel furniture', (.038,.042,.036,1))
        furnishings = []
        furnishings.append(self.soft('Flatwoven rug', 9.75, 6.91, 2.78, 2.55, .024, .068, rug, .017))
        furnishings.append(self.soft('Sofa base', 9.87, 8.03, 2.53,.82,.30,.117,cloth,.105))
        furnishings.append(self.soft('Sofa back', 9.87, 8.34, 2.53,.23,.66,.22,cloth,.095))
        for x in (8.68,11.06):
            furnishings.append(self.soft('Sofa arm',x,8.02,.20,.80,.40,.28,cloth,.073))
            for y in (7.79,8.29):
                furnishings.append(self.soft('Sofa foot',x,y,.087,.087,.09,.066,timber,.014))
        for i,x in enumerate((9.12,9.86,10.60)):
            furnishings.append(self.soft('Seat cushion',x,7.93,.72,.59,.16,.365,cloth,.065))
            cushion = self.soft('Loose linen cushion',x,8.16,.45,.22,.43,.48,rust if i == 1 else pillow,.092)
            furnishings.append(cushion)
        furnishings.append(self.soft('Low walnut table', 9.72,6.69,1.47,.70,.115,.377,timber,.14))
        for x in (9.14,10.30):
            furnishings.append(self.soft('Walnut table trestle',x,6.70,.083,.53,.33,.068,timber,.022))
        furnishings.append(self.soft('Architecture book',9.90,6.70,.30,.25,.032,.494,ceramics,.008))
        furnishings.append(self.soft('Reading bench', 11.43, 6.52, .41, 1.07,.32,.076,timber,.071))
        furnishings.append(self.soft('Courtyard sideboard', 8.40,3.12,.47,1.14,.63,.076,timber,.045))
        furnishings.append(self.soft('Ceramic on sideboard', 8.4,3.24,.21,.23,.21,.704,ceramics,.08))
        furnishings.append(self.soft('Entrance console', 10.28, 2.77, 1.35,.36,.62,.076,timber,.028))
        furnishings.append(self.soft('Entrance console pull',10.70,2.963,.21,.025,.028,.584,dark,.005))
        for obj in furnishings:
            self.visibility(obj, start=14.44)
        self.area('Living room bounce', (9.75,6.65,self.top-.24), (9.5,7.02,.57), 132, 2.5, (1,.83,.61))
        self.area('Pool reflected light', (6.2,4.4,2.72), (5.2,4.52,1.08), 48, 2, (1,.78,.52))
        self.area('Cove illumination', (9.7,4.34,2.5), (9.94,3.12,.77), 82, 1.65, (1,.81,.57))
        self.courtyard_details(timber, dark, ceramics)

    def courtyard_details(self, timber, charcoal, ceramic):
        water = material('Still water', (.023,.105,.093,1), .15, .36)
        stone = material('Slate curb', (.19,.174,.147,1), .75)
        brass = material('Brass hardware', (.66,.39,.105,1), .29, .73)
        linen = material('Linen lamp', (.91,.73,.45,1), .48, emission=.67)
        leaves = material('Water lily leaves', (.148,.265,.081,1), .55)
        # Keep the reflecting pool and the open door leaf outside the camera path.
        for name, rect, low, high, surface in [
                ('Shallow pool surround',(4.47,3.36,5.81,5.40),.055,.162,stone),
                ('Water mirror',(4.53,3.42,5.75,5.34),.162,.172,water),
                ('Bench beyond courtyard',(3.48,3.90,3.86,5.10),.12,.46,timber),
                ('Sideboard',(6.96,8.25,8.24,8.79),.07,.81,timber),
                ('Sideboard slab',(6.91,8.22,8.26,8.8),.81,.87,ceramic),
                ('Reading nook',(8.00,6.15,8.42,7.52),.12,.34,timber),
                ('Open door bottom rail',(7.51,5.01,8.44,5.06),.08,.12,charcoal),
                ('Open door top rail',(7.51,5.01,8.44,5.06),2.40,2.44,charcoal),
                ('Open glazed leaf',(7.55,5.029,8.42,5.039),.12,2.40,self.window_glass),
                ('Open door stile',(8.40,5.01,8.44,5.06),.08,2.44,charcoal),
                ('Door pull',(8.29,4.965,8.315,4.995),.91,1.65,brass)]:
            obj = box(name, rect, low, high, surface, .004)
            self.visibility(obj, start=13.76)
        planks = []
        for i in range(19):
            y = 3.16+i*.146
            x = 5.82 if 3.30 < y+.073 < 5.51 else 4.32
            planks.append(((x,y,7.49,y+.142), .045,.079))
        self.visibility(boxes('Deck courses', planks, timber), start=13.80)
        for i in range(6):
            x = 4.68 + .31*(i%3)
            y = 4.56 + .33*(i//3) + self.rng.uniform(-.105,.105)
            bpy.ops.mesh.primitive_cylinder_add(vertices=15, radius=self.rng.uniform(.085,.137),
                                                depth=.006, location=(x,y,.178))
            pad = bpy.context.object
            pad.name = 'Lily pad'
            pad.data.materials.append(leaves)
            self.visibility(pad, start=13.88)
        for x, y in [(8.12,6.43),(8.12,7.04),(9.77,6.28)]:
            wire = box('Pendant drop',(x-.007,y-.007,x+.007,y+.007),2.14,3.04,charcoal)
            self.visibility(wire, start=14.22)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=.146, location=(x,y,2.13))
            globe = bpy.context.object
            globe.name = 'Opal pendant'
            globe.scale.z = .83
            globe.data.materials.append(linen)
            self.visibility(globe, start=14.22)
        slats = []
        for i in range(12):
            x = 10.82+i*.081
            slats.append(((x,8.759,x+.051,8.813),.067,2.88))
        for i in range(6):
            x = 4.35+i*.091
            slats.append(((x,3.149,x+.052,3.177),.067,2.88))
        self.visibility(boxes('Timber fins', slats, timber), start=14.02)
        bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=.193, radius2=.257,
                                        depth=.42, location=(8.16,8.17,.277))
        pot = bpy.context.object
        pot.name = 'Stoneware planter'
        pot.data.materials.append(ceramic)
        self.visibility(pot, start=14.22)
        for i in range(14):
            angle = i * 2.40
            outward = Vector((math.cos(angle),math.sin(angle),0))
            side = Vector((-math.sin(angle),math.cos(angle),0))
            foot = Vector((8.16,8.17,.47))
            mid = foot + .19*outward + Vector((0,0,.39+.027*i))
            tip = foot + (.42-.008*i)*outward + Vector((0,0,.31+.041*i))
            leaf = prism_mesh('Plant leaf', [foot,mid+side*.092,tip,mid-side*.092,mid+Vector((0,0,.055))],
                              [(0,1,4),(1,2,4),(2,3,4),(3,0,4)], leaves)
            self.visibility(leaf, start=14.22)

    def growth(self, name, location, height, canopy, tree_bark, leaf_mats, start):
        x,y = location
        r = self.rng
        parent = bpy.data.objects.new(name, None)
        bpy.context.collection.objects.link(parent)
        parent.location = (x,y,-.07 if name != 'Courtyard maple' else .05)
        def cylinder(tag, a, b, radius):
            delta = Vector(b)-Vector(a)
            bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=radius, radius2=radius*.68,
                                            depth=delta.length, location=(Vector(a)+Vector(b))/2)
            obj = bpy.context.object
            obj.name, obj.parent = tag, parent
            obj.rotation_euler = delta.to_track_quat('Z','Y').to_euler()
            obj.data.materials.append(tree_bark)
        forks = []
        trunk_base = (0,0,0)
        trunk_end = (.10*height,.04*height,height*.80)
        cylinder('Tree trunk', trunk_base, trunk_end, height*.028)
        for i in range(6):
            angle = math.tau*i/6 + r.uniform(-.23,.23)
            radius = canopy*r.uniform(.27,.63)
            joint = (.055*height,.024*height,height*r.uniform(.52,.75))
            tip = (math.cos(angle)*radius, math.sin(angle)*radius,height*r.uniform(.66,.92))
            cylinder('Tree branch', joint, tip, height*r.uniform(.009,.015))
            forks.append(tip)
        forks.append((.13*height,.04*height,height*.95))
        # A single mesh per canopy keeps the leaf animation inexpensive.
        leaf_vertices, leaf_faces, leaf_colors = [], [], []
        in_court = name == 'Courtyard maple'
        for fork in forks:
            for i in range(7):
                angle = math.tau*i/7 + r.uniform(-.24,.24)
                tip = Vector(fork) + canopy*Vector((.37*math.cos(angle),.37*math.sin(angle),r.uniform(-.06,.29)))
                if in_court:
                    cylinder('Maple twig', fork, tip, height*.004)
                for _ in range(66 if in_court else 30):
                    seed = Vector((r.gauss(0,.16),r.gauss(0,.16),r.gauss(0,.125)))
                    center = tip + canopy*seed
                    azimuth = r.random()*math.tau
                    span = r.uniform(.044,.104) if in_court else r.uniform(.082,.165)
                    along = Vector((math.cos(azimuth),math.sin(azimuth),r.uniform(-.92,.59))) * span * canopy
                    across = Vector((-math.sin(azimuth),math.cos(azimuth),r.uniform(-.45,.65))) * span * canopy*.62
                    index = len(leaf_vertices)
                    leaf_vertices.extend([center-along, center+across, center+along, center-across])
                    leaf_faces.append((index,index+1,index+2,index+3))
                    leaf_colors.append(r.randrange(len(leaf_mats)))
        crown = prism_mesh('Maple leaves' if in_court else 'Canopy', leaf_vertices, leaf_faces, leaf_mats[0])
        crown.parent = parent
        for mat in leaf_mats[1:]:
            crown.data.materials.append(mat)
        crown.data.polygons.foreach_set('material_index', leaf_colors)
        self.scale(parent,start,start+.8,.001)
        for obj in parent.children:
            self.visibility(obj,start=start)

    def landscape(self):
        u = self.unit
        forest = material('Meadow tree bark', (.11,.061,.029,1), .88)
        leaf = [material('Meadow tree leaves', clr, .76) for clr in (
            (.10,.16,.045,1),(.19,.25,.072,1),(.25,.29,.09,1))]
        if self.court:
            a,b,c,d = self.court
            pebbles = self.finish('Courtyard gravel bed', (.32,.27,.16,1), (.20,.16,.093,1), (13,13,9))
            bed = box('Courtyard planting bed', (a+.12*u,b+.12*u,a+(c-a)*.46,b+(d-b)*.52), .04,.082,pebbles,.018*u)
            self.visibility(bed, start=13.17)
            maple = [material('Autumn maple foliage', clr, .67) for clr in (
                (.44,.025,.007,1),(.62,.086,.015,1),(.19,.008,.004,1),(.38,.026,.009,1))]
            self.growth('Courtyard maple', (a+(c-a)*.213,b+(d-b)*.411),
                        min(self.top*.99,(c-a)*.88), min((c-a)*.213,(d-b)*.213),forest,maple,13.48)
        for index, (dx,dy,height,width) in enumerate([
            (-8.8,5.3,4,1.6),(-5.7,8.9,5.2,1.9),(-1.9,9.0,3.8,1.3),(4.6,9.2,4.9,1.8),
            (8.5,5.8,4.0,1.4),(11.4,1.2,5.4,1.76),(10,-6.4,3.7,1.35),(-8.4,-5.9,4.5,1.6),
            (-12.6,12.1,5.9,2.2),(9.4,14.9,6.75,2.4),(-1.7,17,5.2,1.8)]):
            self.growth('Landscape tree', (self.center[0]+dx*u,self.center[1]+dy*u),height*u,width*u,
                        forest,leaf,14.72+index*.066)
        walk = material('Pale drive pavers', (.48,.44,.37,1),.8)
        if self.args.demo_furniture:
            for index in range(8):
                x = self.footprint[2] + .55 + index*.63
                y = 2.39 + index*.065
                tile = self.soft('Entry path paver', x,y,.44,.91,.098,-.073,walk,.067)
                self.visibility(tile, start=14.84+index*.056)

    def blocked(self, start, end, margin):
        barriers = self.plan.get('walls', []) + self.plan.get('glazing', [])
        for i in range(25):
            t = i/24
            x,y = mix(start[0],end[0],t),mix(start[1],end[1],t)
            if any(a-margin<x<c+margin and b-margin<y<d+margin for a,b,c,d in barriers):
                return True
        return False

    def door_route(self, bounds, outward):
        a,b,c,d = bounds
        directions = [(0,-1,b,1),(1,0,c,0),(0,1,d,1),(-1,0,a,0)]
        margin = .18*self.unit
        for door in self.plan.get('doors', []):
            xy = middle(door)
            for dx,dy,edge,axis in directions:
                if not door[axis]-.15*self.unit <= edge <= door[axis+2]+.15*self.unit:
                    continue
                if not a-margin <= xy[0] <= c+margin or not b-margin <= xy[1] <= d+margin:
                    continue
                if door[(axis+1)%2+2]-door[(axis+1)%2] < .66:
                    continue
                side = (dx,dy) if outward else (-dx,-dy)
                def along(distance):
                    return xy[0]+side[0]*distance, xy[1]+side[1]*distance
                inside = along(1.45*self.unit)
                start = along(-.55*self.unit)
                if not self.blocked(start,inside,margin):
                    return start,inside,side
        return None

    def camera(self):
        data = bpy.data.cameras.new('Plan-to-house lens')
        obj = bpy.data.objects.new(data.name, data)
        bpy.context.collection.objects.link(obj)
        self.scene.camera = obj
        obj.rotation_mode = 'QUATERNION'
        cx,cy = self.center
        ax,ay = self.anchor
        u = self.unit
        eye = min(1.58, self.top*.58)
        def relative(x,y,z):
            return cx+x*u,cy+y*u,z*u
        target = relative(0,0,.4)
        def orbit(t, angle, radius, z, height, lens):
            radians = math.radians(angle)
            offset = (radius*math.sin(radians), -radius*math.cos(radians), z)
            return (t, relative(*offset), relative(0,0,height), lens)
        timeline = [
            orbit(0, 0, .05, 21.2, 0, 40),
            orbit(1.3, 0, .12, 24.6, 0, 40),
            orbit(2.0, -13, 3.7, 25, .12, 39),
            orbit(3.0, -46, 9.4, 23.2, .17, 38),
            orbit(4.2, -87, 14.9, 18.8, .42, 37),
            orbit(5.4, -126, 16.5, 17.6, .88, 36),
            orbit(6.6, -161, 16.8, 17.5, 1.14, 36),
            orbit(7.8, -193, 17.2, 17.4, 1.18, 36),
            orbit(9.0, -224, 17.8, 17.3, 1.35, 36),
            orbit(10.2, -253, 18.3, 16.9, 1.43, 36),
            orbit(11.6, -281, 18.5, 16.0, 1.48, 36),
            orbit(12.8, -302, 18.7, 15.3, 1.50, 36),
            orbit(13.65, -311, 18.7, 15.2, 1.50, 36),
            orbit(14.65, -312, 18.7, 15.2, 1.50, 36),
            orbit(16.25, -312, 18.7, 15.2, 1.50, 36),
        ]
        if self.court:
            route = self.door_route(self.court, True)
            if route:
                start,inside,unit_dir = route
            else:
                start,inside,unit_dir = self.anchor,self.anchor,(1,0)
            dx,dy = unit_dir
            if self.args.demo_furniture and route:
                timeline += [
                    (17.15, (15.18,-4.28,11.82), (5.76,4.47,2.01), 36),
                    (18.50, (8.18,1.88,6.72), (5.61,4.35,1.80), 34),
                    (19.20, (6.34,3.55,5.14), (5.84,4.45,.80), 31),
                    (19.76, (6.00,4.06,3.85), (6.03,4.84,.57), 28),
                    (20.31, (6.08,4.37,2.43), (6.94,4.88,1.04), 26),
                    (20.97, (6.72,4.53,1.68), (8.83,5.23,1.28), 25),
                    (21.81, (7.81,4.54,eye), (10.48,6.29,1.22), 25),
                    (22.65, (8.91,4.61,eye), (10.07,7.20,1.09), 25),
                    (23.58, (10.12,4.53,eye), (9.89,7.62,1.09), 25),
                    (24.48, (10.88,4.07,eye), (7.12,6.41,1.29), 26),
                    (25.48, (11.00,3.74,eye), (6.00,4.39,1.29), 26),
                    (28, (11.00,3.74,eye), (6.00,4.39,1.29), 26),
                ]
            else:
                timeline += [
                    (18.55, (ax+1.8*u,ay-1.6*u,self.top+5.0*u),(ax,ay,1.07),36),
                    (19.25, (*start,self.top+2.35*u),(start[0]+.22*dx,start[1]+.22*dy,1.05),34),
                    (20.5, (*start,eye+.32),(start[0]+2*dx,start[1]+2*dy,1.16),28),
                ]
                if route:
                    look = (inside[0]+2*dx, inside[1]+2*dy, 1.24)
                    timeline += [(22.9,(*inside,eye),look,27),(25.1,(*inside,eye),(ax,ay,1.33),27),
                                 (28,(*inside,eye),(ax,ay,1.33),27)]
                else:
                    timeline += [(23,(*start,eye),(ax+2,ay,1.2),27),(26,(*start,eye),(ax-1,ay+1,1.4),27),
                                 (28,(*start,eye),(ax-1,ay+1,1.4),27)]
        else:
            route = self.door_route(self.footprint, False)
            if route:
                start,inside,unit_dir = route
                dx,dy = unit_dir
                far = (start[0]-4*u*dx,start[1]-4*u*dy)
                target = (inside[0]+1.5*dx,inside[1]+1.5*dy,1.22)
                timeline += [(19.2,(*far,3.15*u),(*start,1.45),34),(21.2,(*start,eye),target,27),
                             (24.1,(*inside,eye),target,27),(28,(*inside,eye),target,27)]
            else:
                timeline += [(20.0,relative(-2.3,10.3,7.7),target,43),(25,relative(-7.4,10.8,6.8),target,44),
                             (28,relative(-7.8,11.2,6.7),target,44)]
        self.animate_camera(obj,data,timeline)

    def animate_camera(self, camera, data, timeline):
        prev = Quaternion()
        def velocity(values, i):
            if i == 0 or i == len(values)-1 or values[i+1] == values[i] or values[i-1] == values[i]:
                return values[i] * 0
            return (values[i+1]-values[i-1])/(timeline[i+1][0]-timeline[i-1][0])
        def sample(values, i, t):
            dt = timeline[i+1][0]-timeline[i][0]
            return (2*t**3-3*t*t+1)*values[i]+(t**3-2*t*t+t)*dt*velocity(values,i) + (
                -2*t**3+3*t*t)*values[i+1]+(t**3-t*t)*dt*velocity(values,i+1)
        positions = [Vector(pose[1]) for pose in timeline]
        targets = [Vector(pose[2]) for pose in timeline]
        for i, (a,b) in enumerate(zip(timeline,timeline[1:])):
            for frame in range(self.frame(a[0]), self.frame(b[0])+1):
                span = self.frame(b[0])-self.frame(a[0])
                f = (frame-self.frame(a[0]))/max(1,span)
                camera.location = sample(positions,i,f)
                # Interpolate view directions, since opposing targets can cross the lens position.
                view_a = (Vector(a[2])-Vector(a[1])).to_track_quat('-Z','Y')
                view_b = (Vector(b[2])-Vector(b[1])).to_track_quat('-Z','Y')
                if a[0] < 2:
                    # Lock drawing orientation near the top-down singularity.
                    rotation = view_a.slerp(view_b, smooth(f))
                elif a[0] < 16.25 or (self.args.demo_furniture and self.court):
                    # Track the actual interpolated focal point throughout the orbit.
                    # This keeps the opening centred during the fast change of scale.
                    rotation = (sample(targets,i,f)-camera.location).to_track_quat('-Z','Y')
                else:
                    rotation = view_a.slerp(view_b,smooth(f))
                if rotation.dot(prev) < 0:
                    rotation.negate()
                camera.rotation_quaternion = rotation
                prev = rotation.copy()
                data.lens = mix(a[3],b[3],smooth(f))
                camera.keyframe_insert(data_path='location',frame=frame)
                camera.keyframe_insert(data_path='rotation_quaternion',frame=frame)
                data.keyframe_insert(data_path='lens',frame=frame)

    def build(self):
        self.lighting()
        self.terrain()
        self.drawing()
        self.building()
        self.landscape()
        self.camera()
        for name, sec in [('Plan',0),('Floor activation',2.4),('Rising walls',3.8),('Roof assembly',8.6),
                          ('Material reveal',13.54),('Finished exterior',16.25),('Entrance',20.5),('Hold',25.48)]:
            self.scene.timeline_markers.new(name,frame=self.frame(sec))
        output = self.args.output.resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        frames = self.args.frames.resolve() if self.args.frames else output.parent/(output.stem+'-frames')
        frames.mkdir(parents=True, exist_ok=True)
        if frames.is_relative_to(output.parent):
            self.scene.render.filepath = '//' + (frames/'frame_').relative_to(output.parent).as_posix()
        else:
            self.scene.render.filepath = str(frames/'frame_')
        self.scene.frame_set(1)
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type == 'VIEW_3D':
                    area.spaces.active.region_3d.view_perspective = 'CAMERA'
                    area.spaces.active.overlay.show_overlays = False
                    area.spaces.active.shading.color_type = 'MATERIAL'
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(output))
        print(f'Film project {output} / frames {frames} / frame count {self.scene.frame_end}')


def main():
    args = arguments()
    with args.plan.open(encoding='utf-8') as source:
        plan = json.load(source)
    Film(plan,args).build()


if __name__ == '__main__':
    main()

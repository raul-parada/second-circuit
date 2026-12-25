"""Export the supplied uncompressed draw.io documents as SVGs and vector PDFs.

The SVG stage handles only the simple mxGraph objects used here (rectangles,
ellipses, plain labels, manual polylines, arrowheads, absolute geometry and
relative ports). For arbitrary changes use diagrams.net's own export.
Dependencies: Python 3.9+, Inkscape 1.2+, Arial or Liberation Sans.
"""
from pathlib import Path
import math
import os
import subprocess
import sys
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parent
SVG = 'http://www.w3.org/2000/svg'
ET.register_namespace('', SVG)


def draw(elem, tag, **attrs):
    return ET.SubElement(elem, f'{{{SVG}}}'+tag,
                         {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def xy(el):
    return (float(el.get('x', 0)), float(el.get('y', 0)))


def style(cell):
    style = dict(v.split('=', 1) for v in cell.get('style', '').split(';') if '=' in v)
    if style.get('html') == '1' or style.get('rotation', '0') != '0':
        raise ValueError(f'Unsupported text or rotation in {cell.get("id")}. Use diagrams.net to export.')
    return style


def points(coords):
    return ' '.join(f'{x:.4f},{y:.4f}' for x, y in coords)


def stroke_options(s):
    width = float(s.get('strokeWidth', 1))
    attrs = dict(stroke=s.get('strokeColor', '#000000'), stroke_width=width)
    if s.get('dashed') == '1':
        attrs['stroke_dasharray'] = ' '.join(
            str(width*float(d)) for d in s.get('dashPattern', '3 3').split())
    return attrs


def vertex(group, box, s, label):
    x, y, w, h = box
    shape = s.get('shape', 'rectangle')
    params = dict(fill=s.get('fillColor', '#ffffff'), **stroke_options(s))
    if shape == 'ellipse':
        draw(group, 'ellipse', cx=x+w/2, cy=y+h/2, rx=w/2, ry=h/2, **params)
    elif shape == 'rectangle':
        if params['fill'] != 'none' or params['stroke'] != 'none':
            draw(group, 'rect', x=x, y=y, width=w, height=h, **params)
    else:
        raise ValueError(f'Unsupported shape {shape}. Export in diagrams.net.')
    if not label:
        return
    size = int(s['fontSize'])
    align = s.get('align', 'center')
    xpos, anchor = {'left': (x, 'start'), 'center': (x+w/2, 'middle'),
                    'right': (x+w, 'end')}[align]
    lines = label.split('\n')
    step = size * 1.18
    baseline = y + h/2 + size*.347 - step*(len(lines)-1)/2
    for i, line in enumerate(lines):
        text = draw(group, 'text', x=xpos, y=round(baseline+i*step, 4),
                    text_anchor=anchor, font_family=s['fontFamily']+', Liberation Sans, sans-serif',
                    font_size=size, font_weight='bold' if int(s.get('fontStyle', '0')) & 1 else 'normal',
                    fill=s.get('fontColor', '#000000'))
        text.text = line


def edge(group, cell, boxes, s):
    geom = cell.find('mxGeometry')

    def port(endpoint, direction):
        if endpoint in cell.attrib:
            x, y, w, h = boxes[cell.get(endpoint)]
            return (x+w*float(s[direction+'X'])+float(s.get(direction+'Dx', 0)),
                    y+h*float(s[direction+'Y'])+float(s.get(direction+'Dy', 0)))
        return xy(geom.find(f"mxPoint[@as='{endpoint}Point']"))

    path = [port('source', 'exit')]
    path.extend(xy(q) for q in geom.findall('./Array/mxPoint'))
    path.append(port('target', 'entry'))
    arrow = s.get('endArrow', 'none')
    if arrow != 'none':
        if arrow not in ('block', 'open'):
            raise ValueError('Export unsupported heads in diagrams.net.')
        x, y = path[-1]
        dx, dy = x-path[-2][0], y-path[-2][1]
        norm = math.hypot(dx, dy)
        length = float(s.get('endSize', 7)) + float(s.get('strokeWidth', 1))*1.5
        dx, dy = dx*length/norm, dy*length/norm
        head = [(x-dx+dy/2, y-dy-dx/2), (x, y), (x-dx-dy/2, y-dy+dx/2)]
        if arrow == 'block':
            path[-1] = (x-.75*dx, y-.75*dy)
            draw(group, 'polygon', points=points(head), fill=s['strokeColor'])
        else:
            draw(group, 'polyline', points=points(head), stroke=s['strokeColor'],
                 stroke_width=s['strokeWidth'], fill='none')
    draw(group, 'polyline', points=points(path), fill='none', **stroke_options(s))


def export(path):
    doc = ET.parse(path)
    model = doc.find('./diagram/mxGraphModel')
    if model is None or len(doc.findall('./diagram')) != 1:
        raise ValueError('Expected one uncompressed page. For compressed files use diagrams.net.')
    w, h = (float(model.attrib['page'+q]) for q in ('Width', 'Height'))
    cells = model.findall('./root/mxCell')
    boxes = {}
    seen = set()
    for c in cells:
        key = c.get('id')
        assert key not in seen, key
        seen.add(key)
        if c.get('vertex') == '1':
            g = c.find('mxGeometry')
            box = (*xy(g), float(g.attrib['width']), float(g.attrib['height']))
            x, y, width, height = box
            assert 0 <= x < x+width <= w and 0 <= y < y+height <= h, key
            boxes[key] = box
    canvas = ET.Element(f'{{{SVG}}}svg', width='150mm', height=f'{150*h/w:g}mm',
                        viewBox=f'0 0 {w:g} {h:g}', version='1.1')
    draw(canvas, 'title').text = doc.find('diagram').get('name')
    draw(canvas, 'rect', x=0, y=0, width=w, height=h, fill=model.get('background', 'white'))
    edges = 0
    for c in cells:
        key = c.get('id')
        if key in ['0', '1']:
            continue
        if c.get('parent') != '1':
            raise ValueError('Export nested groups directly in diagrams.net.')
        group = draw(canvas, 'g', id=key)
        if key in boxes:
            vertex(group, boxes[key], style(c), c.get('value', ''))
        elif c.get('edge') == '1':
            edge(group, c, boxes, style(c))
            edges += 1
        else:
            raise ValueError('Unrecognised object '+key)
    ET.indent(canvas, space='  ')
    svg, pdf = path.with_suffix('.svg'), path.with_suffix('.pdf')
    ET.ElementTree(canvas).write(svg, encoding='utf-8', xml_declaration=True)
    subprocess.run([os.environ.get('INKSCAPE', 'inkscape'), str(svg), '--export-area-page',
                    '--export-type=pdf', f'--export-filename={pdf}'], check=True)
    print(f'{path.name}  {len(boxes)} vertices, {edges} edges, 150 x {150*h/w:g} mm')


if __name__ == '__main__':
    files = [Path(p).resolve() for p in sys.argv[1:]]
    for path in files or [BASE / (stem + '.drawio') for stem in ('architecture', 'correction', 'study_flow')]:
        export(path)

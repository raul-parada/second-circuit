"""Recreate the three uncompressed, editable draw.io documents from their specifications.

Python 3.9+. Run this only to restore the baseline. For ordinary edits, change the
.drawio files in diagrams.net, then call render_drawio.py or export there directly.
"""
from pathlib import Path
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parent
INK, EDGE, LIGHT, WHITE = '#191919', '#343434', '#EAEAEA', '#FFFFFF'
TOP, BOTTOM = (.5, 0), (.5, 1)


def fmt(n):
    return f'{n:.8f}'.rstrip('0').rstrip('.')


def style(**kwargs):
    return ''.join(f'{key}={value};' for key, value in kwargs.items())


class Page:
    """A single page of mxGraph shapes. Coordinates are in native diagram units."""

    def __init__(self, stem, title, height):
        self.stem = stem
        self.xml = ET.Element('mxfile', host='app.diagrams.net', compressed='false')
        diagram = ET.SubElement(self.xml, 'diagram', id=stem, name=title)
        model = ET.SubElement(diagram, 'mxGraphModel', grid='1', gridSize='5',
                              guides='1', tooltips='1', connect='1', arrows='1',
                              fold='1', page='1', pageScale='1', pageWidth='1000',
                              pageHeight=str(height), math='0', shadow='0',
                              background=WHITE)
        self.root = ET.SubElement(model, 'root')
        ET.SubElement(self.root, 'mxCell', id='0')
        ET.SubElement(self.root, 'mxCell', id='1', parent='0')
        self.boxes = {}

    def box(self, key, x, y, w, h, text='', *, shape='rectangle', size=19, bold=False,
            stroke=EDGE, thick=1.6, fill=WHITE, ink=INK, dash=False, align='center'):
        self.boxes[key] = (x, y, w, h)
        props = style(shape=shape, rounded=0, html=0, whiteSpace='nowrap',
                      fillColor=fill, strokeColor=stroke, strokeWidth=thick,
                      dashed=int(dash), dashPattern='4 3', fontColor=ink,
                      fontFamily='Arial', fontSize=size, fontStyle=int(bold),
                      align=align, verticalAlign='middle', spacing=0, shadow=0)
        obj = ET.SubElement(self.root, 'mxCell', id=key, parent='1', value=text,
                           vertex='1', style=props)
        ET.SubElement(obj, 'mxGeometry', x=fmt(x), y=fmt(y), width=fmt(w),
                      height=fmt(h), **{'as': 'geometry'})
        return key

    def label(self, key, x, y, w, h, text, **opts):
        self.box(key, x, y, w, h, text, stroke='none',
                 fill=opts.pop('fill', 'none'), **opts)

    def edge(self, key, start, end, *, exit=BOTTOM, enter=TOP, bends=(),
             arrow='block', dash=False, stroke=EDGE, thick=1.8):
        """Endpoints can be vertex IDs + named ports, or absolute (x,y) coordinates."""
        args = {}
        if isinstance(start, str):
            args['source'] = start
        if isinstance(end, str):
            args['target'] = end
        props = style(edgeStyle='none', noEdgeStyle=1, rounded=0, html=0,
                      strokeColor=stroke, strokeWidth=thick, endArrow=arrow,
                      endFill=1, endSize=7, startArrow='none',
                      dashed=int(dash), dashPattern='4 3', exitX=fmt(exit[0]),
                      exitY=fmt(exit[1]), exitDx=0, exitDy=0, exitPerimeter=0,
                      entryX=fmt(enter[0]), entryY=fmt(enter[1]), entryDx=0,
                      entryDy=0, entryPerimeter=0)
        obj = ET.SubElement(self.root, 'mxCell', id=key, parent='1', edge='1',
                           style=props, **args)
        geom = ET.SubElement(obj, 'mxGeometry', relative='1', **{'as': 'geometry'})
        for kind, point in [('sourcePoint', start), ('targetPoint', end)]:
            if not isinstance(point, str):
                ET.SubElement(geom, 'mxPoint', x=fmt(point[0]), y=fmt(point[1]),
                              **{'as': kind})
        if bends:
            points = ET.SubElement(geom, 'Array', **{'as': 'points'})
            for x, y in bends:
                ET.SubElement(points, 'mxPoint', x=fmt(x), y=fmt(y))

    def line(self, key, a, b, **opts):
        self.edge(key, a, b, arrow='none', **opts)

    def save(self):
        tree = ET.ElementTree(self.xml)
        ET.indent(tree, space='  ')
        tree.write(BASE / (self.stem + '.drawio'), encoding='utf-8', xml_declaration=True)


def architecture():
    p = Page('architecture', 'D1 and D0', 658)
    for x, design, title in [(0, 'd1', 'D1 — Shared, versioned decision record'),
                             (500, 'd0', 'D0 — Independent derivation')]:
        p.box(design+'-panel', x+4, 4, 492, 650, fill='#FAFAFA',
              stroke='#B1B1B1', thick=1.2)
        p.box(design+'-title', x+4, 4, 492, 48, title, size=22, bold=True,
              fill=EDGE, stroke=EDGE, ink=WHITE, thick=1.2)
        p.box(design+'-inputs', x+97, 78, 306, 68,
              'Confirmed inputs\nand decision rules', size=20)
        for cx, name in [(88, 'Summary'), (250, 'Outcome'), (412, 'Explanation')]:
            p.box(design+'-'+name, x+cx-73, 441, 146, 65, name+'\nview', size=20)
        p.box(design+'-review', x+15, 544, 470, 94, dash=True,
              stroke='#616161', thick=1.4)
        p.label(design+'-prompt', x+23, 549, 454, 26, 'Review question',
                size=19, bold=True)
        question = ('Does the shared contract simplify consistency\n'
                    'while introducing coordination obligations?') if x == 0 else (
                    'How are rule changes and input corrections\n'
                    'propagated consistently to all three components?')
        p.label(design+'-question', x+20, 575, 460, 54, question, size=19)
    p.box('service', 82, 179, 336, 68, 'Decision service\nDerives outcome and reasons',
          size=20)
    p.box('record', 54, 280, 392, 121, fill=LIGHT)
    p.label('record-name', 55, 282, 390, 35, 'DecisionRecord', size=20, bold=True)
    p.line('record-rule', (54, 318), (446, 318), thick=1.25)
    p.label('record-attributes', 55, 320, 390, 78,
            'inputRevision · ruleVersion\noutcomeCode · reasonCodes\n'
            'unknownFields · limitations', size=19)
    p.edge('d1-in', 'd1-inputs', 'service')
    p.edge('publish', 'service', 'record')
    for n, (cx, name, what) in enumerate([(88, 'Summary', 'summary'),
                                          (250, 'Outcome', 'outcome'),
                                          (412, 'Explanation', 'reasons')]):
        p.edge('consume-'+name, 'record', 'd1-'+name, exit=((cx-54)/392, 1))
        key = 'component-'+name
        p.box(key, 500+cx-73, 280, 146, 121, fill=LIGHT)
        p.label(key+'-name', 500+cx-72, 285, 144, 52,
                name+'\ncomponent', size=18, bold=True)
        p.line(key+'-line', (500+cx-73, 341), (500+cx+73, 341), thick=1.25)
        p.label(key+'-action', 500+cx-72, 343, 144, 55,
                'Derives\n'+what, size=19)
        bends = () if n == 1 else [(750, 215), (500+cx, 215)]
        p.edge('d0-in-'+name, 'd0-inputs', key, bends=bends)
        p.edge('d0-out-'+name, key, 'd0-'+name)
    p.edge('ask-d1', 'record', 'd1-review', exit=((169-54)/392, 1),
           enter=((169-15)/470, 0), dash=True, stroke='#616161', thick=1.4)
    p.edge('ask-d0', 'component-Summary', 'd0-review', exit=((138-15)/146, 1),
           enter=((169-15)/470, 0), bends=[(638, 421), (669, 421)],
           dash=True, stroke='#616161', thick=1.4)
    p.save()


def correction():
    p = Page('correction', 'D1 input correction', 1048)
    x = [38, 202, 366, 544, 733, 920]
    headings = [('interaction', 150, 'Interaction\nlayer'),
                ('inputs', 158, 'Confirmed-\ninput state'),
                ('rules', 150, 'Decision\nservice'),
                ('store', 164, 'Decision-record\nstore'),
                ('views', 157, 'Outcome /\nExplanation /\nSummary')]
    for j, cx in enumerate(x):
        p.line(f'lifeline-{j}', (cx, 67), (cx, 981), dash=True,
               thick=1.2, stroke='#808080')
    # A dedicated endpoint allows connectors to attach anywhere on the actor line.
    p.box('actor', 37, 67, 2, 914, stroke='none', fill='none')
    for tag, y in [('top', 3), ('bottom', 981)]:
        p.box(tag+'-head', 30, y+1, 16, 16, shape='ellipse', fill=LIGHT, thick=1.5)
        p.line(tag+'-body', (38, y+17), (38, y+34), thick=1.5)
        p.line(tag+'-arms', (25, y+23), (51, y+23), thick=1.5)
        p.line(tag+'-leg1', (38, y+34), (27, y+45), thick=1.5)
        p.line(tag+'-leg2', (38, y+34), (49, y+45), thick=1.5)
        p.label(tag+'-user', 3, y+45, 70, 20, 'User', bold=True, size=17)
        for (name, width, text), cx in zip(headings, x[1:]):
            p.box(tag+'-'+name, cx-width/2, y+1, width, 62, text, fill=LIGHT,
                  size=17, bold=True, thick=1.4)
    p.box('scope', 90, 77, 892, 32, 'Proposed D1 behaviour — not implemented',
          size=18, bold=True, stroke='none', fill='#EDEDED')
    p.box('alternatives', 7, 547, 985, 421, stroke='#505050', fill='none', thick=1.5)
    p.box('alt', 7, 547, 55, 31, 'alt', size=18, bold=True, fill=LIGHT, thick=1.5)
    p.line('branch-divider', (7, 693), (992, 693), dash=True, thick=1.4, stroke='#555555')
    p.label('guard-error', 568, 555, 325, 26, '[Required input is unanswered]',
            bold=True, size=18, fill=WHITE)
    p.label('guard-valid', 568, 699, 325, 26, '[Required inputs are answered]',
            bold=True, size=18, fill=WHITE)

    def activation(name, idx, start, stop):
        p.box(name, x[idx]-5, start, 10, stop-start, fill='#D6D6D6',
              stroke='#505050', thick=1.2)

    activation('edit', 1, 158, 959)
    activation('saved', 2, 215, 959)
    activation('invalidate', 4, 310, 483)
    activation('suppress', 5, 367, 424)
    activation('validate', 3, 472, 647)
    activation('apply', 3, 751, 852)
    activation('publish', 4, 827, 896)
    activation('display', 5, 885, 959)

    def message(number, sender, receiver, y, label, left, width, *, reply=False):
        sx, sy, sw, sh = p.boxes[sender]
        tx, ty, tw, th = p.boxes[receiver]
        loop = sender == receiver
        right = sx <= tx
        back = 19 if loop else 0
        bends = [(sx+sw+38, y), (sx+sw+38, y+back)] if loop else ()
        assert sy <= y <= sy+sh and ty <= y+back <= ty+th
        p.edge('message-'+str(number), sender, receiver, dash=reply, bends=bends,
               arrow='open' if reply else 'block', thick=1.75,
               exit=(int(right), (y-sy)/sh), enter=(int(loop or not right), (y+back-ty)/th))
        h = (1+label.count('\n'))*20
        top = y+back/2-h/2 if loop else y-h-6
        if number == 13:
            top -= 4
        p.label('action-'+str(number), left, top, width, h, label, size=16 if number == 13 else 17,
                fill='none' if number == 13 else WHITE)
        p.box('step-'+str(number), sx+sw/2-12, y-12, 24, 24, str(number),
              shape='ellipse', bold=True, size=15, stroke='none', fill=INK, ink=WHITE)

    message(1, 'actor', 'edit', 158, 'Correct a\ncondition answer', 44, 149)
    message(2, 'edit', 'saved', 215, 'Save corrected\ninput', 210, 146)
    message(3, 'saved', 'saved', 252, 'Increment inputRevision', 415, 205)
    message(4, 'saved', 'invalidate', 310, 'Invalidate previous decision', 410, 275)
    message(5, 'invalidate', 'suppress', 367, 'Previous record\nis stale', 743, 168, reply=True)
    message(6, 'suppress', 'suppress', 404, 'Suppress previous\nrecommendation', 744, 156)
    message(7, 'saved', 'validate', 472, 'Request decision\nfor current revision', 374, 161)
    message(8, 'validate', 'validate', 508, 'Validate required inputs', 593, 207)
    message(9, 'validate', 'edit', 614, 'Return validation errors', 251, 239, reply=True)
    message(10, 'edit', 'actor', 670, 'Request missing\nanswer', 44, 146, reply=True)
    p.box('no-record', 603, 633, 367, 40, 'No current recommendation is published',
          size=17, fill='#F1F1F1', stroke='#777777', thick=1.2)
    message(11, 'apply', 'apply', 751, 'Apply versioned rules', 593, 190)
    message(12, 'apply', 'publish', 827, 'Publish record if\nrevision is still current', 551, 175)
    message(13, 'publish', 'display', 885, 'Supply the same\ncurrent DecisionRecord', 733, 189, reply=True)
    message(14, 'display', 'actor', 920, 'Show consistent outcome, reasons and summary',
            383, 426, reply=True)
    p.box('obsolete', 429, 929, 446, 30, 'Discard result if its inputRevision is obsolete',
          size=17, stroke='#777777', fill='#F1F1F1', thick=1.2)
    p.save()


def study_flow():
    p = Page('study_flow', 'Two-round synthetic review', 474)
    rows = [('Materials', '14 snapshots of mockup v3, guide 1.0 and worksheet 1.1.'),
            ('Round 1', '6 models × 3 runs in separate chats = 18 outputs.'),
            ('Image access', 'Qwen could not see the snapshots. The researcher excluded its 3\n'
                             'runs and retained 15 outputs.'),
            ('Consolidation', 'With LLM assistance, one researcher grouped the findings by screen\n'
                              'and meaning into 21 candidate issues.'),
            ('Round 2', '5 models each assessed all 21 issues. They rated severity from 1 to 4\n'
                        'for issues they confirmed.'),
            ('Consensus', 'After Round 1 the threshold changed from 4 of 6 to 3 of 5\n'
                          'confirmations. 17 issues met it.')]
    for j, (title, text) in enumerate(rows):
        y = 42 + 78*j
        p.box(f'step-{j+1}', 10, y-21, 42, 42, str(j+1), shape='ellipse',
              fill=EDGE, ink=WHITE, bold=True, size=22, stroke='none')
        p.label(f'title-{j+1}', 70, y-23, 180, 46, title, size=22, bold=True, align='left')
        p.label(f'detail-{j+1}', 260, y-32, 736, 64, text, size=22, align='left')
        if j:
            p.line(f'separator-{j}', (70, y-39), (995, y-39), stroke='#A6A6A6', thick=1)
            p.line(f'flow-{j}', f'step-{j}', f'step-{j+1}', stroke='#565656', thick=3)
    p.save()


if __name__ == '__main__':
    architecture()
    correction()
    study_flow()

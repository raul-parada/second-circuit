"""QA for the three diagram exports, with an optional cross-check of the original workbook."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import re
import xml.etree.ElementTree as ET
import fitz

BASE = Path(__file__).resolve().parent


def check_export(name, expected_height):
    tree = ET.parse(BASE / (name+'.drawio'))
    cells = tree.findall('.//mxCell')
    lookup = {o.attrib['id']: o for o in cells}
    assert len(lookup) == len(cells)
    assert 'image=' not in ET.tostring(tree.getroot(), encoding='unicode')
    assert tree.find('diagram/mxGraphModel') is not None
    edges = [o for o in cells if o.get('edge') == '1']
    vertices = [o for o in cells if o.get('vertex') == '1']
    labels = [o.get('value', '') for o in vertices]
    svg = ET.parse(BASE / (name+'.svg'))
    assert not svg.findall('.//{*}image')
    assert [s.text for s in svg.findall('.//{*}text')] == [
        line for label in labels for line in label.splitlines()]
    for e in edges:
        for endpoint in ['source', 'target']:
            if endpoint in e.attrib:
                assert lookup[e.get(endpoint)].get('vertex') == '1'
            else:
                assert e.find(f"mxGeometry/mxPoint[@as='{endpoint}Point']") is not None
    with fitz.open(BASE / (name+'.pdf')) as pdf:
        assert len(pdf) == 1
        page = pdf[0]
        assert not page.get_images(full=True)
        assert page.get_drawings()
        assert abs(page.rect.width*25.4/72-150) < .02
        assert abs(page.rect.height*25.4/72-expected_height) < .02
        assert Counter(' '.join(labels).split()) == Counter(page.get_text().split())
        for font in page.get_fonts():
            assert pdf.extract_font(font[0])[3], 'Font is not embedded'
        for word in page.get_text('words'):
            assert page.rect.contains(fitz.Rect(*word[:4])), word
    if name == 'correction':
        assert sum(o.get('id').startswith('message-') for o in edges) == 14
        for i in range(1, 15):
            assert lookup[f'step-{i}'].get('value') == str(i)
            assert lookup[f'action-{i}'].get('value')
            arrow = lookup[f'message-{i}']
            assert arrow.get('source') and arrow.get('target')
            assert (arrow.get('source') == arrow.get('target')) == (i in [3, 6, 8, 11])
        assert lookup['guard-error'].get('value') == '[Required input is unanswered]'
        assert lookup['guard-valid'].get('value') == '[Required inputs are answered]'
    if name == 'architecture':
        for namepart in ['Summary', 'Outcome', 'Explanation']:
            assert lookup['consume-'+namepart].get('source') == 'record'
            assert lookup['d0-out-'+namepart].get('source') == 'component-'+namepart
    print(f'PASS  {name}  {len(vertices)} vertices, {len(edges)} edges, 150 x {expected_height} mm')
    return lookup


def check_data(path, flow):
    import openpyxl
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    logs = list(book['Run log'].values)[1:]
    runs = [r for r in logs if r[0] == 'R1']
    retained = [r for r in runs if r[4].lower() == 'yes']
    counts = Counter(r[2] for r in runs)
    assert len(counts) == 6 and set(counts.values()) == {3}
    assert [r[2] for r in runs if r not in retained] == ['Qwen'] * 3
    assert len(runs) == 18 and len(retained) == 15
    reviewers = [r[2] for r in logs if r[0] == 'R2' and r[4].lower() == 'yes']
    assert len(reviewers) == 5 and set(reviewers) == set(r[2] for r in retained)

    def issue_rows(sheet):
        return [r for r in book[sheet].values if re.fullmatch(r'I\d{2}', str(r[0]))]
    matrix = issue_rows('Round 2 matrix')
    candidates = issue_rows('Candidate issues')
    results = issue_rows('Results')
    for section in [matrix, candidates, results]:
        assert [r[0] for r in section] == [f'I{i:02}' for i in range(1, 22)]
    total = 0
    for row, result in zip(matrix, results):
        votes = row[2:12:2]
        assert len(votes) == 5 and set(votes) <= {'CONFIRM', 'REJECT', 'UNSURE'}
        for vote, value in zip(votes, row[3:12:2]):
            if vote == 'CONFIRM':
                assert value in [1, 2, 3, 4]
            else:
                assert value is None
        agree = votes.count('CONFIRM') >= 3
        assert agree == (result[8] == 'Consensus')
        total += agree
    assert total == 17
    for step, expected in [(2, [6, 3, 18]), (3, [3, 15]), (4, [21]),
                           (5, [5, 21, 1, 4]), (6, [1, 4, 6, 3, 5, 17])]:
        numbers = re.findall(r'\d+', flow[f'detail-{step}'].get('value'))
        assert [int(n) for n in numbers] == expected
    book.close()
    print('PASS  workbook run counts, Qwen exclusion, 21 candidates, 105 decisions,'
          ' severity coding and 17 majority confirmations')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--workbook', type=Path, help='Original Second Circuit XLSX file')
    args = parser.parse_args()
    check_export('architecture', 98.7)
    check_export('correction', 157.2)
    flow = check_export('study_flow', 71.1)
    if args.workbook:
        check_data(args.workbook, flow)

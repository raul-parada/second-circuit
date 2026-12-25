"""Generate the six vector plots from issues.csv and votes.csv using ReportLab.

The default location of the data and PDF output directories is relative to
this script. All lengths are in millimetres except for font and stroke sizes.
"""
import csv
from pathlib import Path
from statistics import median, mean
from collections import Counter, defaultdict
from argparse import ArgumentParser

from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth, registerFont
from reportlab.pdfbase.ttfonts import TTFont

if not __debug__:
    raise RuntimeError("Run without -O so validation checks are enabled.")

ROOT = Path(__file__).resolve().parent.parent
models = ('ChatGPT', 'Claude', 'DeepSeek', 'Gemini', 'Mistral')
threshold = 3
options = ArgumentParser(description=__doc__)
options.add_argument('--data', type=Path, default=ROOT/'data')
options.add_argument('--out', type=Path, default=ROOT/'results'/'plots')
options.add_argument('--fonts', type=Path, help='Directory of LiberationSans-Regular.ttf and LiberationSans-Bold.ttf')
args = options.parse_args()
args.out.mkdir(parents=True, exist_ok=True)
normal, heavy = 'Helvetica', 'Helvetica-Bold'
dirs = [args.fonts] if args.fonts else [Path('/usr/share/fonts/truetype')/d for d in ('liberation', 'liberation2')]
for path in dirs:
    if all((path/f'LiberationSans-{w}.ttf').exists() for w in ['Regular','Bold']):
        normal, heavy = 'LS', 'LS-Bold'
        registerFont(TTFont(normal, str(path/'LiberationSans-Regular.ttf')))
        registerFont(TTFont(heavy, str(path/'LiberationSans-Bold.ttf')))
        break
else:
    if args.fonts:
        raise FileNotFoundError(f'Liberation Sans fonts missing from {args.fonts}')
    print('Using standard PDF Helvetica. Use --fonts for embedded Liberation Sans.')


def read_data(filename):
    with (args.data/filename).open(encoding='utf-8', newline='') as file:
        return list(csv.DictReader(file))


# Recalculate all quantities except first-round counts and theme assignments.
issues = read_data('issues.csv')
raw = read_data('votes.csv')
ids = [f'I{i:02}' for i in range(1,22)]
assert sorted(i['issue'] for i in issues) == ids
assert sorted((r['issue'],r['platform']) for r in raw) == sorted((i,m) for i in ids for m in models)
votes = {}
for r in raw:
    decision = r['decision']
    value = int(r['severity']) if r['severity'] else None
    assert decision in ('CONFIRM','REJECT','UNSURE')
    assert (value in range(1,5) if decision == 'CONFIRM' else value is None)
    votes[r['issue'],r['platform']] = decision, value

counts = {}
for row in issues:
    key = row['issue']
    decisions, scores = zip(*(votes[key,m] for m in models))
    c,n,u = (decisions.count(d) for d in ('CONFIRM','REJECT','UNSURE'))
    med = median(v for v in scores if v is not None)
    status = 'Consensus' if c >= threshold else 'Rejected (majority)' if n >= threshold else 'No consensus'
    assert (c,n,u,med) == tuple(float(row[k]) for k in ('confirm','reject','unsure','median_severity')), key
    assert row['status'] == status, key
    counts[key] = (c, med, status, int(row['round1_models']), row['theme'])
consensus = [k for k in ids if counts[k][2] == 'Consensus']
assert Counter(counts[k][0] for k in consensus) == {3:3, 4:4, 5:10}
assert [sum(votes[k,m][0]=='CONFIRM' for k in ids) for m in models] == [11,16,19,19,16]
assert {(k,m,v) for (k,m),(d,v) in votes.items() if v and v>=3} == {('I02','Claude',3),('I17','Claude',3)}
print(f'Validated {len(ids)} candidates, {len(votes)} decisions and {len(consensus)} consensus issues.')

# Measurements run from the upper left corner. Text sizes are PDF points.
W=150
def start(n,h):
    global C,H
    H=h
    C=Canvas(str(args.out/f'fig{n}.pdf'),pagesize=(W*mm,H*mm),invariant=True,initialFontName=normal)
    C.setCreator('Second Circuit | Print figures')
    C.setTitle(f'Second Circuit | Figure {n}')
    C.setLineCap(0)
    C.setAuthor('')

def txt(x,y,s,pt=9.7,bold=False,align='left',gray=.08,limit=None,rot=False):
    face=heavy if bold else normal
    text=str(s)
    wid=stringWidth(text,face,pt)/mm
    if limit is not None:
        assert wid<=limit,(text,round(wid,1),limit)
    C.saveState()
    C.translate(x*mm,(H-y)*mm)
    if rot: C.rotate(90 if rot is True else rot)
    C.setFillGray(gray)
    C.setFont(face,pt)
    getattr(C,{'left':'drawString','right':'drawRightString','center':'drawCentredString'}[align])(0,-pt*.34,text)
    C.restoreState()

def line(x,y,x2,y2,gray=.69,weight=.45,dash=None):
    C.saveState()
    C.setStrokeGray(gray)
    if dash: C.setDash(dash)
    C.setLineWidth(weight)
    C.line(x*mm,(H-y)*mm,x2*mm,(H-y2)*mm)
    C.restoreState()

def rect(x,y,w,h,gray):
    C.setFillGray(gray)
    C.rect(x*mm,(H-y-h)*mm,w*mm,h*mm,stroke=0,fill=1)

def finish():
    C.showPage()
    C.save()

# Short labels describe the candidate text in issues.csv. Both the heatmap
# and bar chart sort by confirmations, median severity and issue identifier.
brief=[
    'Unavailable devices look selectable',
    'No examples of safety concerns',
    'Default issue despite no selection',
    'Unanswered state lacks a label',
    'Option order may imply a ranking',
    'Meaning of reuse may shift',
    'Possible checkbox beside edit action',
    'Tick may suggest a safety check',
    'Outcome header omits safety input',
    'Screens behind dialogs differ',
    'One rule label for three outcomes',
    'Summary omits most unknowns',
    'Crowded buttons and changed icon',
    'Same markers for known and unknown',
    'Footer differs from other screens',
    'Editing is the primary action',
    'Next step appears in small print',
    'Possible counter mismatch',
    'Heading may sound like a verdict',
    'Power uncertainty lacks a callout',
    'Service message despite no referral',
]
short={f'I{i:02}':s for i,s in enumerate(brief,1)}
assert set(short)==set(counts)
keys=sorted(counts,key=lambda k:(-counts[k][0],-counts[k][1],k))

# Figure 2. Numbers indicate confirmed issues only. Paper-white gutters
# separate neighbouring cells even where decisions are identical.
start(2, 154)
left, top, bottom = 70, 9.5, 143
step = (bottom-top)/len(keys)
col = (W-left)/len(models)
ink = {'CONFIRM':.68, 'REJECT':.19, 'UNSURE':.92}
txt(1,4.7,'ID',9.6,True)
txt(10,4.7,'Candidate issue',9.6,True)
for j,m in enumerate(models):
    txt(left+col*(j+.5),4.7,m,8.35,True,'center',limit=col-.6)
for i,key in enumerate(keys):
    y = top + (i+.5)*step
    txt(1,y,key,9.3,True,limit=8)
    txt(10,y,short[key],9.15,limit=left-11)
    for j,m in enumerate(models):
        x = left + col*j
        decision,severity = votes[key,m]
        rect(x+.26,y-step/2+.24,col-.52,step-.48,ink[decision])
        if severity:
            txt(x+col/2,y,severity,9.65,True,'center')
    if i and counts[key][0] != counts[keys[i-1]][0]:
        line(0,top+i*step,W,top+i*step,.53,.45)
for y in [top,bottom]:
    line(0,y,W,y,.30,.75)
for x,d,name in [(1,'CONFIRM','Confirmed (digit gives severity)'),(68,'UNSURE','Unsure'),(103,'REJECT','Rejected')]:
    rect(x,147.2,8,4.1,ink[d])
    if d == 'UNSURE':
        for y in [147.2,151.3]:
            line(x,y,x+8,y,.55,.42)
        for a in [x,x+8]:
            line(a,147.2,a,151.3,.55,.42)
    txt(x+10.2,149.25,name,9.45)
finish()

# Figure 3. Show both support and the majority decision.
start(3,154)
x0,x1=72,123
unit=(x1-x0)/5
top,bottom=11,144
step=(bottom-top)/len(keys)
txt(1,6.6,'ID',9.6,True)
txt(10,6.6,'Candidate issue',9.6,True)
txt((x0+x1)/2,2.4,'Models confirming',9.4,True,'center')
txt(127.5,6.6,'Decision',9.6,True)
for i in range(6):
    x=x0+i*unit
    txt(x,7.6,i,9.3,i==threshold,'center')
    line(x,top,x,bottom,.81 if i else .45)
line(0,top,150,top,.26,.75)
line(0,bottom,150,bottom,.26,.75)
for i,k in enumerate(keys):
    n,med,status,_,_=counts[k]
    y=top+(i+.5)*step
    if i and n!=counts[keys[i-1]][0]: line(0,y-step/2,150,y-step/2,.67,.5)
    txt(1,y,k,9.35,True,limit=8)
    txt(10,y,short[k],9.35,limit=x0-11.5)
    end=x0+n*unit
    rect(x0,y-1.94,n*unit,3.88,{'Consensus':.20,'No consensus':.63,'Rejected (majority)':.86}[status])
    txt(end-2.95,y,n,9.1,True,'center',gray=1 if status=='Consensus' else 0)
    shown={'Consensus':'Consensus','Rejected (majority)':'Rejected','No consensus':'No consensus'}[status]
    txt(127.5,y,shown,9.1,limit=22.3)
xx=x0+threshold*unit
line(xx,top,xx,bottom,1,1.9)
line(xx,top,xx,bottom,.025,.9,[2,2.5])
line(1,149.5,9,149.5,.025,.9,[2,2.5])
txt(11,149.5,'The dashed line marks 3 confirmations. A majority of 3 or more can also reject an issue.',9.35,limit=138)
finish()

# Figure 4. Both panels share the same scale. The right stacks include
# only confirming ratings. An unassigned severity level has no segment.
start(4,86)
top,bottom = 16,68.5
unit = (bottom-top)/len(ids)
for panel,(title,categories,legend) in enumerate([
    ('Decisions per platform', ['CONFIRM','UNSURE','REJECT'], ['Confirm','Unsure','Reject']),
    ('Severity among confirmations', [1,2,3], ['1','2','3'])
]):
    left = 5.2 + 76*panel
    width = 68.3
    grey = [ink[d] for d in categories] if panel == 0 else [.84,.53,.16]
    txt(left+width/2,3.8,title,10.15,True,'center',limit=width)
    for i,category in enumerate(legend):
        x = left + [0.8,24.5,47.3][i] + (6 if panel else 0)
        rect(x,8.4,4.2,3.4,grey[i])
        txt(x+5.9,10.1,category,8.85)
    for tick in (0,5,10,15,20):
        y = bottom - tick*unit
        line(left,y,left+width,y,.78 if tick else .36,.5)
        txt(left-.9,y,tick,8.2,False,'right')
    for j,m in enumerate(models):
        x = left + (j+.5)*width/5
        vals = Counter(votes[k,m][panel] for k in ids)
        assert sum(vals[c] for c in categories) == (sum(votes[k,m][0]=='CONFIRM' for k in ids) if panel else len(ids))
        y = bottom
        for i,c in enumerate(categories):
            if vals[c] == 0:
                continue
            h = vals[c]*unit
            rect(x-4.95,y-h,9.9,h,grey[i])
            txt(x,y-h/2,vals[c],7.85 if vals[c]==1 else 9.45,True,'center',1 if grey[i]<.30 else .04)
            y -= h
        txt(x+2,71.4,m,8.9,False,'right',rot=33)
finish()

def group_cells(xvals,yvals,keys,xidx,yidx):
    cells=defaultdict(list)
    for k in sorted(keys):
        cells[(counts[k][xidx],counts[k][yidx])].append(k)
    assert all(x in xvals and y in yvals for x,y in cells)
    return cells

def cell_grid(xs,ys,cells,top,bottom,xtitle,ytitle):
    left,right=15,149.5
    cw=(right-left)/len(xs)
    rh=(bottom-top)/len(ys)
    centers={}
    for i,x in enumerate(xs):
        midx=left+(i+.5)*cw
        txt(midx,bottom+3.9,x,10.2,True,'center')
        for j,y in enumerate(ys):
            midy=top+(j+.5)*rh
            centers[x,y]=midx,midy
            if (x,y) in cells:
                rect(midx-cw/2,midy-rh/2,cw,rh,.916)
    for j,y in enumerate(ys):
        txt(left-2.25,top+(j+.5)*rh,y,10.2,True,'right')
    for j in range(len(ys)+1):
        line(left,top+j*rh,right,top+j*rh,.6,.5)
    for i in range(len(xs)+1):
        line(left+i*cw,top,left+i*cw,bottom,.6,.5)
    txt((left+right)/2,bottom+9.3,xtitle,10.4,True,'center',limit=130)
    txt(3.1,(top+bottom)/2,ytitle,10.4,True,'center',rot=True,limit=bottom-top+1.5)
    return centers

# Figure 5. Round 1 uses distinct models, not the number of repeated runs.
start(5,85)
xs=[1,2,3,4,5]
ys=[5,4,3,2,1]
cells=group_cells(xs,ys,counts,3,0)
centers=cell_grid(xs,ys,cells,1,66,'Models reporting the issue in Round 1','Models confirming in Round 2')
for (x,y),ids in cells.items():
    midx,midy=centers[x,y]
    lines=[ids[i:i+3] for i in range(0,len(ids),3)]
    for j,group in enumerate(lines):
        txt(midx,midy+4.4*(j-(len(lines)-1)/2),'  '.join(group),10.2,True,'center',limit=25.5)
txt(15,81.7,'No consensus',9.5,True)
txt(40,81.7,'I06',9.5)
txt(63,81.7,'Majority rejection',9.5,True)
txt(94,81.7,'I07, I18, I19',9.5)
assert [k for k in sorted(counts) if counts[k][2]=='No consensus']==['I06']
assert [k for k in sorted(counts) if counts[k][2]=='Rejected (majority)']==['I07','I18','I19']
finish()

# Figures 6 and 7. A symbol beside each ID distinguishes its theme in monochrome.
def symbol(x,y,theme):
    C.saveState()
    C.setLineWidth(.9)
    C.setFillGray(.14)
    C.setStrokeGray(.14)
    C.translate(x*mm,(H-y)*mm)
    if theme=='Input clarity':
        C.circle(0,0,1.04*mm,stroke=0,fill=1)
    elif theme=='Uncertainty and limits':
        C.rect(-mm,-mm,2*mm,2*mm,stroke=0,fill=1)
    elif theme=='Implied certainty':
        C.circle(0,0,1.04*mm,stroke=1,fill=0)
    elif theme=='Action and recovery':
        tri=C.beginPath()
        tri.moveTo(0,mm*1.35)
        tri.lineTo(-1.25*mm,-mm)
        tri.lineTo(1.25*mm,-mm)
        tri.close()
        C.drawPath(tri,stroke=0,fill=1)
    elif theme=='Cross-screen consistency':
        C.rotate(45)
        C.rect(-.94*mm,-.94*mm,1.88*mm,1.88*mm,stroke=1,fill=0)
    else:
        raise ValueError(theme)
    C.restoreState()

# Figure 6. Compute the arithmetic mean of the per-issue medians in
# each theme. Every consensus issue contributes exactly once.
themes = defaultdict(list)
for key in consensus:
    themes[counts[key][4]].append(counts[key][1])
assert sum(map(len,themes.values())) == 17
assert len(themes) == 5 and mean(themes['Input clarity']) == 1.25
start(6,76)
left,right,top,bottom = 51,119,15.2,74.9
unit = (right-left)/max(map(len,themes.values()))
step = (bottom-top)/len(themes)
txt(1,7.8,'Theme',10.05,True)
txt((left+right)/2,3.1,'Consensus issues',10.05,True,'center')
txt(135.8,5.2,'Mean of issue',9.55,True,'center')
txt(135.8,9.7,'medians',9.55,True,'center')
for t in range(max(map(len,themes.values()))+1):
    x = left+t*unit
    line(x,top,x,bottom,.77 if t else .43,.55)
    txt(x,10.5,t,9.4,True,'center')
for i,name in enumerate(sorted(themes,key=lambda t:(-len(themes[t]),t))):
    y = top+(i+.5)*step
    n = len(themes[name])
    symbol(2.2,y,name)
    txt(5.1,y,name,9.85,limit=left-6)
    rect(left,y-3.1,n*unit,6.2,.22)
    txt(left+n*unit-3.5,y,n,10.15,True,'center',1)
    txt(135.8,y,f'{mean(themes[name]):.2f}',10.2,True,'center')
for y in (top,bottom):
    line(0,y,W,y,.30,.7)
finish()

# Figure 7. Position each of the 17 issue identifiers once.
start(7,84)
xs=[3,4,5]
ys=[2,1.5,1]
cells=group_cells(xs,ys,consensus,0,1)
centers=cell_grid(xs,ys,cells,1,56,'Models confirming in Round 2','Median severity (1–4)')
for (x,y),ids in cells.items():
    midx,midy=centers[x,y]
    lines=[ids[i:i+4] for i in range(0,len(ids),4)]
    for j,group in enumerate(lines):
        gy=midy+5.25*(j-(len(lines)-1)/2)
        for k,key in enumerate(group):
            gx=midx+10.90*(k-(len(group)-1)/2)
            symbol(gx-3.5,gy,counts[key][4])
            txt(gx-1.17,gy,key,9.7,True,limit=6)
line(15,70,149.5,70,.6,.55)
for x,y,theme in [(16.5,74.9,'Input clarity'),(53,74.9,'Uncertainty and limits'),(105.5,74.9,'Implied certainty'),
                  (16.5,80.8,'Action and recovery'),(53,80.8,'Cross-screen consistency')]:
    symbol(x,y,theme)
    txt(x+2.6,y,theme,9.45,limit=149-x-2.6)
finish()

"""Run from the project root. Check all panel table cells against the workbook."""
from pathlib import Path
import openpyxl, re, collections
w=openpyxl.load_workbook('data/Second_Circuit_Round2_workbook.xlsx',read_only=True)
c,r,m,l,n=[list(ws.values)[1:] for ws in w]
r,m=r[:21],m[:21]
t=Path('thesis/chapters/issue-table.tex').read_text()
a=Path('thesis/appendices/panel.tex').read_text()
q=Path('thesis/appendices/prompt2.tex').read_text()
def rows(doc,key):
 return [[z.strip().replace(r'\_','_').replace(r'\newline','') for z in line.split(' & ')] for line in doc.splitlines() if re.match(key+' & ',line) for line in [line.split('\\\\')[0]]]
def fmt(x):return str(int(x)) if isinstance(x,float) and x==int(x) else str(x)
status={'Consensus':'Yes','Rejected (majority)':'Reject','No consensus':'Open'}
for row,can,res,mat,rec in zip(rows(t,'I..'),c,r,m,rows(a,'I..'),strict=True):
 assert row[0]==can[0] and row[2:]==[str(can[3])]+list(map(fmt,res[3:8]))+[status[y] for y in res[8:10]],row
 assert rec==[can[0],can[1],str(can[3]),str(can[4])]+[v[0]+(str(z) if z else '') for v,z in zip(mat[2:12:2],mat[3:12:2])],rec
 s=next(line for line in q.splitlines() if line.startswith(can[0]+' '))
 assert s.startswith(f'{can[0]} [{can[1]}] ') and f'Reported by {can[3]} of 5 reviewers (in {can[4]} of 15 runs). Severity given: {can[5]}.' in s,s
print('Tables 5.4 and A.1, prompt B.2. All 21 support counts, 105 decision/severity pairs, summaries and sensitivity outcomes match.')
for row,z in zip(rows(a,'N..'),n,strict=True):
 assert row==list(z[:4])+[str(z[5]),z[4] or '---'],(row,z)
for row,z in zip(rows(a,'R[12]'),l,strict=True):
 assert row==[z[0],z[2],z[1],z[3] or '---',z[4].title()],(row,z)
for j,row in enumerate(rows(a,'(?:ChatGPT|Claude|DeepSeek|Gemini|Mistral)')):
 votes=collections.Counter(v[2+j*2] for v in m);scores=collections.Counter(v[3+j*2] for v in m)
 assert row[0]==w.worksheets[2].cell(1,3+j*2).value.split()[0]
 assert list(map(int,row[1:]))==[votes[s] for s in ['CONFIRM','REJECT','UNSURE']]+[scores[k] for k in range(1,5)]
assert j==4
print('A.2, A.3 and A.4. Seven extra suggestions, 23 log entries and five platform profiles match.')
rr=Path('thesis/chapters/results.tex').read_text()
for power,cols in zip(['Yes','No','Not sure','Unanswered'],['Repair','Assess','Uncertain','Missing']):
 good=next(v for v in rows(rr,r'(?:Yes|No|Not sure|Unanswered)') if v[0]==power)
 assert good[1:]==([cols,'Concern','Uncertain','Missing'] if power!='Unanswered' else ['Missing']*4)
print('Table 5.3. All 16 pairs conform to ordered R-01 v0.1.')


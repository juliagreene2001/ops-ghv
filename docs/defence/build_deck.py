#!/usr/bin/env python3
"""Build the local defence PDF from reviewed repository evidence.

Build offline using dated screenshots, recorded measurements and the bundled fonts.
"""
from pathlib import Path
import hashlib, json
from xml.sax.saxutils import escape
import reportlab
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
FONT_DIR = Path(reportlab.__file__).resolve().parent / "fonts"
for name, filename in [("Vera", "Vera.ttf"), ("Vera-Bold", "VeraBd.ttf")]:
    pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / filename)))
pdfmetrics.registerFontFamily("Vera", normal="Vera", bold="Vera-Bold")

W,H = 960,540
INK='#132B3A'; MUTED='#526575'; BLUE='#146585'; TEAL='#007A74'; RED='#B34C3E'; LIGHT='#E1E9EC'; BG='#FAFBFC'
trace_path=REPO/'docs/exercises/evidence/2026-12-10-retention-answer.json'
comparison_path=REPO/'docs/governance/evidence/2026-12-10-sensitive-exclusion/comparison.json'
trace=json.loads(trace_path.read_text())
comparison=json.loads(comparison_path.read_text())
assert trace['complete_through_answer'] and len(trace['tempo_spans'])==11
assert all(trace['checks'].values())
models=comparison['models']
assert models['gbm']['variant']['pooled_5fold_oof_auc']==.796
assert models['scorecard']['variant']['pooled_5fold_oof_auc']==.776
c=canvas.Canvas(str(HERE/'defence.pdf'),pagesize=(W,H),pageCompression=1,invariant=1)
c.setTitle('Operating AI at Norvane Finance — project defence')
c.setAuthor('ops-ghv')
c.setSubject('Dated project evidence and decisions; proposed ten-minute speaking plan')
page=0
bounds=[]

def text(x,y,s,size=18,color=INK,bold=False):
    c.setFillColor(HexColor(color));c.setFont('Vera-Bold' if bold else 'Vera',size)
    width=pdfmetrics.stringWidth(s,'Vera-Bold' if bold else 'Vera',size)
    assert x>=0 and x+width<=W-20, (page,s,x,width)
    c.drawString(x,H-y-size*.82,s)

def para(x,y,s,w,size=18,color=INK,bold=False,maxh=150):
    style=ParagraphStyle('p',fontName='Vera-Bold' if bold else 'Vera',fontSize=size,leading=size*1.25,textColor=HexColor(color),spaceAfter=0)
    p=Paragraph(s,style);pw,ph=p.wrap(w,maxh)
    assert ph<=maxh,(page,s,ph,maxh)
    p.drawOn(c,x,H-y-ph)
    bounds.append((page,x,y,w,ph))
    return ph

def line(x1,y1,x2,y2,color=LIGHT,width=1):
    c.setStrokeColor(HexColor(color));c.setLineWidth(width);c.line(x1,H-y1,x2,H-y2)

def rect(x,y,w,h,color):
    c.setFillColor(HexColor(color));c.rect(x,H-y-h,w,h,fill=1,stroke=0)

def dot(x,y,r=5,color=TEAL):
    c.setFillColor(HexColor(color));c.circle(x,H-y,r,fill=1,stroke=0)

def start(title,section,source):
    global page
    page+=1
    rect(0,0,W,H,BG)
    text(46,27,'OPS–GHV  /  NORVANE FINANCE',10,MUTED,True)
    text(700,27,section.upper(),10,MUTED)
    text(46,67,title,29,INK,True)
    line(46,111,914,111)
    line(46,496,914,496)
    para(46,505,escape(source),815,9,MUTED,maxh=23)
    text(898,507,f'{page:02}',10,MUTED)

def end():c.showPage()

def screenshot(name, x, top, max_width, max_height):
    img = ImageReader(str(HERE / "screenshots" / name))
    width, height = img.getSize()
    scale = min(max_width / width, max_height / height)
    c.drawImage(img, x, H - top - height * scale, width * scale, height * scale)

def table(x,y,widths,headers,rows,rowh=43,size=17):
    total=sum(widths)
    rect(x,y,total,35,LIGHT)
    xx=x
    for h,w in zip(headers,widths):
        para(xx+10,y+3,escape(h),w-20,12,MUTED,True,maxh=30);xx+=w
    yy=y+35
    for row in rows:
        xx=x
        for cell,w in zip(row,widths):
            para(xx+10,yy+4,escape(str(cell)),w-20,size,maxh=rowh-7);xx+=w
        line(x,yy+rowh,x+total,yy+rowh)
        yy+=rowh
    return yy

# 1
start('Operating AI at Norvane Finance','Project defence','Evidence recorded 10 December 2026 · Teaching labs, synthetic traffic and historical credit data')
text(46,160,'Choices, measured consequences,',34,INK,True)
text(46,208,'and the evidence still needed',34,INK,True)
para(46,286,'Complaint reliability and observability<br/>Credit scoring and operational governance',720,23,maxh=70)
text(46,402,'Presenters: Ali Vakof and Julia Greene',18)
text(46,441,'15 minutes maximum: 10 minutes presenting and 5 minutes for questions',14,MUTED)
end()

# 2
start('Two report failures delayed 1,217 records','Incident','10 Dec 2026 CET · docs/postmortems/2026-12-10-report-fails.md and its reviewed JSON receipt')
para(46,132,'Complaints: an LLM routes requests and drafts replies. Credit: two learned models support lending decisions.',864,18,maxh=50)
text(46,201,'report-fails ON for 600 seconds',23,INK,True)
# Actual time axis, minutes after ON acknowledgement.
events=[(0,'20:00:27','Fault ON',False),(236.268,'20:04:23','Failed run 1',True),(536.296,'20:09:23','Failed run 2',False),(600.288,'20:10:27','Fault OFF',True),(836.378,'20:14:23','Natural catch-up',False)]
x0,x1=68,880;y=299
line(x0,y,x1,y,MUTED,2)
for sec,t,label,below in events:
    x=x0+(x1-x0)*sec/836.378;dot(x,y,5,RED if 'Failed' in label else TEAL)
    ty=327 if below else 246
    line(x,y,x,ty+32 if not below else ty-8,MUTED)
    lx=max(46,min(x-52,799));text(lx,ty,t,14,INK,True);text(lx,ty+20,label,12,MUTED)
para(46,388,'The worker stayed <b>up</b>, but the stored output stayed unchanged through both crashes. Freshness exposed the missing work.',864,19,maxh=55)
para(46,453,'Recovery: 12 aggregate rows covering 1,794 records; 577 arrived after the last failed run. Two failures / 432 projected monthly bad runs = 0.463% of budget.',864,12,MUTED,maxh=34)
end()

# 3
start('Four SLO families cover different failures','Reliability','docs/slos.md; slo/slos.py · Ali baseline 10 Dec 2026, 10:34 CET; 5-minute rates after 25-minute warm-up')
table(46,135,[210,95,300,223],['SLI family','30-day SLO','What counts','Reason for the target'],[
('Triage latency','99%','Queued within 60 s / arrivals','Bound front-end waiting'),
('Valid triage','99%','Valid JSON / recorded attempts','Detect contract breakage'),
('Reached a team','99.9%','Known team / eligible routes','Avoid an orphaned case'),
('Answered on time','96%','Eligible PSD2 deadlines met','Observe customer outcome'),
],rowh=49,size=16)
text(46,390,'1.03388779 eligible deadlines/s × 30 days × 4% ≈ 107,193',22,BLUE,True)
para(46,430,'A constant-rate projection of the allowed bad-event count. It is not 30-day attainment or a legal allowance. The deadline outcome uses ticket alerts; urgent routing burns can page.',810,16,maxh=49)
end()

# 4
start('Routing recovered while customer impact remained','Reliability','10 Dec 2026 triage-v2 run, CET · routing burn panel captured 11 Dec from the recorded interval · docs/runbooks/triage-v2.md')
text(46,138,'Routing error-budget burn',19,INK,True)
screenshot('routing-burn.png',46,177,451,222)
table(516,145,[89,96,123,83],['CET','Reached team','On-time answers','Desk queue'],[
('~13:15','74.39%','—','—'),('~13:25','100%','98.95%','154'),
('~13:37','100%','82.88%','31'),('~13:44','100%','96.17%','0')],rowh=49,size=14)
para(46,405,'At 13:15 the five-minute burn was 256.1×. Both the five-minute and one-hour windows must exceed 14.4× to page.',451,15,maxh=72)
para(516,405,'Fault off at 13:18:51. Routing recovered before the queue emptied and before the on-time answer rate recovered.',391,15,maxh=75)

end()

# 5
start('One trace joins receipt, drafting and an answer','Observability',
      'Tempo trace 397dcdc3805f4719c3f86681ffa739dd · observed 10 Dec 2026 CET · Grafana Explore capture 11 Dec')
screenshot('complaint-trace.png',46,139,661,309)
text(728,156,'11 spans',25,BLUE,True)
text(728,208,'0.455 s',21,INK,True)
text(728,237,'routed',15,MUTED)
text(728,284,'36.013 s',21,INK,True)
text(728,314,'draft finished',15,MUTED)
text(728,360,'563.892 s',21,INK,True)
text(728,390,'answer recorded',15,MUTED)
para(46,459,'Four services share this trace. The long interval is workflow waiting. Phoenix also recorded both LLM calls.',864,15,maxh=32)
end()

# 6
start('Excluding three inputs has a measured cost','Credit governance','10 Dec 2026 comparison · 11 Dec baseline card rerun · docs/governance/sensitive-exclusion-comparison.md')
para(46,126,'Age, status/sex and foreign-worker status are excluded from both scoring models and retained separately for auditing.',864,18,maxh=49)
table(46,191,[233,176,207,250],['Model','Baseline OOF AUC','17-input OOF AUC','Holdout AUC'],[
    ('GBM','0.787','0.796','0.826 to 0.808'),
    ('Scorecard','0.782','0.776','0.810 to 0.800')],rowh=41,size=17)
screenshot('scorecard.png',46,321,845,145)
text(46,475,'Baseline model card rerun on 11 Dec. OOF uses five folds over 1,000 records. Holdout uses 200 records.',12,MUTED)

end()

# 7
start('Removing inputs leaves group tradeoffs visible','Credit governance','10 Dec 2026 · model comparison and classification.md · EU AI Act Annex III 5(b), Article 6')
rows=[]
for factor,label,shown,n in [('age','18-24','Age 18–24',150),('foreign worker','yes','Foreign worker: yes',37)]:
    for key,name in [('gbm','GBM'),('scorecard','Scorecard')]:
        b=next(g for g in models[key]['baseline']['groups'] if g['factor']==factor and g['label']==label)
        v=next(g for g in models[key]['variant']['groups'] if g['factor']==factor and g['label']==label)
        rows.append((f'{shown} (n={n})',name,f"{b['oof_approved_pct']:.1f}% to {v['oof_approved_pct']:.1f}%",f"{b['oof_bad_among_approved_pct']:.1f}% to {v['oof_bad_among_approved_pct']:.1f}%"))
table(46,134,[290,120,213,245],['Group','Model','OOF approval','Bad among OOF approved'],rows,rowh=44,size=16)
b, v = [next(g for g in models['scorecard'][stage]['groups'] if g['factor']=='personal status and sex' and g['label']=='female, single') for stage in ('baseline','variant')]
text(46,359,f"Female, single (n={b['n']}): scorecard OOF AUC {b['oof_auc']:.3f} to {v['oof_auc']:.3f}.",16,BLUE,True)
para(46,390,'The foreign-worker group has four bad outcomes. The card reports no subgroup AUC. Historical sampling and combined status/sex labels limit these comparisons.',860,14,maxh=45)
para(46,447,'Natural-person creditworthiness is high-risk under Annex III 5(b), even with a fallback. A system used solely to detect financial fraud falls outside that entry. A change of purpose requires reassessment.',864,15,maxh=43)

end()

# 8
start('Replace the fallback without losing its consumers','Operating model','10 Dec 2026 baseline drill · 11 Dec 2026 audit query · ADR 0004 and the Retirement row in the RACI')
text(46,138,'Retire the old scorecard after independent approval',23,INK,True)
para(46,195,'Julia (product owner) decides retirement. Ali (model owner, platform engineer) checks quality, switches the version and verifies level 3 and batch re-scoring. Retraining sign-off stays gated on an independent second-line reviewer; neither self-approves.',408,16,maxh=140)
para(46,323,'Candidate: 63/63 checks on eight applications. Keep the old audit history and verify both consumers before retiring the old version.',408,16,maxh=112)
text(482,200,'Baseline audit · 10 December drill',17,BLUE,True)
screenshot('scorecard-inventory.png',482,240,425,104)
para(482,355,'113 baseline scorecard decisions. Of 46 referrals, 16 cited status/sex. The 11 December read-only query reproduced the drill counts.',425,16,maxh=90)

end()

# 9
start('The 11 December review raised the minimum to 0.5','Operating model','docs/operating-model/maturity.md · 11 Dec 2026 · course scale applied to the completed and shared review')
names=['Inventory / ownership','Change / release','Reliability','Observability','Governance','Review / retirement'];scores=[.5,.5,.5,.5,.5,.5]
for i,(name,score) in enumerate(zip(names,scores)):
    y=151+i*43
    text(46,y,name,18)
    rect(308,y-1,400,20,LIGHT)
    rect(308,y-1,400*score,20,TEAL)
    text(731,y-1,f'{score:g}',20,TEAL,True)
text(815,155,'MIN',13,MUTED,True);text(815,183,'0.5',55,TEAL,True)
text(46,413,'Scale: 0 absent · 0.5 manual and documented · 1 repeatedly automated',12,MUTED)
para(46,439,'All six dimensions are manual and documented now that the 11 Dec review closed review/retirement. No dimension claims 1: next is the gated cutover, then repeated automated checks.',864,16,maxh=50)
end()

# 10
start('What we do next, and why first','Next action','Portfolio decisions recorded 11 Dec 2026 · ADR 0004 · independent credit approval pending')
text(46,148,'Three steps, in priority order',28,INK,True)
items=[('Execute the gated credit cutover','Get independent second-line sign-off, then switch scorecard-2026.11.0 to -2026.11.1-no-sensitive, verifying level-3 serving, /score_batch compatibility and preserved audit history. Highest regulatory and fairness impact.'),('Close orphaned ownership','Assign an owner to the fraud model (INV-08), declare the collections consumer (INV-09), and add automated audit-trail inventory reconciliation.'),('Automate the remaining checks','Move all six maturity dimensions from 0.5 toward 1.0 with CI compatibility gates, scheduled recovery/retention checks and manual-exit audit tests.')]
for i,(head,body) in enumerate(items):
    y=206+i*86
    text(46,y,f'0{i+1}',22,TEAL,True);text(101,y,head,19,INK,True);para(101,y+27,body,793,14,maxh=52)
end()
c.save()
assert page==10
manifest={'kind':'ops-ghv-defence-build','pages':page,'page_size_pt':[W,H], 'inputs':{},'pdf_sha256':hashlib.sha256((HERE/'defence.pdf').read_bytes()).hexdigest(),'trace_id':trace['trace_id'],'limitations':['Isolated candidate runtime checks passed; baseline promotion and independent human release approval remain pending.','No live-service query or raw prompt/complaint content is used by this build.']}
source_paths=[trace_path,comparison_path,HERE/'build_deck.py',HERE/'speaker-notes.md',HERE/'requirements.txt']+[REPO/p for p in ['docs/postmortems/evidence/2026-12-10-report-fails.json','docs/slos.md','slo/slos.py','docs/runbooks/triage-v2.md','docs/governance/model-card.md','docs/governance/datasheet.md','docs/governance/classification.md','docs/governance/sensitive-exclusion-comparison.md','docs/governance/evidence/2026-12-10-sensitive-exclusion/runtime-receipt.json','docs/adr/0003-sensitive-attributes.md','docs/adr/0004-replace-credit-scorecard.md','docs/operating-model/team.md','docs/operating-model/raci.md','docs/operating-model/inventory.md','docs/operating-model/maturity.md','docs/operating-model/reviews/2026-12-10-quarterly.md','docs/operating-model/evidence/2026-12-10-credit-baseline-drill/receipt.json','docs/operating-model/evidence/2026-12-10-credit-baseline-drill/inventory-after.txt','docs/operating-model/evidence/2026-12-10-credit-baseline-drill/inventory.sql']]
source_paths.extend(sorted((HERE / 'screenshots').glob('*.png')))
for p in source_paths:manifest['inputs'][p.relative_to(REPO).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
(HERE/'build-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(f'Built {page} pages: {HERE / "defence.pdf"}')

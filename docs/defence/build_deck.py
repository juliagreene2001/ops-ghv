#!/usr/bin/env python3
"""Build the local defence PDF from reviewed repository evidence.

No network, cloud upload or live-service access. All chart marks are vector.
"""
from pathlib import Path
import hashlib, json
from datetime import datetime, timezone
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
FONT_DIR = Path('/System/Library/Fonts/Supplemental')
for name, filename in [('Arial','Arial.ttf'),('Arial-Bold','Arial Bold.ttf'),('Arial-Italic','Arial Italic.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / filename)))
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
    c.setFillColor(HexColor(color));c.setFont('Arial-Bold' if bold else 'Arial',size)
    width=pdfmetrics.stringWidth(s,'Arial-Bold' if bold else 'Arial',size)
    assert x>=0 and x+width<=W-20, (page,s,x,width)
    c.drawString(x,H-y-size*.82,s)

def para(x,y,s,w,size=18,color=INK,bold=False,maxh=150):
    style=ParagraphStyle('p',fontName='Arial-Bold' if bold else 'Arial',fontSize=size,leading=size*1.25,textColor=HexColor(color),spaceAfter=0)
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

def table(x,y,widths,headers,rows,rowh=43,size=17):
    total=sum(widths)
    rect(x,y,total,35,LIGHT)
    xx=x
    for h,w in zip(headers,widths):
        para(xx+10,y+9,escape(h),w-20,12,MUTED,True,maxh=25);xx+=w
    yy=y+35
    for row in rows:
        xx=x
        for cell,w in zip(row,widths):
            para(xx+10,yy+11,escape(str(cell)),w-20,size,maxh=rowh-14);xx+=w
        line(x,yy+rowh,x+total,yy+rowh)
        yy+=rowh
    return yy

# 1
start('Operating AI at Norvane Finance','Project defence','Evidence recorded 10 December 2026 · Teaching labs, synthetic traffic and historical credit data')
text(46,160,'Choices, measured consequences,',34,INK,True)
text(46,208,'and the evidence still needed',34,INK,True)
para(46,286,'Complaint reliability and observability<br/>Credit scoring and operational governance',720,23,maxh=70)
text(46,402,'Ali Vakof · Julia Greene · Marouane Housni',18)
text(46,441,'Rehearsal draft · proposed speaking plan · 9 minutes + 1 minute spare',14,MUTED)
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
start('Routing recovered while customer impact remained','Reliability','triage-v2 run, 10 Dec 2026 CET · docs/runbooks/triage-v2.md; 5-minute SLI observations, approximate times')
text(46,145,'256.1×',48,RED,True)
text(46,203,'observed 5-minute burn',16,MUTED)
para(46,244,'(1 − 0.7439) / (1 − 0.999)<br/><br/>The fast page was observed.<br/>Its exact first firing time was not recorded.',245,17,maxh=170)
table(323,140,[105,150,155,181],['CET','Reached team','On-time answers','Desk queue'],[
('~13:15','74.39%','—','—'),
('~13:25','100%','98.95%','154'),
('~13:37','100%','82.88%','31'),
('~13:44','100%','96.17%','0'),
],rowh=47,size=17)
para(323,385,'Fault OFF at 13:18:51. Clearing the routing page did not repair the waiting work or missed deadlines.',580,18,maxh=65)
para(46,459,'Page rules require both windows: >14.4× (1 h + 5 min), or >6× (6 h + 30 min). Ticket: >1× (3 d + 6 h).',864,13,MUTED,maxh=28)
end()

# 5: measured waterfall with explicit discontinuous scales.
start('One trace joins receipt, drafting and an answer','Observability','10 Dec 2026 · docs/exercises/evidence/2026-12-10-retention-answer.json · trace 397dcdc3805f4719c3f86681ffa739dd')
text(46,131,'Actual 11-span waterfall · three zoomed time windows, relative to root start',15,MUTED)
base=min(int(s['start_ns']) for s in trace['tempo_spans'])
windows=[(0,.5,350,195),(35.5,36.1,572,172),(563.85,563.95,775,130)]
for lo,hi,x,w in windows:
    text(x,160,f'{lo:g}–{hi:g} s',12,MUTED,True)
    for t in (lo,(lo+hi)/2,hi):
        xp=x+(t-lo)/(hi-lo)*w;line(xp,183,xp,406,LIGHT,.7)
labels=['world · POST','gateway · POST /complaints','triage · queue wait','triage · triage','triage · triage attempt','triage · messages.create','world · agent opens complaint','world · POST','drafter · POST /drafts','drafter · messages.create','world · complaint answered']
spanrows=[]
for i,(s,label) in enumerate(zip(trace['tempo_spans'],labels)):
    y=188+i*19.5;a=(int(s['start_ns'])-base)/1e9;b=(int(s['end_ns'])-base)/1e9
    color=BLUE if s['llm'] else TEAL
    text(46,y-4,label,12,INK,s['llm'])
    text(275,y-4,f'{(b-a)*1000:.1f} ms',10,MUTED)
    for lo,hi,x,w in windows:
        if a>=lo and b<=hi:
            xx=x+(a-lo)/(hi-lo)*w;ww=(b-a)/(hi-lo)*w
            rect(xx,y,max(ww,1.2),8,color)
            if ww<1.2: line(xx,y-2,xx,y+10,color,1)
    spanrows.append({'service':s['service'],'name':s['name'],'span_id':s['span_id'],'parent_span_id':s['parent_span_id'],'start_s':a,'duration_ms':(b-a)*1000})
para(46,423,'Routed in 0.455 s; draft at +36.013 s; answer at +563.892 s, within deadline. All four stage logs share this trace; Phoenix contains its two LLM spans.',864,17,maxh=48)
text(46,476,'One complete case; no population completeness claim. Hairlines mark sub-pixel spans. No prompt or complaint text shown.',10,MUTED)
end()

# 6
start('Excluding three inputs has a measured cost','Credit governance','10 Dec 2026 · docs/governance/sensitive-exclusion-comparison.md and evidence/*/comparison.json; same data/split/folds')
para(46,132,'Accepted project policy: exclude age, personal_status_sex and foreign_worker from both models. Keep their values separately for audit and group evaluation.',864,19,maxh=55)
text(46,211,'Pooled five-fold out-of-fold AUC · 1,000 historical records',17,INK,True)
x0,x1=240,800;y0=265;y1=358
for v in (.75,.76,.77,.78,.79,.80,.81):
    x=x0+(v-.75)/.06*(x1-x0);line(x,249,x,385,LIGHT);text(x-15,395,f'{v:.2f}',12,MUTED)
for key,label,y in [('gbm','GBM',y0),('scorecard','Scorecard',y1)]:
    b=models[key]['baseline']['pooled_5fold_oof_auc'];v=models[key]['variant']['pooled_5fold_oof_auc']
    xb=x0+(b-.75)/.06*(x1-x0);xv=x0+(v-.75)/.06*(x1-x0)
    text(46,y-8,label,21,INK,True);line(xb,y,xv,y,MUTED,3);dot(xb,y,6,MUTED);dot(xv,y,6,TEAL)
    text(xb-22,y-33,f'{b:.3f}',15,MUTED,True);text(xv-22,y+17,f'{v:.3f}',15,TEAL,True)
    text(828,y-8,f'{v-b:+.3f}',20,TEAL if v>b else RED,True)
text(46,433,'Grey: baseline   Teal: exclusion candidate   ·   Axis zoom: 0.75–0.81',13,MUTED)
text(46,463,'Separate 200-row holdout AUC: GBM 0.826 → 0.808; scorecard 0.810 → 0.800. No significance claim.',14)
end()

# 7
start('Removing inputs leaves group tradeoffs visible','Credit governance','10 Dec 2026 · measured comparison, model card and datasheet; classification.md; EU AI Act Annex III 5(b), Article 6')
rows=[]
for factor,label,shown,n in [('age','18-24','Age 18–24',150),('foreign worker','yes','Foreign worker: yes',37)]:
    for key,name in [('gbm','GBM'),('scorecard','Scorecard')]:
        b=next(g for g in models[key]['baseline']['groups'] if g['factor']==factor and g['label']==label)
        v=next(g for g in models[key]['variant']['groups'] if g['factor']==factor and g['label']==label)
        rows.append((f'{shown} (n={n})',name,f"{b['oof_approved_pct']:.1f}% → {v['oof_approved_pct']:.1f}%",f"{b['oof_bad_among_approved_pct']:.1f}% → {v['oof_bad_among_approved_pct']:.1f}%"))
table(46,134,[290,120,213,245],['Group','Model','OOF approval','Bad among OOF approved'],rows,rowh=44,size=16)
para(46,363,'Foreign-worker group: only four bad outcomes; AUC unavailable. Historical, oversampled data and mixed status/sex coding limit conclusions. Direct-input exclusion does not establish fairness.',864,16,maxh=65)
para(46,438,'Credit purpose: high-risk under Annex III 5(b), including the learned fallback. Ordinary complaint routing/drafting is not listed on the stated facts; changed purpose requires reassessment.',864,16,maxh=48)
end()

# 8
start('Replace the fallback without losing its consumers','Operating model','docs/operating-model/{team,raci,inventory}.md; ADR 0003 and 0004 · selected arrangement, independent acceptance still open')
table(46,134,[240,210,418],['Scenario function','Selected student','Accountability'],[
('Product owner','Julia Greene','Release and retirement decisions'),
('Model + platform','Ali Vakof','Quality, implementation and incidents'),
('Risk / governance','Marouane Housni','Independent challenge; retraining approval'),
],rowh=45,size=17)
text(46,320,'scorecard-2026.11.0 → scorecard-2026.11.1-no-sensitive',22,BLUE,True)
para(46,360,'The replacement retains level-3 credit fallback and the loan-book batch consumer. It changes scoring to 17 inputs while preserving audit and model history.',864,19,maxh=55)
para(46,424,'Isolated candidate: 63/63 checks on eight applications; real audit and both batch paths verified.',864,16,TEAL,maxh=25)
para(46,459,'Baseline promotion and independent approval remain pending. Selected roles do not establish member acceptance.',864,14,MUTED,maxh=32)
end()

# 9
start('The current maturity floor is review and retirement','Operating model','docs/operating-model/maturity.md · dated local assessment, 10 Dec 2026; two equally weighted checks per dimension')
names=['Inventory / ownership','Change / release','Reliability','Observability','Governance','Review / retirement'];scores=[.25,.25,.5,.5,.25,0]
for i,(name,score) in enumerate(zip(names,scores)):
    y=151+i*43
    text(46,y,name,18)
    rect(308,y-1,400,20,LIGHT)
    if score:rect(308,y-1,400*score,20,TEAL)
    else:line(308,y-3,308,y+21,RED,3)
    text(731,y-1,f'{score:g}',20,RED if score==0 else TEAL,True)
text(815,155,'MIN',13,MUTED,True);text(815,183,'0',55,RED,True)
text(46,413,'Scale: 0 absent · 0.5 manual and documented · 1 repeatedly automated',12,MUTED)
para(46,439,'Manual evidence is available. A held portfolio review, owner acknowledgement, independent approval and verified replacement are still missing. Distribution is needed before a completed group assessment.',864,16,maxh=50)
end()

# 10
start('Next: hold the review and record the release decision','Next action','Prepared quarterly review, selected RACI and ADR 0004; docs/operating-model/maturity.md · no meeting or approval claimed')
text(46,148,'Close the weakest practice first',28,INK,True)
items=[('Review the evidence','Actual participants compare incident recovery, group outcomes and consumer dependencies.'),('Make the decision','Release or defer the selected replacement; record the accountable person and independent approval.'),('Verify and follow up','Confirm served versions and consumers, preserve audit history, assign owners and real dates.')]
for i,(head,body) in enumerate(items):
    y=212+i*79
    text(46,y,f'0{i+1}',22,TEAL,True);text(101,y,head,21,INK,True);para(101,y+30,body,793,17,maxh=45)
text(46,470,'A documented manual review can raise the zero. A renamed draft cannot.',17,BLUE,True)
end()
c.save()
assert page==10
manifest={'kind':'ops-ghv-defence-build','pages':page,'page_size_pt':[W,H], 'inputs':{},'pdf_sha256':hashlib.sha256((HERE/'defence.pdf').read_bytes()).hexdigest(),'trace_plot':{'trace_id':trace['trace_id'],'time_origin_ns':base,'windows_seconds':[[a,b] for a,b,_,_ in windows],'subpixel_minimum_width_pt':1.2,'spans':spanrows},'limitations':['Speaking allocation is proposed, not accepted or rehearsed.','Isolated candidate runtime checks passed; baseline promotion and independent human release approval remain pending.','No live-service query or raw prompt/complaint content is used by this build.']}
source_paths=[trace_path,comparison_path,HERE/'build_deck.py',HERE/'speaker-notes.md',HERE/'requirements.txt']+[REPO/p for p in ['docs/postmortems/evidence/2026-12-10-report-fails.json','docs/slos.md','slo/slos.py','docs/runbooks/triage-v2.md','docs/governance/model-card.md','docs/governance/datasheet.md','docs/governance/classification.md','docs/governance/sensitive-exclusion-comparison.md','docs/governance/evidence/2026-12-10-sensitive-exclusion/runtime-receipt.json','docs/adr/0003-sensitive-attributes.md','docs/adr/0004-replace-credit-scorecard.md','docs/operating-model/team.md','docs/operating-model/raci.md','docs/operating-model/inventory.md','docs/operating-model/maturity.md','docs/operating-model/evidence/2026-12-10-credit-baseline-drill/receipt.json','docs/operating-model/evidence/2026-12-10-credit-baseline-drill/inventory-after.txt','docs/operating-model/evidence/2026-12-10-credit-baseline-drill/inventory.sql']]
for p in source_paths:manifest['inputs'][str(p.relative_to(REPO))]=hashlib.sha256(p.read_bytes()).hexdigest()
(HERE/'build-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(f'Built {page} pages: {HERE / "defence.pdf"}')

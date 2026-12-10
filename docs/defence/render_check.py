#!/usr/bin/env python3
"""Render all slides for human review; no live service or external upload."""
from pathlib import Path
import hashlib,json,sys
import pymupdf
src=Path(__file__).resolve().parent/'defence.pdf'
out=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/ops-ghv-defence-review')
out.mkdir(parents=True,exist_ok=True)
doc=pymupdf.open(src)
assert len(doc)==10
outside=[];full=[]
for i,page in enumerate(doc):
 assert (page.rect.width,page.rect.height)==(960,540)
 page.get_pixmap(matrix=pymupdf.Matrix(1.5,1.5),alpha=False).save(out/f'page-{i+1:02}.png')
 full.append(page.get_text())
 for b in page.get_text('dict')['blocks']:
  if b['type']!=0:continue
  for l in b['lines']:
   for s in l['spans']:
    x0,y0,x1,y1=s['bbox']
    if x0<0 or y0<0 or x1>960 or y1>540:outside.append({'page':i+1,'text':s['text'],'box':s['bbox']})
assert not outside,outside
joined='\n\n'.join(full)
for required in ('1,217','107,193','256.1','397dcdc3805f4719c3f86681ffa739dd','0.787','0.796','0.782','0.776','63/63'):
 assert required in joined,required
assert '\ufffd' not in joined
(out/'extracted.txt').write_text(joined)
report={'pages':len(doc),'page_size_pt':[960,540],'out_of_page_text':outside,'required_strings_present':True,'pdf_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'visual_review_required':True}
(out/'render-check.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))

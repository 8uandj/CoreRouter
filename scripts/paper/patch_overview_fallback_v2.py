#!/usr/bin/env python3
"""Patch only Figure 1's empty-mask branch, preserving its vector diagram.
Run with PyMuPDF available; original diagram retained as internal evidence.
"""
from pathlib import Path
import shutil,urllib.parse,xml.etree.ElementTree as ET
import pymupdf
R=Path(__file__).resolve().parents[2];E=R/'docs/AIO-mesh-rev1/evidence/version2_20261125'
p=R/'docs/AIO-mesh-rev1/figs/overview.pdf';before=E/'overview_before.pdf'
if not before.exists():shutil.copy2(p,before)
doc=pymupdf.open(before);page=doc[0]
# Retain the original box outline; remove only old label and cover warning icon.
rect=pymupdf.Rect(166.5,200.5,265.1,226.0)
page.add_redact_annot(rect,fill=(.9961,.8863,.8863));page.apply_redactions(images=0,graphics=0)
page.draw_rect(rect,color=None,fill=(.9961,.8863,.8863),overlay=True)
assert page.insert_textbox(pymupdf.Rect(167,203,264,225),'Guarded fallback search\nnone: NO_SAFE_ACTION',fontsize=6.5,fontname='helv',color=(.49,.11,.11),align=1)>0
color=(.20,.29,.39)
points=[pymupdf.Point(260,199.4),pymupdf.Point(260,178),pymupdf.Point(527,178),pymupdf.Point(527,158)]
shape=page.new_shape();shape.draw_polyline(points);shape.finish(color=color,width=.7,closePath=False);shape.commit()
page.draw_polyline([pymupdf.Point(524.8,162),pymupdf.Point(527,158),pymupdf.Point(529.2,162)],color=color,width=.7)
page.insert_text(pymupdf.Point(453,184.5),'pair found',fontsize=5.8,fontname='helv',color=color)
page.insert_textbox(pymupdf.Rect(217,179,257,193),'empty/invalid',fontsize=5.4,fontname='helv',color=(.49,.11,.11),align=1)
# Keep the embedded diagrams.net source consistent with the visible patch.
meta=doc.metadata;tree=ET.fromstring(urllib.parse.unquote(meta['subject']));cells=list(tree.iter('mxCell'))
box=next(c for c in cells if c.get('id')=='38');box.set('value','Guarded fallback search<br>none: NO_SAFE_ACTION');box.set('style',box.get('style')+'fontSize=9;')
root=next(tree.iter('root'));edge=ET.SubElement(root,'mxCell',{'id':'v2-fallback-pair-found','parent':box.get('parent'),'edge':'1','source':'38','target':'37','value':'pair found','style':'edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;fontSize=8;exitX=0.94;exitY=0;entryX=0;entryY=0.5;strokeColor=#334a63;'})
g=ET.SubElement(edge,'mxGeometry',{'relative':'1','as':'geometry'});a=ET.SubElement(g,'Array',{'as':'points'})
for x,y in [(360,248),(731,248),(731,218)]:ET.SubElement(a,'mxPoint',{'x':str(x),'y':str(y)})
meta['subject']=urllib.parse.quote(ET.tostring(tree,encoding='unicode'));doc.set_metadata(meta)
source=E/'overview_fallback.drawio';source.write_text(ET.tostring(tree,encoding='unicode'))
tmp=p.with_suffix('.v2.pdf');doc.save(tmp,garbage=4,deflate=True,use_objstms=1);doc.close();tmp.replace(p)
print('Patched only empty-mask fallback branch; original PDF and editable source retained in',E)

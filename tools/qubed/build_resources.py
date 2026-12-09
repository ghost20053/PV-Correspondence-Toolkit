"""Rebuild C04 print and editable resources. Requires reportlab and svglib.
Run from the repository root: python tools/qubed/build_resources.py
Content sources are assets/qubed/*-content.json. No QUBED project writes.
"""
from pathlib import Path
from html import escape
import json
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.graphics import renderPDF
from svglib.svglib import svg2rlg

OUT=Path('assets/qubed'); INK=HexColor('#18374a')
CSS='''body{font:16px/1.6 Arial,sans-serif;color:#18374a;max-width:850px;margin:40px auto;padding:0 24px}h1{font-size:30px;line-height:1.2}h2{font-size:20px}section{border-top:1px solid #ccd5dc;margin-top:32px;padding-top:24px}a{color:#12607d}p{overflow-wrap:anywhere}@media print{body{font-size:10pt;margin:0}section{break-before:page;border:0;margin:0;padding:0}section:first-of-type{break-before:auto}nav{display:none}@page{size:A4;margin:18mm}}'''
def footer(c,d):
 c.setStrokeColor(HexColor('#ccd5dc'));c.line(18*mm,16*mm,192*mm,16*mm)
 c.setFillColor(INK);c.setFont('Helvetica',8);c.drawString(18*mm,11*mm,'PV Toolkit | C04 | QUBED extension | 9 December 2026');c.drawRightString(192*mm,11*mm,str(d.page))
def document(source,stem,title):
 pages=json.loads((OUT/source).read_text(encoding='utf-8'))
 styles={k:ParagraphStyle(k,fontName=f,fontSize=size,leading=lead,textColor=INK,spaceAfter=gap) for k,f,size,lead,gap in [('title','Helvetica-Bold',20,24,14),('heading','Helvetica-Bold',11,14,6),('body','Helvetica',10,14,9)]}
 story=[];html=[]
 for i,page in enumerate(pages):
  if i:story.append(PageBreak())
  story.append(Paragraph(escape(page['title']),styles['title']));section='<section><h1>'+escape(page['title'])+'</h1>'
  for heading,*paras in page['sections']:
   story.append(Paragraph(escape(heading),styles['heading']));section+='<h2>'+escape(heading)+'</h2>'
   for p in paras:
    story.append(Paragraph(escape(p),styles['body']));section+='<p>'+escape(p)+'</p>'
  html.append(section+'</section>')
 SimpleDocTemplate(str(OUT/(stem+'.pdf')),pagesize=A4,rightMargin=18*mm,leftMargin=18*mm,topMargin=18*mm,bottomMargin=22*mm,title=title,author='Holden Phillips').build(story,onFirstPage=footer,onLaterPages=footer)
 (OUT/(stem+'.html')).write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+escape(title)+'</title><style>'+CSS+'</style><nav><a href="../../qubed.html">Back to QUBED resources</a><p>Editable HTML source; open in a text editor to adapt. PDF is the checked print edition.</p></nav><main>'+''.join(html)+'</main></html>',encoding='utf-8')

def svg():
 s=['<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 297 210" role="img" aria-labelledby="title desc"><title id="title">QUBED tabletop: verified virtual offsets, schematic arrangement</title><desc id="desc">Energy on the left and Gravity on the right in the chosen forward minus-X view. Cube centres 400 mm apart and 200 mm beyond hand-reset anchor. Hand activation band 200 to 400 mm. This is not a full-scale physical cloth reproduction.</desc><rect width="297" height="210" fill="white"/><g font-family="Arial, sans-serif" fill="#18374a">']
 def text(x,y,t,size=4,anchor='start'):s.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}">{escape(t)}</text>')
 def line(x,y,x2,y2,dash=''):s.append(f'<path d="M{x} {y}L{x2} {y2}" fill="none" stroke="#18374a" stroke-width="0.4"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
 text(14,16,'PV CORRESPONDENCE DESIGN TOOLKIT / C04',3.5);text(14,28,'QUBED tabletop arrangement',7)
 text(14,37,'SCHEMATIC ONLY - virtual offsets verified; physical cloth reproduction unverified.',3.8)
 s.append('<rect x="30" y="48" width="237" height="118" fill="none" stroke="#18374a" stroke-width="0.4"/>')
 line(148.5,48,148.5,166,'2 2');text(151,54,'Centre reference',3)
 for x,label,color in [(90,'2 / ENERGY','#9b2335'),(207,'1 / GRAVITY','#17618c')]:
  s.append(f'<g id="cube-{2 if x==90 else 1}"><rect x="{x-10}" y="64" width="20" height="20" fill="white" stroke="{color}" stroke-width="0.7"/></g>')
  line(x-3,74,x+3,74);line(x,71,x,77);text(x,91,label,4,'middle');text(x,97,'35 x 35 mm footprint',3,'middle')
 line(90,60,207,60);text(148.5,58,'400 mm between virtual centres',3,'middle')
 for x,label in [(102,'LEFT HAND'),(195,'RIGHT HAND')]:
  s.append(f'<g id="{label.lower().replace(" ","-")}"><rect x="{x-25}" y="128" width="50" height="25" rx="3" fill="white" stroke="#18374a" stroke-dasharray="2 1"/></g>')
  text(x,138,label,4,'middle');text(x,144,'Palm reference +',3,'middle');text(x,150,'Position to confirm',3,'middle')
 line(145.5,140,151.5,140);line(148.5,137,148.5,143)
 text(148.5,123,'Hand activation: 200-400 mm (3D sphere centres)',3.5,'middle')
 line(252,74,252,140);text(245,106,'200 mm',3,'end');text(245,111,'virtual forward offset',3,'end')
 text(148.5,161,'+ Midpoint reference: HandResetAnchor in the project',3,'middle')
 text(148.5,178,'PLAYER SIDE - FACE FORWARD INTO TABLE',4,'middle')
 text(14,190,'Diagram forward = Unreal world -X; right = +Y. Crosshairs indicate placement origins.',3.3)
 text(14,197,'Cloth edges, exact hand marks and physical face orientation require confirmation. Do not scale this sheet.',3.3)
 s.append('</g></svg>');(OUT/'QUBED_C04_Layout.svg').write_text(''.join(s),encoding='utf-8')
 d=svg2rlg(str(OUT/'QUBED_C04_Layout.svg'));c=canvas.Canvas(str(OUT/'QUBED_C04_Tabletop_Layout.pdf'),pagesize=landscape(A4));c.setTitle('C04 QUBED schematic tabletop layout');renderPDF.draw(d,c,0,0);c.save()

def markers():
 c=canvas.Canvas(str(OUT/'QUBED_C04_A4_Markers.pdf'),pagesize=A4);c.setTitle('C04 QUBED A4 placement markers')
 for n,label in enumerate(['LEFT HAND','RIGHT HAND','CUBE 1 / GRAVITY','CUBE 2 / ENERGY','PLAYER FACING DIRECTION'],1):
  c.setFillColor(INK);c.setStrokeColor(INK);c.setFont('Helvetica-Bold',10);c.drawString(18*mm,279*mm,'PV CORRESPONDENCE DESIGN TOOLKIT / C04')
  c.setFont('Helvetica-Bold',18);c.drawString(18*mm,264*mm,label)
  c.setFont('Helvetica',10);c.drawString(18*mm,253*mm,'A4 | Actual size / 100% | Disable Fit to page')
  cx,cy=105*mm,170*mm
  c.setDash(3,3);c.rect(cx-55*mm,cy-45*mm,110*mm,90*mm);c.setDash()
  c.setFont('Helvetica-Bold',12);c.drawCentredString(cx,cy+32*mm,label)
  if n in (3,4):
   c.rect(cx-17.5*mm,cy-17.5*mm,35*mm,35*mm);c.setFont('Helvetica',10);c.drawCentredString(cx,cy-26*mm,'35 x 35 mm footprint (solid line)')
  elif n<3:
   c.roundRect(cx-45*mm,cy-25*mm,90*mm,50*mm,4*mm);c.setFont('Helvetica',10);c.drawCentredString(cx,cy+12*mm,'PALM REFERENCE');c.drawCentredString(cx,cy-16*mm,'Fingers towards far edge')
  else:
   c.line(cx,cy-20*mm,cx,cy+20*mm);c.line(cx,cy+20*mm,cx-8*mm,cy+8*mm);c.line(cx,cy+20*mm,cx+8*mm,cy+8*mm)
  if n<5:c.line(cx-4*mm,cy,cx+4*mm,cy);c.line(cx,cy-4*mm,cx,cy+4*mm)
  c.setFont('Helvetica',10)
  lines=['Cut the dashed border. Attach at measured centres.','Hand-marker size is adaptable, not a detection-area specification.','Cube markers are placement aids, not QR tracking targets.','Measure both 50 mm references below before use.']
  for i,t in enumerate(lines):c.drawString(18*mm,(112-i*6)*mm,t)
  c.line(30*mm,55*mm,80*mm,55*mm);c.line(30*mm,53*mm,30*mm,57*mm);c.line(80*mm,53*mm,80*mm,57*mm);c.drawString(39*mm,49*mm,'50 mm horizontal')
  c.line(155*mm,35*mm,155*mm,85*mm);c.line(153*mm,35*mm,157*mm,35*mm);c.line(153*mm,85*mm,157*mm,85*mm);c.drawString(160*mm,59*mm,'50 mm')
  c.setFont('Helvetica',8);c.drawString(18*mm,15*mm,'C04 | Physical placement coordinates require confirmation');c.drawRightString(192*mm,15*mm,f'{n} / 5');c.showPage()
 c.save()

if __name__=='__main__':
 document('guide-content.json','QUBED_C04_Practitioner_Guide','C04 - QUBED practitioner guide')
 document('measurement-content.json','QUBED_C04_Measurement_Report','C04 - Measurement verification report')
 svg();markers()
 from adaptable_layout import build
 build(OUT)
 print('Built guide, measurement report, schematic PDF/SVG and five-page A4 markers.')

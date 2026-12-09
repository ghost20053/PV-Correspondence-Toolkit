"""Full-size SVG/PDF and geometrically identical overlapping A4 tiles."""
import json, math
from pathlib import Path
from html import escape
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4
from reportlab.graphics import renderPDF
from svglib.svglib import svg2rlg

def build(out):
 cfg=json.loads((out/'adaptable-layout.json').read_text())
 w,h=cfg['sheet_mm'];ox,oy=cfg['origin_from_top_left_mm'];tw,th=cfg['tile_mm'];overlap=cfg['overlap_mm']
 nx=math.ceil((w-overlap)/(tw-overlap));ny=math.ceil((h-overlap)/(th-overlap))
 s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc"><title id="title">QUBED adaptable full-scale setup</title><desc id="desc">Selected hand spacing 300 mm; cube spacing 400 mm; cubes 200 mm forward. Not an exact conference cloth reproduction.</desc><rect width="{w}" height="{h}" fill="white"/><g font-family="Arial, sans-serif" fill="#18374a">']
 def txt(x,y,t,size=4,anchor='middle'):s.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}">{escape(t)}</text>')
 def line(x,y,x2,y2,dash=''):
  s.append(f'<path d="M{x} {y}L{x2} {y2}" fill="none" stroke="#18374a" stroke-width="0.3"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
 def cross(x,y):line(x-3,y,x+3,y);line(x,y-3,x,y+3)
 def dim(x,y,x2,y2,label):
  line(x,y,x2,y2)
  if y==y2:
   line(x,y-2,x,y+2);line(x2,y-2,x2,y+2);txt((x+x2)/2,y-3,label,3.5)
  else:
   line(x-2,y,x+2,y);line(x2-2,y2,x2+2,y2);txt(x-4,(y+y2)/2,label,3.5,'end')
 txt(w/2,15,'PV TOOLKIT / C04 - QUBED ADAPTABLE SETUP',6)
 txt(w/2,24,'PROJECT-DERIVED / FULL SCALE / NOT AN EXACT CONFERENCE CLOTH COPY',4)
 txt(w/2,33,'Print at 100%. Selected hand spacing: 300 mm. Confirm tracked-hand alignment in the headset.',3.8)
 s.append(f'<rect x="0.3" y="0.3" width="{w-.6}" height="{h-.6}" fill="none" stroke="#18374a" stroke-width="0.3"/>')
 line(ox,45,ox,335,'2 2');txt(ox+4,48,'Centre line',3,'start')
 for name,(x,y) in cfg['centres_mm'].items():
  cx,cy=ox+x,oy-y;hand='hand' in name;rw,rh=cfg['hand_marker_mm'] if hand else (cfg['cube_edge_mm'],)*2
  label={'left_hand':'LEFT HAND','right_hand':'RIGHT HAND','energy':'CUBE 2 / ENERGY','gravity':'CUBE 1 / GRAVITY'}[name]
  s.append(f'<g id="{name}"><rect x="{cx-rw/2}" y="{cy-rh/2}" width="{rw}" height="{rh}" fill="none" stroke="#18374a" stroke-width="0.4"'+(' stroke-dasharray="2 1"' if hand else '')+'/></g>')
  cross(cx,cy);txt(cx,cy-rh/2-7,label,4.5);txt(cx,cy+rh/2+8,f'Centre ({x:+g}, {y:+g}) mm',3.3)
  if not hand:txt(cx,cy+rh/2+14,'35 x 35 mm footprint',3.3)
 dim(ox-200,65,ox+200,65,'400 mm cube centres - project-derived')
 dim(ox-150,254,ox+150,254,'300 mm hand centres - selected within 200-400 mm range')
 dim(525,oy-200,525,oy,'200 mm forward')
 cross(ox,oy);txt(ox,oy+9,'O (0,0)',3.3);txt(ox,oy+16,'Proposed hand midpoint',3.3)
 line(ox,230,ox,185);line(ox,185,ox-5,195);line(ox,185,ox+5,195);txt(ox,178,'FORWARD / +y',3.5)
 txt(w/2,351,'PLAYER SIDE - FACE INTO TABLE',5)
 txt(w/2,363,'Coordinates: x right, y forward. Project view: forward = world -X; right = +Y.',3.5)
 txt(w/2,372,'550 x 400 mm sheet and 90 x 50 mm hand areas are design choices, not measured cloth or detection bounds.',3.3)
 txt(w/2,381,'The 300 mm palm-reference spacing does not guarantee activation: tracked sphere centres and other gates matter.',3.3)
 txt(w/2,390,'Check real contact, QR orientation and repeatability. Small registration crosses are assembly aids, not placement origins.',3.3)
 # Shared crosses lie in each 10 mm overlap, with identical master coordinates on adjacent pages.
 for col in range(1,nx):
  x=col*(tw-overlap)+overlap/2
  for y in [55,160,240,320]:
   cross(x,y);txt(x+4,y+1,f'V{col}-{y}',2.3,'start')
 for row in range(1,ny):
  y=row*(th-overlap)+overlap/2
  for x in [30,210,390,530]:cross(x,y);txt(x+4,y+1,f'H{row}-{x}',2.3,'start')
 s.append('</g></svg>')
 svg=out/'QUBED_C04_Adaptable_Full_Scale.svg';svg.write_text(''.join(s),encoding='utf-8')
 drawing=svg2rlg(str(svg))
 c=canvas.Canvas(str(out/'QUBED_C04_Adaptable_Full_Scale.pdf'),pagesize=(w*mm,h*mm));c.setTitle('QUBED adaptable setup - full scale');renderPDF.draw(drawing,c,0,0);c.save()
 c=canvas.Canvas(str(out/'QUBED_C04_Adaptable_A4_Tiled.pdf'),pagesize=A4);c.setTitle('QUBED adaptable setup - A4 tiled assembly')
 c.setFont('Helvetica-Bold',17);c.drawString(18*mm,275*mm,'QUBED adaptable setup')
 c.setFont('Helvetica',11);c.drawString(18*mm,265*mm,'Assembly guide | 6 A4 tiles | Finished sheet 550 x 400 mm')
 lines=[
  'Project-derived adaptation, not an exact conference cloth reproduction.',
  'Selected hand centres: 300 mm apart (project activation band: 200-400 mm).',
  'Cube centres: 400 mm apart and 200 mm forward of the proposed hand midpoint.',
  'Cube footprints: 35 x 35 mm. Sheet and hand-area sizes are design choices.',
  '',
  '1. Print all pages on A4 at Actual size / 100%. Disable Fit to page.',
  '2. Measure BOTH 50 mm references on each tile before assembly.',
  '3. Arrange the six tiles as shown. Each tile has a 190 x 277 mm window',
  '   with 10 mm shared overlap. All tiles keep the same forward direction.',
  '4. On columns 2 and 3, trim the LEFT paper margin to the window border.',
  '   On row 2, trim the TOP paper margin to the window border.',
  '5. Lay each trimmed edge over the adjacent sheet, aligning the matching',
  '   labelled crosses in the 10 mm overlap. Tape on the reverse.',
  '6. Trim to the full sheet outer border; row 2 has unused paper below it.',
  '7. Remeasure 300 mm hand spacing, 400 mm cube spacing, 200 mm forward',
  '   offset and 35 mm footprints. Secure the sheet against movement.',
  '',
  'Place palm references at the hand crosshairs; confirm how those references',
  'relate to the tracked calibration-sphere centres. Height, movement and state',
  'checks also gate calibration. Verify physical contact and QR-face orientation',
  'in your setup. No physical print or headset test has been performed.',
 ]
 c.setFont('Helvetica',10)
 for i,t in enumerate(lines):c.drawString(18*mm,(248-i*6)*mm,t)
 for row in range(ny):
  for col in range(nx):
   x=25+col*54;y=76-row*26;c.rect(x*mm,y*mm,50*mm,23*mm);c.drawCentredString((x+25)*mm,(y+10)*mm,f'R{row+1} C{col+1} / tile {row*nx+col+1}')
 c.drawString(18*mm,25*mm,'Read C04 and the measurement report for sources and verification limits.');c.showPage()
 for row in range(ny):
  for col in range(nx):
   x0=col*(tw-overlap);y0=row*(th-overlap)
   c.saveState();p=c.beginPath();p.rect(10*mm,10*mm,tw*mm,th*mm);c.clipPath(p,stroke=0)
   renderPDF.draw(drawing,c,(10-x0)*mm,(297-10-h+y0)*mm);c.restoreState()
   c.setLineWidth(.3);c.rect(10*mm,10*mm,tw*mm,th*mm)
   c.setFont('Helvetica',7);c.drawString(10*mm,292*mm,f'C04 ADAPTABLE SETUP | R{row+1} C{col+1} | Tile {row*nx+col+1}/{nx*ny} | 100% / NO FIT')
   c.drawString(10*mm,5*mm,'NOT AN EXACT CONFERENCE CLOTH COPY')
   c.line(145*mm,5*mm,195*mm,5*mm)
   for x in (145,195):c.line(x*mm,4*mm,x*mm,6*mm)
   c.drawCentredString(170*mm,7*mm,'50 mm horizontal')
   c.line(5*mm,210*mm,5*mm,260*mm)
   for y in (210,260):c.line(4*mm,y*mm,6*mm,y*mm)
   c.saveState();c.translate(3*mm,235*mm);c.rotate(90);c.drawCentredString(0,0,'50 mm vertical');c.restoreState();c.showPage()
 c.save()

if __name__=='__main__':build(Path('assets/qubed'))

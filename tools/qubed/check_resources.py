"""Validate C04 local references and PDF print geometry. Run from repo root."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
from pypdf import PdfReader
from pypdf.generic import ContentStream
import json
import xml.etree.ElementTree as ET
class Links(HTMLParser):
 def __init__(self):super().__init__();self.links=[];self.ids=[]
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  if 'id' in d:self.ids.append(d['id'])
  for k in ['href','src']:
   if k in d:self.links.append(d[k])
files=[Path('qubed.html'),*Path('assets/qubed').glob('*.html')]
count=0
for p in files:
 parser=Links();parser.feed(p.read_text(encoding='utf-8'));assert len(parser.ids)==len(set(parser.ids)),p
 for link in parser.links:
  u=urlsplit(link)
  if u.scheme or u.netloc:continue
  target=(p.parent/unquote(u.path)) if u.path else p
  assert target.is_file(),(p,link)
  if u.fragment and target.suffix=='.html':
   check=Links();check.feed(target.read_text(encoding='utf-8'));assert u.fragment in check.ids,(p,link)
  count+=1
expected={'QUBED_C04_Practitioner_Guide.pdf':5,'QUBED_C04_Measurement_Report.pdf':4,'QUBED_C04_A4_Markers.pdf':5,'QUBED_C04_Tabletop_Layout.pdf':1}
expected.update({'QUBED_C04_Adaptable_Full_Scale.pdf':1,'QUBED_C04_Adaptable_A4_Tiled.pdf':7})
for name,n in expected.items():
 reader=PdfReader(Path('assets/qubed')/name);assert len(reader.pages)==n,(name,len(reader.pages))
 for page in reader.pages:
  assert page.extract_text().strip(),name
  wanted=(400,550) if 'Full_Scale' in name else (210,297)
  dims=sorted(float(x) for x in (page.mediabox.width,page.mediabox.height));assert all(abs(a-b/25.4*72)<.02 for a,b in zip(dims,wanted))
 if 'Markers' in name:
  for i in (2,3):
   ops=ContentStream(reader.pages[i].get_contents(),reader).operations
   rects=[args for args,op in ops if op==b're']
   assert any(abs(float(a[2])-35/25.4*72)<.001 and abs(float(a[3])-35/25.4*72)<.001 for a in rects)
cfg=json.loads(Path('assets/qubed/adaptable-layout.json').read_text())
root=ET.parse('assets/qubed/QUBED_C04_Adaptable_Full_Scale.svg').getroot();ns={'s':'http://www.w3.org/2000/svg'}
assert root.attrib['width']=='550mm' and root.attrib['height']=='400mm'
centres={}
for name in cfg['centres_mm']:
 rect=root.find(f"s:g/s:g[@id='{name}']/s:rect",ns)
 x,y,w,h=[float(rect.attrib[k]) for k in ('x','y','width','height')]
 centres[name]=(x+w/2,y+h/2)
 if name in ('energy','gravity'):assert (w,h)==(35,35)
assert centres['right_hand'][0]-centres['left_hand'][0]==300
assert centres['gravity'][0]-centres['energy'][0]==400
assert centres['left_hand'][1]-centres['energy'][1]==200
tiles=PdfReader('assets/qubed/QUBED_C04_Adaptable_A4_Tiled.pdf')
for i,page in enumerate(tiles.pages[1:]):
 row,col=divmod(i,3);ops=ContentStream(page.get_contents(),tiles).operations
 # Translation only: same master at native scale, cropped to the A4 window.
 want=[1,0,0,1,(10-col*180)*72/25.4,(297-10-400+row*267)*72/25.4]
 assert any(op==b'cm' and all(abs(float(a)-b)<.002 for a,b in zip(args,want)) for args,op in ops),(row,col)
 assert any(op in (b'W',b'W*') for _,op in ops)
 assert f'R{row+1} C{col+1}' in page.extract_text()
 # Both horizontal and vertical reference segments are exactly 50 mm.
 segments=[];last=None
 for args,op in ops:
  if op==b'm':last=[float(a) for a in args]
  if op==b'l' and last:
   end=[float(a) for a in args];segments.append((abs(end[0]-last[0]),abs(end[1]-last[1])));last=end
 length=50*72/25.4
 assert any(abs(dx-length)<.002 and dy<.002 for dx,dy in segments)
 assert any(abs(dy-length)<.002 and dx<.002 for dx,dy in segments)
print(f'Passed: {count} local C04 links/anchors; {sum(expected.values())} PDF pages; page sizes; 35 mm footprints; 300/400/200 mm offsets; six unscaled tile transforms; 50 mm references.')

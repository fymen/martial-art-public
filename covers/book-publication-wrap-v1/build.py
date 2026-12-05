"""Build coordinated back cover, provisional spine, and vector wraparound proofs."""
from pathlib import Path
import hashlib,json,re,shutil,subprocess
# ImageMagick 7 uses magick; Ubuntu 24.04 supplies ImageMagick 6 convert.
MAGICK = shutil.which('magick') or shutil.which('convert')
if not MAGICK:
    raise RuntimeError('ImageMagick 6 or 7 is required')

P=Path(__file__).resolve().parent
ROOT=P.parents[1]
OUT=ROOT/'covers/book-publication-wrap-v1'
OUT.mkdir(parents=True,exist_ok=True)
SPINE=12.0
FRONT=ROOT/'covers/book-publication-v1/cover-a5.pdf'
COPY=(P/'back-cover-copy.txt').read_text().strip().split('\n\n')
TAGLINE,*INTRO=COPY

reports={}
def build(name,required,width,height,dpi=300):
 src=P/(name+'.tex')
 for n in [1,2]:
  with (OUT/f'{name}-pass{n}.log').open('w') as log:
   subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error',f'-output-directory={OUT}',str(src)],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True)
 pdf=OUT/(name+'.pdf')
 log=(OUT/(name+'.log')).read_text()
 for bad in ['Missing character:','Overfull \\hbox','Overfull \\vbox']:
  assert bad not in log,(name,bad)
 info=subprocess.check_output(['pdfinfo',str(pdf)],text=True)
 assert re.search(r'Pages:\s+1\b',info),name
 dims=list(map(float,re.search(r'Page size:\s+([\d.]+) x ([\d.]+)',info).groups()))
 assert abs(dims[0]-width*72/25.4)<.1 and abs(dims[1]-height*72/25.4)<.1,dims
 text=re.sub(r'\s+','',subprocess.check_output(['pdftotext',str(pdf),'-'],text=True))
 for term in required:assert re.sub(r'\s+','',term) in text,(name,term)
 assert len(subprocess.check_output(['pdfimages','-list',str(pdf)],text=True).strip().splitlines())==2
 fonts=subprocess.check_output(['pdffonts',str(pdf)],text=True)
 assert all(re.search(r'\s+yes\s+yes\s+yes\s+',line) for line in fonts.splitlines()[2:]),fonts
 subprocess.run(['pdftoppm','-f','1','-l','1','-singlefile','-r',str(dpi),'-png',str(pdf),str(OUT/name)],check=True)
 subprocess.run([MAGICK,str(OUT/(name+'.png')),'-resize','1500x1050',str(OUT/(name+'-preview.png'))],check=True)
 reports[name]={'trim_mm':[width,height],'pdf_vector_only':True,'fonts_embedded':True,'text_checked':True,'layout_warnings':False,'sha256':hashlib.sha256(pdf.read_bytes()).hexdigest()}

build('back-cover',[TAGLINE,*INTRO,'不正经拳社出品'],148,210,400)
build('spine',['不正经拳论','风茂'],SPINE,210,400)
shutil.copyfile(FRONT,OUT/'front-cover.pdf')

build('wraparound',[TAGLINE,'内家拳研习心得','不正经拳社出品'],296+SPINE,210)

build('layout-proof',['封底','书脊12mm（示意）','正封面','条码及出版信息预留'],320+SPINE,234)
manifest={'series':'book-publication','style':{'paper':'#F7F4ED','type':'#303731','phoenix':'#8F3D32','font':'Source Han Serif SC'},'format':'A5','source_directory':str(P.relative_to(ROOT)),'front_source':str(FRONT.relative_to(ROOT)),'front_preserved_sha256':hashlib.sha256(FRONT.read_bytes()).hexdigest(),'spine_width_mm':SPINE,'spine_width_status':'illustrative only; not calculated from page count or paper','back_cover_heading':TAGLINE,'back_copy':INTRO,'barcode':'reserved blank in artwork; outlined only in layout-proof','production_status':'design sample; no bleed or final printer dimensions','outputs':reports}
(OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print('Built back cover, provisional spine, clean wraparound and annotated layout proof.')

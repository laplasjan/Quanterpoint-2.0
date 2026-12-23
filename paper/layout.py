from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor as H
from reportlab.lib.utils import ImageReader
from pathlib import Path
import math,json,re,html
D=Path('paper')
W,P=A4
L=58
COL=W-2*L
ink='#172c40'
deep='#102738'
green='#086D66'
tan='#AA4528'
grey='#496376'
pale='#E9F1F1'
rules='#C4D3D7'
for k,name in [('Serif','georgia'),('SerifB','georgiab'),('SerifI','georgiai'),('Sans','segoeui'),('SansB','segoeuib'),('SansI','segoeuii')]:
    font=Path('C:/Windows/Fonts')/(name+'.ttf')
    if not font.is_file():
        import matplotlib
        serif=k.startswith('Serif')
        family='DejaVuSerif' if serif else 'DejaVuSans'
        suffix='-Bold' if k.endswith('B') else ('-Italic' if serif else '-Oblique') if k.endswith('I') else ''
        font=Path(matplotlib.get_data_path())/'fonts'/'ttf'/(family+suffix+'.ttf')
    pdfmetrics.registerFont(TTFont(k,str(font)))
for k in ('Serif','Sans'):
    pdfmetrics.registerFontFamily(k,normal=k,bold=k+'B',italic=k+'I',boldItalic=k+'B')
bib=json.loads((D/'bibliography.json').read_text(encoding='utf-8'))
source=(D/'analysis.txt').read_text(encoding='utf-8')
pages=source.strip().split('\n---\n')
for char in set(source):
    if ord(char)>127 and ord(char) not in pdfmetrics.getFont('Serif').face.charToGlyph: print('Missing',char)
def rich(s):
    s=html.escape(s,quote=False)
    s=re.sub(r'\*([^*]+)\*',r'<i>\1</i>',s)
    s=re.sub(r'\[(\d+)\]',r'<a href="#cite\1" color="#086D66"><b>[\1]</b></a>',s)
    s=s.replace('p0 and p1','p<sub>0</sub> and p<sub>1</sub>')
    s=re.sub('10\\^−16','10<super>−16</super>',s)
    return s.replace(' × 10<super>', '\u00a0×\u00a010<super>')
def para(s,font,size,lead,col=ink,align=0,width=COL):
    style=ParagraphStyle('a',fontName=font,textColor=H(col),fontSize=size,leading=lead,alignment=align,splitLongWords=True)
    obj=Paragraph(s,style)
    return obj, obj.wrap(width,1000)[1]
def write(text,x,y,font,size,color=ink,align='left'):
    can.setFillColor(H(color))
    can.setFont(font,size)
    {'left':can.drawString,'right':can.drawRightString,'center':can.drawCentredString}[align](x,y,text)
def rule(x1,x2,y,col=rules,width=.65):
    can.setStrokeColor(H(col));can.setLineWidth(width);can.line(x1,y,x2,y)
def pngloc(path,w=None):
    pic=ImageReader(str(path))
    a,b=pic.getSize()
    if not w:w=min(COL-45,a*72/420)
    return pic,w,w*b/a
def parse(src):
    blocks=[]
    for ln in src.splitlines():
        if ln.startswith('| '):blocks[-1][2].append(ln[2:].split(' | '));continue
        if ln.startswith(': '):blocks.append(['table',ln[2:],[]]);continue
        if ln.startswith('@ '):
            key,cap=ln[2:].split('|');blocks.append(['fig',key,cap]);continue
        if ln.startswith('= '):blocks.append(['eq',ln[2:]]);continue
        token,_,s=ln.partition(' ')
        if token in ('#','##','+','!','%','&'):blocks.append([token,s]);continue
        if ln.strip():blocks.append(['p',ln])
    return blocks
allb=[parse(s) for s in pages]
counts={'eq':0,'fig':0,'table':0}
for block in allb:
    for row in block:
        if row[0] in counts:
            counts[row[0]]+=1
            row.append(counts[row[0]])
def reftext(r):
    key,auth,short,title,journal,v,pp,year,link,*num=r
    tail=(', <b>'+v+'</b>'+('('+num[0]+')' if num else '')+', '+pp) if v else ''
    when=(' ('+year+').' if year else '.')
    if key=='legacy':when='.'
    return rich(short)+'. '+rich(title)+'. <i>'+rich(journal)+'</i>'+tail+when
def reference_url(r):
    return r[8] if r[8].startswith('https') else 'https://doi.org/'+r[8]
def drawpage(blocks,pg,scale=1,draw=False):
    height=P-65
    y=height
    def add(s,font,size,lead,col,after,before=0,alignment=0):
        nonlocal y
        y-=before*scale
        q,h=para(s,font,size*scale,lead*scale,col,alignment)
        y-=h
        if draw:q.drawOn(can,L,y)
        y-=after*scale
    for ix,r in enumerate(blocks):
        tag,s=r[0:2]
        if tag=='!':add(s,'SerifB',31,37,ink,1)
        if tag=='+':add(s,'Serif',17.5,23,ink,12)
        if tag=='#':add(rich(s),'SerifB',19.2,24,ink,10,7 if ix else 0)
        if tag=='##':
            add(rich(s),'SansB',12.1,15,green,5,4 if ix else 0)
        if tag=='p':
            add(rich(s),'Serif',10.7,15.2,deep,8.35)
        if tag=='%':add(rich(s),'SansB',9.4,12.4,green,6,0)
        if tag=='fig':
            key,cap,no=r[1:]
            pic,w,h=pngloc(D/'figures'/(key+'.png'),COL*min(1.0,scale)*(.92 if key=='response' else 1))
            y-=6*scale+h
            if draw:can.drawImage(pic,(W-w)/2,y,w,h,mask='auto')
            add(f'<font color="{tan}"><b>Figure {no}.</b></font> '+rich(cap),'Sans',9.5,12.45,grey,11,5)
        if tag=='eq':
            no=r[-1]
            pic,w,h=pngloc(Path('output/math')/(str(no)+'.png'))
            y-=4*scale+h*scale
            if draw:
                can.drawImage(pic,(W-w*scale)/2,y,w*scale,h*scale,mask='auto')
                write('('+str(no)+')',W-L,y+h*scale/2-3,'Sans',9.4,grey,'right')
            y-=12*scale
        if tag=='table':
            rows,no=r[2:]
            add(f'<font color="{tan}"><b>Table {no}.</b></font> '+rich(s),'Sans',9.65,12.65,grey,6,3)
            fontSize=9.6*scale
            widths=[max(pdfmetrics.stringWidth(x,'SansB',fontSize) for x in col)+16 for col in zip(*rows)]
            total=sum(widths)
            widths=[v+(COL-total)/len(widths) for v in widths]
            if draw and total>COL:print('Wide',no,total)
            for i,rec in enumerate(rows):
                h=19.9*scale
                y-=h
                if draw:
                    can.setFillColor(H(ink if i==0 else '#edf3f3' if i%2 else '#ffffff'))
                    can.rect(L,y,COL,h,stroke=0,fill=1)
                    x=L
                    for j,cell in enumerate(rec):
                        edge=x+widths[j]-8 if j else x+8
                        write(cell,edge,y+h*.32,'SansB' if not i or not j else 'Sans',fontSize,
                              '#ffffff' if not i else ink,'right' if j else 'left')
                        x+=widths[j]
            if draw:rule(L,W-L,y)
            y-=12*scale
        if tag=='&':
            for index,item in enumerate(bib,1):
                f,h=para(reftext(item),'Serif',10*scale,13.4*scale,deep,width=COL-33)
                if draw:
                    can.bookmarkHorizontalAbsolute('cite'+str(index),y)
                    write('['+str(index)+']',L,y-10*scale,'SansB',10*scale,green)
                    f.drawOn(can,L+33,y-h)
                y-=h+2*scale
                if item[8]:
                    u=reference_url(item)
                    if draw:
                        write(u,L+33,y-9.2*scale,'Sans',9.35*scale,green)
                        can.linkURL(u,(L+33,y-12*scale,L+33+pdfmetrics.stringWidth(u,'Sans',9.35*scale),y),relative=0,thickness=0)
                    y-=12*scale
                y-=11*scale
    return y
Path('output').mkdir(exist_ok=True)
can=canvas.Canvas(str(Path('output')/'Quanterpoint_2_0.pdf'),pagesize=A4,pageCompression=1)
can.setAuthor('Quanterpoint 2.0 research manuscript')
can.setTitle('Quanterpoint 2.0 | Recovering two-voice coupling from a plucked-string mixture')
can.setSubject('Quantum music, sonification and audio analysis')
for i,page in enumerate(allb,1):
    can.bookmarkPage('page-'+str(i))
    can.addOutlineEntry(page[0][1],'page-'+str(i))
    write('QUANTERPOINT   /   2.0',L,P-36,'SansB',9,green)
    write('COMPUTER MUSIC     •     RESEARCH MANUSCRIPT',W-L,P-36,'Sans',8.4,grey,'right')
    rule(L,W-L,P-46)
    rule(L,W-L,44)
    write('Author review copy    /    23 December 2026',L,27,'Sans',8.5,grey)
    write(f'{i:02}   /   {len(pages):02}',W-L,27,'SansB',8.7,ink,'right')
    scale=1.04
    while drawpage(page,i,scale)<52 and scale>.80:scale-=.005
    end=drawpage(page,i,scale,True)
    print(i,round(scale,3),round(end),page[0][1])
    if end < 45:raise ValueError(f'Inspect page {i} for overflow')
    can.showPage()
can.save()

"""Gera o PDF do pré-projeto a partir do Markdown revisado, sem dados empíricos."""
from pathlib import Path
import re
from html import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parents[1]
FONT = Path('C:/Windows/Fonts')
for name, fname in [('Academic', 'arial.ttf'), ('AcademicBold', 'arialbd.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(FONT / fname)))
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyAcademic', fontName='Academic', fontSize=11, leading=16, alignment=TA_JUSTIFY, spaceAfter=9, splitLongWords=True))
styles.add(ParagraphStyle(name='TitleAcademic', fontName='AcademicBold', fontSize=23, leading=29, spaceAfter=22, alignment=TA_CENTER))
styles.add(ParagraphStyle(name='SubtitleAcademic', fontName='Academic', fontSize=15, leading=22, alignment=TA_CENTER, spaceAfter=25))
styles.add(ParagraphStyle(name='MetaAcademic', fontName='Academic', fontSize=12, leading=19, alignment=TA_CENTER, spaceAfter=15))
styles.add(ParagraphStyle(name='SectionAcademic', fontName='AcademicBold', fontSize=14, leading=20, spaceBefore=18, spaceAfter=10, keepWithNext=True))
styles.add(ParagraphStyle(name='SubAcademic', fontName='AcademicBold', fontSize=11.5, leading=17, spaceBefore=10, spaceAfter=8, keepWithNext=True))
styles.add(ParagraphStyle(name='BulletAcademic', parent=styles['BodyAcademic'], leftIndent=12, firstLineIndent=-9, spaceAfter=7))
styles.add(ParagraphStyle(name='RefAcademic', parent=styles['BodyAcademic'], fontSize=9.5, leading=14, alignment=0, spaceAfter=10))

def safe(text):
    return escape(text.replace('–','-').replace('—','-').replace('→',' > ').replace('×',' x '))

def footer(canvas, doc):
    canvas.setTitle('Pré-projeto - Mobilidade urbana e criminalidade em São Paulo')
    canvas.setAuthor('Élcio Costa Amorim Neto; Guilherme Alvarenga de Azevedo')
    if doc.page > 1:
        canvas.setFont('Academic', 8)
        canvas.setFillColor(HexColor('#555555'))
        canvas.drawString(54, 31, 'Mobilidade urbana e criminalidade em São Paulo | Pré-projeto')
        canvas.drawRightString(A4[0]-54, 31, str(doc.page-1))

text = (ROOT/'reports/pre_projeto.md').read_text(encoding='utf-8')
blocks = text.strip().split('\n\n')
story=[]
refs=False
cover=True
for b in blocks:
    b=b.strip()
    if b.startswith('# '):
        story += [Spacer(1,100),Paragraph(safe(b[2:]),styles['TitleAcademic'])]
    elif b.startswith('## Análise'):
        story.append(Paragraph(safe(b[3:]),styles['SubtitleAcademic']))
    elif cover and b.startswith('## 1 '):
        story.append(PageBreak()); cover=False
        story.append(Paragraph(safe(b[3:]), styles['SectionAcademic']))
    elif b.startswith('## '):
        if b=='## Referências':
            refs=True; story.append(PageBreak())
        story.append(Paragraph(safe(b[3:]),styles['SectionAcademic']))
    elif b.startswith('### '):
        story.append(Paragraph(safe(b[4:]),styles['SubAcademic']))
    elif b.startswith('- ') or re.match(r'^\d+\. ',b):
        for line in b.splitlines():
            if line.startswith('- '): line='• '+line[2:]
            story.append(Paragraph(safe(line),styles['BulletAcademic']))
    else:
        st=styles['MetaAcademic'] if cover else styles['RefAcademic'] if refs else styles['BodyAcademic']
        story.append(Paragraph(safe(b).replace('\n',' '),st))
output=ROOT/'output/pdf/pre_projeto_mobilidade_criminalidade_SP.pdf'
output.parent.mkdir(parents=True, exist_ok=True)
SimpleDocTemplate(str(output),pagesize=A4,rightMargin=54,leftMargin=54,topMargin=48,bottomMargin=53).build(story,onFirstPage=footer,onLaterPages=footer)
print(output)

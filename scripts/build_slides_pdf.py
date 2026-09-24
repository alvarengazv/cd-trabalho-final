from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from pypdf import PdfReader
root=Path.cwd()
output=root/'slides/pre_projeto_mobilidade_criminalidade_SP.pdf'
c=Canvas(str(output),pagesize=(960,540))
c.setTitle('Mobilidade urbana e criminalidade em São Paulo - Pré-projeto')
c.setAuthor('Élcio Costa Amorim Neto; Guilherme Alvarenga de Azevedo')
for n in range(1,13):
    c.drawImage(str(root/f'tmp/slides/slide-{n:02}.png'),0,0,width=960,height=540)
    c.showPage()
c.save()
assert len(PdfReader(output).pages)==12
print(output)

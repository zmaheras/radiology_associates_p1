"""Create a Word document containing only the four-corner chart."""
from io import BytesIO
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from logic import text_value


def shade(cell, color='29427F'):
    tc_pr = cell._tc.get_or_add_tcPr()
    shading = OxmlElement('w:shd'); shading.set(qn('w:fill'),color); tc_pr.append(shading)


def make_header(cell, heading):
    p=cell.paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=p.add_run(heading); r.bold=True; r.font.size=Pt(11); r.font.color.rgb=RGBColor(255,255,255)
    shade(cell)


def add_section(cell,label,value):
    p=cell.add_paragraph(); p.paragraph_format.space_after=Pt(2); p.add_run('•  '+label+':').bold=True
    p=cell.add_paragraph(text_value(value)); p.paragraph_format.space_after=Pt(5)


def make_document(name, chart, plan):
    doc=Document(); section=doc.sections[0]; section.orientation=WD_ORIENT.LANDSCAPE
    section.page_width=Inches(11); section.page_height=Inches(8.5)
    section.top_margin=section.bottom_margin=Inches(.45); section.left_margin=section.right_margin=Inches(.55)
    normal=doc.styles['Normal']; normal.font.name='Arial'; normal.font.size=Pt(9)
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    run=p.add_run('FOUR CORNER CHART TEMPLATE'); run.bold=True; run.font.size=Pt(17); run.font.color.rgb=RGBColor.from_string('29427F')
    if name.strip():
        p=doc.add_paragraph(name.strip()); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    outer=doc.add_table(rows=2,cols=2); outer.autofit=False
    for row in outer.rows:
        for c in row.cells: c.width=Inches(4.9)
    for cell,title in [(outer.cell(0,0),'Problem / Goals & Objectives'),(outer.cell(0,1),'Critical Issues / Deliverables'),(outer.cell(1,0),'Plan'),(outer.cell(1,1),'Accomplishments / Next Steps')]:
        table=cell.add_table(rows=1,cols=1); table.autofit=False; make_header(table.cell(0,0),title)
    c=outer.cell(0,0); add_section(c,'Problem Statement',chart.get('problem')); add_section(c,'Goals and Objectives (Quantified)',chart.get('goals'))
    c=outer.cell(0,1); add_section(c,'Critical Issues',chart.get('issues')); add_section(c,'Deliverables',chart.get('deliverables'))
    c=outer.cell(1,1); add_section(c,'Accomplishments',chart.get('accomplishments')); add_section(c,'Next Steps',chart.get('next_steps'))
    c=outer.cell(1,0); t=c.add_table(rows=1,cols=6); t.style='Table Grid'; t.autofit=False
    headers=['#','Task','Start Date','Due Date','Who','Status R/Y/G']; widths=[.3,1.35,.8,.8,.8,.7]
    for cell,text,width in zip(t.rows[0].cells,headers,widths):
        cell.width=Inches(width); cell.text=text
        for run in cell.paragraphs[0].runs: run.bold=True; run.font.size=Pt(8)
    for idx,row in enumerate(plan,1):
        cells=t.add_row().cells
        for cell,value,width in zip(cells,[idx]+[row.get(k,'') for k in headers[1:]],widths):
            cell.width=Inches(width); cell.text=text_value(value)
    buffer=BytesIO(); doc.save(buffer); buffer.seek(0); return buffer.getvalue()

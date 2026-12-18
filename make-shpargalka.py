# -*- coding: utf-8 -*-
import io, re, sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

src = r'D:\need\projects\UTILS\Continuum\docs\Шпаргалка-к-защите.md'
dst = r'D:\need\projects\UTILS\Continuum\docs\Шпаргалка-к-защите.docx'

text = io.open(src, encoding='utf-8').read()
lines = text.split('\n')

doc = Document()

# page setup: A4, margins
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.left_margin = Cm(1.8)
sec.right_margin = Cm(1.8)
sec.top_margin = Cm(1.6)
sec.bottom_margin = Cm(1.6)

# base styles
st = doc.styles['Normal']
st.font.name = 'Calibri'
st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Calibri')
st.paragraph_format.space_after = Pt(4)
st.paragraph_format.line_spacing = 1.05

for name, size, color, before, after in [
    ('Heading 1', 22, '1F3864', 0, 10),
    ('Heading 2', 16, '1F4E79', 18, 6),
    ('Heading 3', 13, '2E74B5', 12, 4),
    ('Heading 4', 11.5, '2E74B5', 8, 2),
]:
    s = doc.styles[name]
    s.font.name = 'Calibri'
    s.font.size = Pt(size)
    s.font.bold = True
    s.font.color.rgb = RGBColor.from_string(color)
    s.paragraph_format.space_before = Pt(before)
    s.paragraph_format.space_after = Pt(after)
    s.paragraph_format.keep_with_next = True
    # cyrillic font too
    rpr = s.element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts'); rpr.append(rf)
    rf.set(qn('w:ascii'), 'Calibri'); rf.set(qn('w:hAnsi'), 'Calibri'); rf.set(qn('w:eastAsia'), 'Calibri')

def add_runs(par, s, size=None):
    # parse **bold** and `code`
    parts = re.split(r'(\*\*[^*]+\*\*|`[^`]+`)', s)
    for part in parts:
        if not part:
            continue
        if part.startswith('**') and part.endswith('**') and len(part) > 4:
            r = par.add_run(part[2:-2]); r.bold = True
        elif part.startswith('`') and part.endswith('`') and len(part) > 2:
            r = par.add_run(part[1:-1]); r.font.name = 'Consolas'; r.font.size = Pt((size or 10.5) - 1.0)
            r.pr = r._r.get_or_add_rPr()
            rf = OxmlElement('w:rFonts'); rf.set(qn('w:ascii'), 'Consolas'); rf.set(qn('w:hAnsi'), 'Consolas'); r.pr.append(rf)
        else:
            r = par.add_run(part)
            if size: r.font.size = Pt(size)

def shade(par, fill='F2F2F2'):
    pPr = par._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), fill)
    pPr.append(shd)

def add_page_number_footer():
    footer = sec.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('Continuum · шпаргалка к защите · стр. ')
    r.font.size = Pt(8); r.font.color.rgb = RGBColor.from_string('808080')
    fld1 = OxmlElement('w:fldChar'); fld1.set(qn('w:fldCharType'), 'begin')
    it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = ' PAGE '
    fld2 = OxmlElement('w:fldChar'); fld2.set(qn('w:fldCharType'), 'end')
    run = p.add_run()
    run._r.append(fld1); run._r.append(it); run._r.append(fld2)
    run.font.size = Pt(8)

add_page_number_footer()

i = 0
n = len(lines)
first_h1 = True
while i < n:
    line = lines[i].rstrip('\r')
    if line.startswith('```'):
        # code block
        i += 1
        buf = []
        while i < n and not lines[i].startswith('```'):
            buf.append(lines[i]); i += 1
        i += 1
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2); p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.0
        rr = p.add_run('\n'.join(buf))
        rr.font.name = 'Consolas'; rr.font.size = Pt(8.5)
        rpr = rr._r.get_or_add_rPr()
        rf = OxmlElement('w:rFonts'); rf.set(qn('w:ascii'), 'Consolas'); rf.set(qn('w:hAnsi'), 'Consolas'); rpr.append(rf)
        shade(p)
        continue
    if line.startswith('|'):
        # table block
        block = []
        while i < n and lines[i].strip().startswith('|'):
            block.append(lines[i].strip()); i += 1
        rows = []
        for bl in block:
            if re.match(r'^\|[\s\-:|]+\|$', bl):
                continue
            cells = [c.strip() for c in bl.strip('|').split('|')]
            rows.append(cells)
        if rows:
            cols = max(len(r) for r in rows)
            tbl = doc.add_table(rows=0, cols=cols)
            tbl.style = 'Table Grid'
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            for ri, row in enumerate(rows):
                wr = tbl.add_row()
                for ci in range(cols):
                    cell = wr.cells[ci]
                    val = row[ci] if ci < len(row) else ''
                    val = val.replace('**', '')
                    cp = cell.paragraphs[0]
                    cp.paragraph_format.space_after = Pt(0)
                    r = cp.add_run(val)
                    r.font.size = Pt(8.5)
                    if ri == 0:
                        r.bold = True
                        tcPr = cell._tc.get_or_add_tcPr()
                        shd = OxmlElement('w:shd'); shd.set(qn('w:val'), 'clear'); shd.set(qn('w:fill'), 'DEEAF6'); tcPr.append(shd)
            doc.add_paragraph().paragraph_format.space_after = Pt(2)
        continue
    s = line.strip()
    if not s:
        i += 1; continue
    if s == '---':
        i += 1; continue
    if s.startswith('# '):
        if first_h1:
            p = doc.add_paragraph(style='Heading 1'); add_runs(p, s[2:]); first_h1 = False
        else:
            p = doc.add_heading(level=1); add_runs(p, s[2:])
    elif s.startswith('## '):
        p = doc.add_heading(level=2); add_runs(p, s[3:])
    elif s.startswith('### '):
        p = doc.add_heading(level=3); add_runs(p, s[4:])
    elif s.startswith('#### '):
        p = doc.add_heading(level=4); add_runs(p, s[5:])
    elif s.startswith('- '):
        p = doc.add_paragraph(style='List Bullet'); add_runs(p, s[2:]); p.paragraph_format.space_after = Pt(1)
    elif s.startswith('> '):
        p = doc.add_paragraph(); r = p.add_run(s[2:]); r.italic = True; r.font.color.rgb = RGBColor.from_string('555555')
    else:
        p = doc.add_paragraph(); add_runs(p, s)
    i += 1

doc.save(dst)
print('saved', dst)

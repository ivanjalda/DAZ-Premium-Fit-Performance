# -*- coding: utf-8 -*-
"""DAZ Performance - PPL 12-Week Pack PDF generator (reportlab).
Usage: python3 build_pdfs.py OUTDIR   -> builds EN + ES, complete + 3 levels (8 PDFs)."""
import os, sys
from reportlab.lib.pagesizes import letter, A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import inch, mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                PageBreak, NextPageTemplate, KeepTogether, Flowable, HRFlowable, Image)
from reportlab.platypus.tableofcontents import TableOfContents

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from content_ex import EX, MUSCLES
from content_prog import LEVELS, DAYS, DAY_FOCUS

LOGO = os.environ.get('DAZ_LOGO', os.path.join(HERE, 'logo-transparent.png'))
FD = '/usr/share/fonts/truetype/google-fonts/'
for n, f in [('P', 'Poppins-Regular'), ('P-B', 'Poppins-Bold'), ('P-I', 'Poppins-Italic'), ('P-BI', 'Poppins-BoldItalic'),
             ('P-M', 'Poppins-Medium'), ('P-L', 'Poppins-Light')]:
    pdfmetrics.registerFont(TTFont(n, FD + f + '.ttf'))
pdfmetrics.registerFontFamily('P', normal='P', bold='P-B', italic='P-I', boldItalic='P-BI')

RED = colors.HexColor('#E11D1D'); DRED = colors.HexColor('#9E0000'); GOLD = colors.HexColor('#C9A227')
INK = colors.HexColor('#111111'); GREY = colors.HexColor('#5B6270'); LIGHT = colors.HexColor('#F4F4F5')
GOLDBG = colors.HexColor('#FBF6E4'); REDBG = colors.HexColor('#FDECEC'); LINE = colors.HexColor('#D9DADF')
BLACK = colors.HexColor('#0B0B0B')

LANG = 'en'
def tx(en, es): return es if LANG == 'es' else en
def pick(pair): return pair[1] if LANG == 'es' else pair[0]
def fix_rir(s):
    if LANG == 'es':
        s = s.replace(' to ', ' a ').replace('(iso)', '(aisl.)')
    else:
        s = s.replace(' to ', ' to ')
    return s
def dash(s): return s.replace('-', '–')

def styles():
    S = {}
    S['body'] = ParagraphStyle('body', fontName='P', fontSize=9.2, leading=14.2, textColor=colors.HexColor('#23262D'), spaceAfter=5)
    S['small'] = ParagraphStyle('small', parent=S['body'], fontSize=7.6, leading=10.5, textColor=GREY, spaceAfter=2)
    S['cell'] = ParagraphStyle('cell', parent=S['body'], fontSize=8.2, leading=11.2, spaceAfter=0)
    S['cellb'] = ParagraphStyle('cellb', parent=S['cell'], fontName='P-B')
    S['cellc'] = ParagraphStyle('cellc', parent=S['cell'], alignment=TA_CENTER)
    S['cellsm'] = ParagraphStyle('cellsm', parent=S['cell'], fontSize=7.2, leading=9.6, textColor=GREY)
    S['th'] = ParagraphStyle('th', parent=S['cell'], fontName='P-B', textColor=GOLD, fontSize=7.8, leading=10)
    S['thc'] = ParagraphStyle('thc', parent=S['th'], alignment=TA_CENTER)
    S['h1'] = ParagraphStyle('h1', fontName='P-BI', fontSize=21, leading=25, textColor=INK, spaceBefore=2, spaceAfter=6)
    S['kick'] = ParagraphStyle('kick', fontName='P-B', fontSize=8, leading=10, textColor=RED, spaceAfter=1)
    S['h2'] = ParagraphStyle('h2', fontName='P-B', fontSize=12, leading=15, textColor=INK, spaceBefore=9, spaceAfter=4)
    S['h3'] = ParagraphStyle('h3', fontName='P-B', fontSize=9.6, leading=13, textColor=DRED, spaceBefore=5, spaceAfter=2)
    S['bul'] = ParagraphStyle('bul', parent=S['body'], leftIndent=13, bulletIndent=2, spaceAfter=2.5)
    S['callout'] = ParagraphStyle('callout', parent=S['body'], fontSize=8.8, leading=13.2, spaceAfter=0)
    S['toc0'] = ParagraphStyle('toc0', fontName='P-M', fontSize=10, leading=17, textColor=INK, leftIndent=0)
    S['big'] = ParagraphStyle('big', fontName='P-BI', fontSize=17, leading=19, textColor=INK, alignment=TA_CENTER)
    S['bigl'] = ParagraphStyle('bigl', parent=S['small'], alignment=TA_CENTER, fontSize=7.4)
    return S
S = styles()

def P(text, st='body', **kw): return Paragraph(text, S[st] if isinstance(st, str) else st, **kw)
def B(text): return Paragraph(text, S['bul'], bulletText='•')
def callout(text, bg=GOLDBG, bar=GOLD, width=None):
    t = Table([[Paragraph(text, S['callout'])]], colWidths=[width or CW[0]])
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), bg), ('LINEBEFORE', (0, 0), (0, -1), 3, bar),
                           ('LEFTPADDING', (0, 0), (-1, -1), 10), ('RIGHTPADDING', (0, 0), (-1, -1), 8),
                           ('TOPPADDING', (0, 0), (-1, -1), 6), ('BOTTOMPADDING', (0, 0), (-1, -1), 7)]))
    return t

class Heading(Paragraph):
    """H1 with TOC + outline hooks"""
    pass

def H1(kicker, title):
    p = Paragraph(title, S['h1']); p._toc = (0, title)
    return [Paragraph(kicker.upper(), S['kick']), p,
            HRFlowable(width=46, thickness=3, color=RED, spaceBefore=0, spaceAfter=9, hAlign='LEFT')]

CW = [0]  # content width holder

class DocT(BaseDocTemplate):
    def afterFlowable(self, f):
        if hasattr(f, '_toc'):
            lvl, text = f._toc
            key = 'h%d_%s' % (self.page, abs(hash(text)) % 100000)
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(text, key, lvl, 0)
            self.notify('TOCEntry', (lvl, text, self.page, key))

def draw_header_footer(c, doc, size, tag):
    w, h = size
    c.saveState()
    c.setFillColor(colors.white); c.rect(0, 0, w, h, stroke=0, fill=1)
    m = 42
    try:
        c.drawImage(LOGO, m - 4, h - 52, width=34, height=34, mask='auto', preserveAspectRatio=True)
    except Exception:
        pass
    c.setFillColor(INK); c.setFont('P-BI', 10.5); c.drawString(m + 34, h - 33, 'DAZ PERFORMANCE')
    c.setFillColor(GOLD); c.setFont('P-B', 6.4); c.drawString(m + 35, h - 42.5, 'PUSH / PULL / LEGS · ' + tx('12-WEEK PACK', 'PACK DE 12 SEMANAS'))
    c.setFillColor(GREY); c.setFont('P-M', 7.6); c.drawRightString(w - m, h - 36, tag)
    c.setStrokeColor(RED); c.setLineWidth(1.6); c.line(m, h - 56, w - m, h - 56)
    c.setStrokeColor(LINE); c.setLineWidth(0.6); c.line(m, 40, w - m, 40)
    c.setFillColor(GREY); c.setFont('P', 6.8)
    c.drawString(m, 28, 'dazperformance.com · © Community16 LLC · ' + tx('Educational content, not medical advice. Consult a physician before starting.',
                                                                            'Contenido educativo, no es consejo médico. Consulta a un médico antes de empezar.'))
    c.setFont('P-B', 8); c.setFillColor(INK); c.drawRightString(w - m, 28, str(doc.page))
    c.restoreState()

def draw_cover(c, doc, size, level_label, sub_label):
    w, h = size
    c.saveState()
    c.setFillColor(BLACK); c.rect(0, 0, w, h, stroke=0, fill=1)
    c.saveState()
    p = c.beginPath(); p.rect(0, h * 0.45, w, h * 0.55); c.clipPath(p, stroke=0, fill=0)
    c.linearGradient(0, h, 0, h * 0.45, (colors.HexColor('#3a0707'), BLACK), extend=False)
    c.restoreState()
    # diagonal lines
    c.setStrokeColor(colors.Color(1, 1, 1, alpha=0.035)); c.setLineWidth(1)
    x = -h
    while x < w:
        c.line(x, 0, x + h * 0.55, h); x += 22
    # gold corner frame
    c.setStrokeColor(GOLD); c.setLineWidth(1.2)
    m = 30
    c.line(m, h - m, m + 60, h - m); c.line(m, h - m, m, h - m - 60)
    c.line(w - m, m, w - m - 60, m); c.line(w - m, m, w - m, m + 60)
    # logo
    lw = w * 0.40
    c.drawImage(LOGO, (w - lw) / 2, h - lw - 40, width=lw, height=lw, mask='auto')
    y = h - lw - 75
    c.setFillColor(GOLD); c.setFont('P-B', 10.5)
    c.drawCentredString(w / 2, y, tx('12-WEEK HYPERTROPHY PROGRAM', 'PROGRAMA DE HIPERTROFIA DE 12 SEMANAS'))
    y -= 62
    for i, word in enumerate(['PUSH', 'PULL', 'LEGS']):
        c.setFillColor(colors.white if i != 1 else colors.white)
        c.setFont('P-BI', 62); c.drawCentredString(w / 2, y, word)
        if i < 2:
            y -= 58
    y -= 16
    c.setFillColor(RED); c.rect(w / 2 - 38, y, 76, 4, stroke=0, fill=1)
    y -= 34
    # pill
    c.setFont('P-BI', 13)
    tw = c.stringWidth(level_label, 'P-BI', 13) + 44
    c.setFillColor(RED); c.roundRect(w / 2 - tw / 2, y - 9, tw, 30, 15, stroke=0, fill=1)
    c.setFillColor(colors.white); c.drawCentredString(w / 2, y + 0.5, level_label)
    y -= 38
    c.setFillColor(colors.HexColor('#C9CBD2')); c.setFont('P', 9.5)
    for line in sub_label:
        c.drawCentredString(w / 2, y, line); y -= 14
    c.setFillColor(GOLD); c.setFont('P-BI', 10)
    c.drawCentredString(w / 2, 62, 'dazperformance.com')
    c.setFillColor(colors.HexColor('#7B8090')); c.setFont('P', 6.8)
    c.drawCentredString(w / 2, 46, '© Community16 LLC. ' + tx('Personal-use license. Educational content, not medical advice.', 'Licencia de uso personal. Contenido educativo, no es consejo médico.'))
    c.restoreState()

# ------------------------------------------------------------------ tables
def tstyle(extra=None, header=True):
    st = [('FONTNAME', (0, 0), (-1, -1), 'P'), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
          ('LEFTPADDING', (0, 0), (-1, -1), 5), ('RIGHTPADDING', (0, 0), (-1, -1), 5),
          ('TOPPADDING', (0, 0), (-1, -1), 3.2), ('BOTTOMPADDING', (0, 0), (-1, -1), 3.2),
          ('LINEBELOW', (0, 0), (-1, -1), 0.4, LINE)]
    if header:
        st += [('BACKGROUND', (0, 0), (-1, 0), BLACK), ('LINEBELOW', (0, 0), (-1, 0), 1.5, RED)]
    return TableStyle(st + (extra or []))

def zebra(n, start=1):
    return [('BACKGROUND', (0, i), (-1, i), LIGHT) for i in range(start, n, 2)]

def th(txts, center_from=1):
    return [Paragraph(t, S['th'] if i < center_from else S['thc']) for i, t in enumerate(txts)]

def sets_text(row, extra=0):
    ex, sets, reps, rir, rest, label = row
    return label if label else str(sets)

def day_table(level_key, day_key, width):
    L = LEVELS[level_key]; rows = L['days'][day_key]
    data = [th(['#', tx('Exercise', 'Ejercicio'), tx('Sets', 'Series'), tx('Reps', 'Reps'), 'RIR', tx('Rest', 'Descanso')], 2)]
    data[0][1] = Paragraph(tx('Exercise', 'Ejercicio'), S['th'])
    for i, r in enumerate(rows, 1):
        e = EX[r[0]]
        name = '<b>%s</b><br/><font size="7" color="#5B6270">%s</font>' % (pick(e['n']), pick(e['tip']))
        data.append([Paragraph(str(i), S['cellc']), Paragraph(name, S['cell']), Paragraph(sets_text(r), S['cellc']),
                     Paragraph(dash(r[2]), S['cellc']), Paragraph(fix_rir(r[3]), S['cellc']), Paragraph(r[4].replace(' min', ' min'), S['cellc'])])
    cw = [20, width - 20 - 46 - 62 - 62 - 58, 46, 62, 62, 58]
    t = Table(data, colWidths=cw, repeatRows=1)
    t.setStyle(tstyle(zebra(len(data))))
    return t

def day_block(level_key, dk, label, dayname, width):
    focus = pick(DAY_FOCUS[dk])
    head = Table([[Paragraph('<font color="#C9A227">%s</font>  <font color="white">%s</font>' % (dayname.upper(), label.upper()),
                             ParagraphStyle('dh', fontName='P-BI', fontSize=12, leading=15, textColor=colors.white)),
                   Paragraph(focus, ParagraphStyle('dhf', fontName='P', fontSize=7.4, leading=9.5, textColor=colors.HexColor('#C9CBD2'), alignment=2))]],
                 colWidths=[width * 0.38, width * 0.62])
    head.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), BLACK), ('LINEBEFORE', (0, 0), (0, 0), 4, RED), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                              ('LEFTPADDING', (0, 0), (-1, -1), 10), ('RIGHTPADDING', (0, 0), (-1, -1), 8), ('TOPPADDING', (0, 0), (-1, -1), 7), ('BOTTOMPADDING', (0, 0), (-1, -1), 7)]))
    return KeepTogether([head, day_table(level_key, dk, width), Spacer(1, 14)])

def week_table(level_key, width):
    L = LEVELS[level_key]
    data = [th([tx('Week', 'Sem.'), tx('Phase', 'Fase'), tx('Sets', 'Series'), tx('Target RIR', 'RIR objetivo'), tx('Focus', 'Enfoque')], 0)]
    ex = []
    for i, (wk, ph, sets, rir, focus) in enumerate(L['weeks'], 1):
        data.append([Paragraph('<b>%d</b>' % wk, S['cellc']), Paragraph(pick(ph), S['cellb']), Paragraph(pick(sets), S['cell']),
                     Paragraph(fix_rir(rir), S['cellc']), Paragraph(pick(focus), S['cell'])])
        if wk in L['deloads']: ex.append(('BACKGROUND', (0, i), (-1, i), GOLDBG))
        elif pick(ph) in ('Peak', 'Pico'): ex.append(('BACKGROUND', (0, i), (-1, i), REDBG))
    cw = [34, 72, 120, 62, width - 34 - 72 - 120 - 62]
    t = Table(data, colWidths=cw, repeatRows=1); t.setStyle(tstyle(ex)); return t

def volume_table(level_key, width):
    L = LEVELS[level_key]; base = {}; peak = {}
    for rows in L['days'].values():
        for r in rows:
            m = EX[r[0]]['m']; base[m] = base.get(m, 0) + r[1]; peak[m] = peak.get(m, 0) + r[1] + (1 if (EX[r[0]]['t'] == 'i' and L['iso_extra']) else 0)
    order = ['chest', 'back', 'shoulders', 'side_delt', 'rear_delt', 'traps', 'biceps', 'triceps', 'quads', 'hams', 'glutes', 'calves', 'abs']
    data = [th([tx('Muscle group', 'Grupo muscular'), tx('Hard sets / week', 'Series efectivas / semana'), tx('Peak-week sets', 'Series en semana pico')], 1)]
    for m in order:
        if m in base:
            data.append([Paragraph(pick(MUSCLES[m]), S['cell']), Paragraph(str(base[m]), S['cellc']), Paragraph(str(peak[m]), S['cellc'])])
    t = Table(data, colWidths=[width * 0.5, width * 0.25, width * 0.25], repeatRows=1)
    t.setStyle(tstyle(zebra(len(data)))); return t

def log_table(level_key, dk, width):
    L = LEVELS[level_key]; rows = L['days'][dk]
    hdr = [Paragraph(tx('Exercise', 'Ejercicio'), S['th']), Paragraph(tx('Target', 'Objetivo'), S['thc'])] + \
          [Paragraph(('W%d' if LANG == 'en' else 'S%d') % w, S['thc']) for w in range(1, 13)]
    sub = [Paragraph('<font color="#5B6270">%s</font>' % tx('weight x reps', 'peso x reps'), S['cellsm']), ''] + [''] * 12
    data = [hdr]
    ex = []
    for r in rows:
        e = EX[r[0]]
        data.append([Paragraph('<b>%s</b>' % pick(e['n']), ParagraphStyle('ln', parent=S['cell'], fontSize=7.4, leading=9.4)),
                     Paragraph('%s x %s' % (sets_text(r), dash(r[2])), S['cellc'])] + [''] * 12)
    cw = [150, 52] + [(width - 202) / 12.0] * 12
    t = Table(data, colWidths=cw, rowHeights=[20] + [34] * len(rows), repeatRows=1)
    st = [('GRID', (0, 1), (-1, -1), 0.5, LINE), ('BACKGROUND', (0, 0), (-1, 0), BLACK), ('LINEBELOW', (0, 0), (-1, 0), 1.5, RED),
          ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('LEFTPADDING', (0, 0), (-1, -1), 4), ('RIGHTPADDING', (0, 0), (-1, -1), 3)]
    for wk in L['deloads']:
        st.append(('BACKGROUND', (1 + wk, 1), (1 + wk, -1), GOLDBG))
    t.setStyle(TableStyle(st))
    return t

# ------------------------------------------------------------------ content blocks
def lvl_name(k): return pick(LEVELS[k]['name'])

def block_welcome(levels, complete):
    out = H1(tx('Start here', 'Empieza aquí'), tx('Welcome to your 12-week PPL pack', 'Bienvenido a tu pack PPL de 12 semanas'))
    out.append(P(tx('This is a complete Push / Pull / Legs hypertrophy program built around <b>two training days per muscle group, Monday to Saturday</b>, with progressive overload, planned deload weeks and a clear log so you always know what to do next. Everything is written to be used straight from your phone or printed.',
                    'Este es un programa completo de hipertrofia Push / Pull / Legs basado en <b>dos sesiones por grupo muscular, de lunes a sábado</b>, con sobrecarga progresiva, semanas de descarga planificadas y un registro claro para que siempre sepas qué toca. Está pensado para usarlo desde el móvil o impreso.')))
    out.append(P(tx('DAZ Performance is built by a trainer with formal education in sports coaching, sports supplementation, personal training and a master\'s degree in sports nutrition. The content is educational and based on widely accepted training principles. It does not promise specific results: progress depends on effort, consistency, sleep, nutrition and individual factors.',
                    'DAZ Performance está creado por un entrenador con formación en coaching deportivo, suplementación deportiva, entrenador personal y máster en nutrición deportiva. El contenido es educativo y se basa en principios de entrenamiento ampliamente aceptados. No promete resultados concretos: el progreso depende del esfuerzo, la constancia, el sueño, la alimentación y factores individuales.')))
    out.append(P(tx('What is inside', 'Qué incluye'), 'h2'))
    items = [tx('12-week programs with weekly progression, target RIR, sets and deload weeks', 'Programas de 12 semanas con progresión semanal, RIR objetivo, series y semanas de descarga'),
             tx('Exercise tables for all six sessions: sets, reps, RIR, rest and a quick tip', 'Tablas de ejercicios de las seis sesiones: series, repeticiones, RIR, descanso y un consejo rápido'),
             tx('Warm-up routines for push, pull and leg days', 'Rutinas de calentamiento para días de empuje, tirón y pierna'),
             tx('Technique cues for every exercise', 'Claves de técnica de cada ejercicio'),
             tx('Gym and home substitutions for every exercise', 'Sustituciones de gimnasio y de casa para cada ejercicio'),
             tx('Printable training log for every session plus a body and recovery tracker', 'Registro de entrenamiento imprimible de cada sesión y seguimiento de cuerpo y recuperación'),
             tx('Nutrition and recovery basics for muscle gain or fat loss (general education)', 'Bases de nutrición y recuperación para ganar músculo o perder grasa (educación general)')]
    for i in items: out.append(B(i))
    if complete:
        out.append(P(tx('Your pack contains three levels: <b>Beginner</b>, <b>Intermediate</b> and <b>Advanced</b>. Pick the one that matches your experience (see the next page), run the 12 weeks, then decide whether to repeat or move up.',
                        'Tu pack contiene tres niveles: <b>Principiante</b>, <b>Intermedio</b> y <b>Avanzado</b>. Elige el que encaje con tu experiencia (mira la página siguiente), completa las 12 semanas y decide si repetir o subir de nivel.')))
    out.append(PageBreak() if complete else Spacer(1, 6))
    toc = TableOfContents(); toc.levelStyles = [S['toc0']]; toc.dotsMinLevel = 0
    out.append(P(tx('Contents', 'Contenido'), 'h2')); out.append(toc)
    out.append(PageBreak())
    return out

def block_choose(levels):
    out = H1(tx('Before you start', 'Antes de empezar'), tx('Choose your level and your week', 'Elige tu nivel y tu semana'))
    data = [th([tx('Level', 'Nivel'), tx('Who it is for', 'Para quién es'), tx('Session', 'Sesión')], 0)]
    for k in ['beginner', 'intermediate', 'advanced']:
        L = LEVELS[k]
        data.append([Paragraph('<b>%s</b>' % pick(L['name']), S['cell']), Paragraph(pick(L['who']), S['cell']),
                     Paragraph('%s %s<br/>%s' % (L['stats'][1][0], tx('min', 'min'), L['stats'][0][0] + ' ' + tx('exercises', 'ejercicios')), S['cell'])])
    t = Table(data, colWidths=[78, CW[0] - 78 - 92, 92]); t.setStyle(tstyle(zebra(len(data)))); out.append(t)
    out.append(Spacer(1, 4))
    out.append(P(tx('Not sure? Start one level lower. If every set feels easy after week 3 and your technique is strict, move up next cycle.',
                    '¿No lo tienes claro? Empieza un nivel por debajo. Si tras la semana 3 todas las series te parecen fáciles y tu técnica es estricta, sube en el siguiente ciclo.'), 'small'))
    out.append(P(tx('Your training week', 'Tu semana de entrenamiento'), 'h2'))
    data = [th([tx('Day', 'Día'), tx('Session', 'Sesión'), tx('Main focus', 'Enfoque principal')], 0)]
    names_en = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
    names_es = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado']
    for i, (dk, lab, de, ds) in enumerate(DAYS):
        data.append([Paragraph('<b>%s</b>' % (names_es[i] if LANG == 'es' else names_en[i]), S['cell']), Paragraph('<b>%s</b>' % pick(lab), S['cell']), Paragraph(pick(DAY_FOCUS[dk]), S['cell'])])
    data.append([Paragraph('<b>%s</b>' % tx('Sunday', 'Domingo'), S['cell']), Paragraph('<b>%s</b>' % tx('Rest', 'Descanso'), S['cell']), Paragraph(tx('Walk, stretch, sleep well, prepare your week', 'Camina, estira, duerme bien y prepara tu semana'), S['cell'])])
    t = Table(data, colWidths=[78, 78, CW[0] - 156]); t.setStyle(tstyle(zebra(len(data)))); out.append(t)
    out.append(Spacer(1, 6))
    out.append(P(tx('Flexible options', 'Opciones flexibles'), 'h3'))
    out.append(B(tx('<b>Only 3 days available?</b> Run the A sessions only (Push A, Pull A, Legs A) on Monday, Wednesday and Friday. Progression rules stay the same. Progress is slower but steady.',
                    '<b>¿Solo 3 días disponibles?</b> Haz solo las sesiones A (Push A, Pull A, Legs A) lunes, miércoles y viernes. Las reglas de progresión son las mismas. El progreso es más lento pero constante.')))
    out.append(B(tx('<b>Missed a session?</b> Do not double up. Continue with the next session in the order and let the week slide. Missed a full week or more? Restart the same week with weights 5-10% lighter.',
                    '<b>¿Te saltaste una sesión?</b> No dobles sesiones. Sigue con la siguiente en orden y deja que la semana se desplace. ¿Una semana entera o más? Repite la misma semana con pesos un 5-10% más ligeros.')))
    out.append(B(tx('<b>Schedule shift:</b> any 6 days work, as long as you keep the order Push, Pull, Legs and one rest day per week.',
                    '<b>Cambio de calendario:</b> sirven otros 6 días, siempre que respetes el orden Push, Pull, Legs y un día de descanso a la semana.')))
    out.append(P(tx('Equipment', 'Material'), 'h2'))
    out.append(P(tx('Full gym access is assumed (barbell, dumbbells, cable station, a few machines, pull-up bar, bench). Every exercise has a gym alternative and a home alternative in the substitutions section, so you can adapt the program with dumbbells, bands, a backpack and a bench or chair.',
                    'Se asume acceso a un gimnasio completo (barra, mancuernas, poleas, algunas máquinas, barra de dominadas, banco). Cada ejercicio tiene una alternativa de gimnasio y otra de casa en la sección de sustituciones, para adaptar el programa con mancuernas, bandas, una mochila y un banco o silla.')))
    out.append(PageBreak())
    return out

def block_rules():
    out = H1(tx('How it works', 'Cómo funciona'), tx('Progression, RIR and rest', 'Progresión, RIR y descanso'))
    out.append(P(tx('How to read the tables', 'Cómo leer las tablas'), 'h2'))
    data = [th([tx('Column', 'Columna'), tx('Meaning', 'Significado')], 0)]
    rows = [(tx('Sets', 'Series'), tx('Hard working sets after warm-up. "1+3" means 1 top set at the target RIR, then 3 back-off sets using about 8-10% less weight.',
                                      'Series de trabajo tras el calentamiento. "1+3" significa 1 serie top al RIR objetivo y 3 series de descarga con un 8-10% menos de peso.')),
            (tx('Reps', 'Reps'), tx('Rep range. Pick a weight that lets you stay inside the range at the target RIR.', 'Rango de repeticiones. Elige un peso con el que te mantengas dentro del rango al RIR objetivo.')),
            ('RIR', tx('Reps In Reserve: how many clean reps you could still do. "3 to 1" means start the block at 3 and finish close to 1.',
                       'Repeticiones en reserva: cuántas repeticiones limpias podrías hacer aún. "3 a 1" significa empezar el bloque en 3 y acabar cerca de 1.')),
            (tx('Rest', 'Descanso'), tx('Minimum rest between sets. Longer on heavy compounds, shorter on isolation work.', 'Descanso mínimo entre series. Más largo en compuestos pesados y más corto en aislamiento.'))]
    for a, b in rows: data.append([Paragraph('<b>%s</b>' % a, S['cell']), Paragraph(b, S['cell'])])
    t = Table(data, colWidths=[60, CW[0] - 60]); t.setStyle(tstyle(zebra(len(data)))); out.append(t)
    out.append(P(tx('The RIR scale', 'La escala RIR'), 'h2'))
    data = [th(['RIR', tx('How it feels', 'Cómo se siente')], 0)]
    for a, b in [('4+', tx('Easy. Fast bar speed, you could do many more reps.', 'Fácil. Barra rápida, podrías hacer muchas más repeticiones.')),
                 ('3', tx('Comfortable work. The last rep is clearly controlled.', 'Trabajo cómodo. La última repetición sale claramente controlada.')),
                 ('2', tx('Challenging. The last rep slows down but form is perfect.', 'Exigente. La última repetición se ralentiza pero la técnica es perfecta.')),
                 ('1', tx('Very hard. One more rep might be possible, not two.', 'Muy duro. Quizá una repetición más, no dos.')),
                 ('0', tx('Technical limit. No more clean reps. Use only where the program says so.', 'Límite técnico. Ninguna repetición limpia más. Úsalo solo donde el programa lo indique.'))]:
        data.append([Paragraph('<b>%s</b>' % a, S['cellc']), Paragraph(b, S['cell'])])
    t = Table(data, colWidths=[60, CW[0] - 60]); t.setStyle(tstyle(zebra(len(data)))); out.append(t)
    out.append(P(tx('Most people overestimate how many reps they have left. Be honest and never count sloppy reps.', 'La mayoría sobreestima las repeticiones que le quedan. Sé honesto y nunca cuentes repeticiones con mala técnica.'), 'small'))
    out.append(P(tx('Progressive overload: double progression', 'Sobrecarga progresiva: doble progresión'), 'h2'))
    out.append(B(tx('Choose a weight that puts you near the <b>bottom of the rep range</b> at the target RIR.', 'Elige un peso con el que estés cerca de la <b>parte baja del rango</b> al RIR objetivo.')))
    out.append(B(tx('Each session, try to add <b>one rep to every set</b> with the same weight.', 'En cada sesión intenta añadir <b>una repetición en cada serie</b> con el mismo peso.')))
    out.append(B(tx('When all sets reach the <b>top of the range</b> at the target RIR, increase the weight next session by the smallest step and return to the bottom of the range.',
                    'Cuando todas las series lleguen al <b>tope del rango</b> al RIR objetivo, sube el peso en la siguiente sesión con el salto más pequeño y vuelve a la parte baja del rango.')))
    out.append(callout(tx('<b>Typical weight steps:</b> upper body 2.5-5 lb (1-2.5 kg); lower body 5-10 lb (2.5-5 kg); machines and cables: one pin or plate. If you miss the bottom of the range, keep the weight, or drop 5% and rebuild. One bad session is noise, three in a row is a signal to deload or sleep more.',
                        '<b>Saltos de peso habituales:</b> tren superior 1-2,5 kg; tren inferior 2,5-5 kg; máquinas y poleas: una clavija o un disco. Si no llegas a la parte baja del rango, mantén el peso o baja un 5% y reconstruye. Una mala sesión es ruido; tres seguidas son una señal para descargar o dormir más.')))
    out.append(P(tx('Tempo, range of motion and rest', 'Tempo, rango de movimiento y descanso'), 'h2'))
    out.append(B(tx('Lower for about <b>2 seconds</b>, no bouncing, lift with intent. Use the full range of motion you can control.', 'Baja en unos <b>2 segundos</b>, sin rebotes, y sube con intención. Usa todo el rango de movimiento que puedas controlar.')))
    out.append(B(tx('Rest <b>2-3 minutes</b> on heavy compound lifts and <b>60-90 seconds</b> on isolation work. Longer rest usually means better performance on the next set.', 'Descansa <b>2-3 minutos</b> en los compuestos pesados y <b>60-90 segundos</b> en aislamiento. Descansar más suele significar mejor rendimiento en la siguiente serie.')))
    out.append(B(tx('Train in the listed order: the first exercises get your best energy.', 'Entrena en el orden indicado: los primeros ejercicios reciben tu mejor energía.')))
    out.append(P(tx('Deload weeks', 'Semanas de descarga'), 'h2'))
    out.append(P(tx('Deloads are planned, not a sign of weakness. Cut sets by about one third (minimum 2 per exercise), keep the same reps, reduce weights by about 10% and stay at RIR 4. Fatigue drops, and you come back ready to beat your numbers.',
                    'Las descargas están planificadas y no son una señal de debilidad. Reduce las series en un tercio (mínimo 2 por ejercicio), mantén las repeticiones, baja los pesos un 10% y quédate en RIR 4. La fatiga baja y vuelves listo para superar tus marcas.')))
    out.append(PageBreak())
    return out

def block_warmup():
    out = H1(tx('Warm-up', 'Calentamiento'), tx('Warm-ups for every session', 'Calentamientos para cada sesión'))
    out.append(P(tx('Spend 8-10 minutes. Start with 3-5 minutes of easy bike, rower or brisk walking, then do the matching routine below, then ramp up the first exercise.',
                    'Dedica 8-10 minutos. Empieza con 3-5 minutos de bici, remo o caminata rápida, haz la rutina que corresponda y después sube progresivamente en el primer ejercicio.')))
    groups = [
        (tx('Push day routine', 'Rutina de día Push'), [
            (tx('Arm circles', 'Círculos de brazos'), '2 x 10 ' + tx('each way', 'por sentido')), (tx('Band pull-aparts', 'Aperturas con banda'), '2 x 15'),
            (tx('Scapular push-ups', 'Flexiones escapulares'), '2 x 10'), (tx('Thoracic rotations (open books)', 'Rotaciones torácicas (libro abierto)'), '8 ' + tx('per side', 'por lado')),
            (tx('Light band external rotation', 'Rotación externa con banda ligera'), '2 x 12')]),
        (tx('Pull day routine', 'Rutina de día Pull'), [
            (tx('Cat-cow', 'Gato-vaca'), '8'), (tx('Active hang from the bar', 'Colgado activo en la barra'), '2 x 20-30 s'),
            (tx('Band pull-aparts', 'Aperturas con banda'), '2 x 15'), (tx('Scapular pull-ups', 'Dominadas escapulares'), '2 x 8'),
            (tx('Light band external rotation', 'Rotación externa con banda ligera'), '2 x 12')]),
        (tx('Leg day routine', 'Rutina de día Legs'), [
            (tx('Ankle rocks', 'Balanceos de tobillo'), '10 ' + tx('per side', 'por lado')), (tx('90/90 hip switches', 'Cambios de cadera 90/90'), '8 ' + tx('per side', 'por lado')),
            (tx('Bodyweight squat with 2 s pause', 'Sentadilla con peso corporal y pausa de 2 s'), '2 x 10'), (tx('Glute bridge', 'Puente de glúteo'), '2 x 12'),
            (tx('Leg swings', 'Balanceos de pierna'), '10 ' + tx('per side', 'por lado'))])]
    for title, items in groups:
        out.append(P(title, 'h2'))
        data = [th([tx('Drill', 'Ejercicio'), tx('Dose', 'Dosis')], 0)] + [[Paragraph(a, S['cell']), Paragraph(b, S['cell'])] for a, b in items]
        t = Table(data, colWidths=[CW[0] - 120, 120]); t.setStyle(tstyle(zebra(len(data)))); out.append(t)
    out.append(P(tx('Ramp-up sets for your first heavy exercise', 'Series de aproximación para tu primer ejercicio pesado'), 'h2'))
    data = [th([tx('Set', 'Serie'), tx('Weight', 'Peso'), tx('Reps', 'Reps')], 0)]
    for a, b, c in [('1', tx('about 50% of work weight', 'aprox. 50% del peso de trabajo'), '8'), ('2', tx('about 70%', 'aprox. 70%'), '5'),
                    ('3', tx('about 85%', 'aprox. 85%'), '2-3'), (tx('Work sets', 'Series de trabajo'), tx('100% of work weight', '100% del peso de trabajo'), tx('as listed', 'según tabla'))]:
        data.append([Paragraph(a, S['cell']), Paragraph(b, S['cell']), Paragraph(c, S['cell'])])
    t = Table(data, colWidths=[90, CW[0] - 180, 90]); t.setStyle(tstyle(zebra(len(data)))); out.append(t)
    out.append(P(tx('The other exercises need only one light set of 8-10 reps before the work sets. Rest 60 seconds between warm-up sets, do not turn the warm-up into a workout.',
                    'Los demás ejercicios solo necesitan una serie ligera de 8-10 repeticiones antes de las series de trabajo. Descansa 60 segundos entre series de calentamiento y no conviertas el calentamiento en un entrenamiento.'), 'small'))
    out.append(PageBreak())
    return out

def block_level(k, part_no=None, complete=False):
    L = LEVELS[k]; w = CW[0]
    kick = (tx('Part %d', 'Parte %d') % part_no + ' · ' if part_no else '') + tx('Program', 'Programa')
    out = H1(kick, lvl_name(k).upper() + ' · ' + tx('12 weeks', '12 semanas'))
    out.append(P(pick(L['who'])))
    cells = []
    for big, en, es in L['stats']:
        cells.append([Paragraph(big, S['big']), Paragraph((es if LANG == 'es' else en).upper(), S['bigl'])])
    t = Table([[c[0] for c in cells], [c[1] for c in cells]], colWidths=[w / 3.0] * 3)
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), LIGHT), ('LINEBEFORE', (1, 0), (2, -1), 0.8, colors.white), ('TOPPADDING', (0, 0), (-1, 0), 9), ('BOTTOMPADDING', (0, 1), (-1, 1), 9),
                           ('LINEABOVE', (0, 0), (-1, 0), 2.5, RED), ('ALIGN', (0, 0), (-1, -1), 'CENTER')]))
    out += [Spacer(1, 4), t, Spacer(1, 6)]
    out.append(P(tx('Your 12-week progression', 'Tu progresión de 12 semanas'), 'h2'))
    out.append(week_table(k, w))
    out.append(P(tx('Shaded gold: deload weeks. Shaded red: peak weeks. The table sets the target RIR for every exercise that week; the exercise tables show the RIR range across the block.',
                    'Dorado: semanas de descarga. Rojo claro: semanas pico. La tabla fija el RIR objetivo de cada ejercicio esa semana; las tablas de ejercicios muestran el rango de RIR a lo largo del bloque.'), 'small'))
    out.append(PageBreak())
    out += H1(kick, tx('%s · Session tables', '%s · Tablas de sesión') % lvl_name(k))
    out.append(P(tx('Sets shown are for full-volume weeks. Apply the week table for week-by-week changes (set cuts, extra sets and RIR). Always warm up first.',
                    'Las series mostradas son las de semanas de volumen completo. Aplica la tabla semanal para los cambios semana a semana (reducciones, series extra y RIR). Calienta siempre antes.'), 'small'))
    for dk, lab, de, ds in DAYS:
        out.append(day_block(k, dk, pick(lab), tx(de, ds), w))
    out.append(KeepTogether([P(tx('Weekly volume (hard sets per muscle group)', 'Volumen semanal (series efectivas por grupo muscular)'), 'h2'), volume_table(k, w * 0.78)]))
    out.append(P(tx('Direct sets only. Compound lifts also train secondary muscles, so total stimulus is higher. Beginners follow the lower-volume week 1 and should never chase soreness.',
                    'Solo series directas. Los compuestos también trabajan músculos secundarios, así que el estímulo total es mayor. Los principiantes siguen la semana 1 de menor volumen y no deben perseguir las agujetas.'), 'small'))
    out.append(PageBreak())
    return out

def block_logs(k, last=False):
    out = []
    for n, (dk, lab, de, ds) in enumerate(DAYS):
        if n == 0:
            out += H1(tx('Tracking', 'Seguimiento'), tx('Training log \u00b7 %s', 'Registro de entrenamiento \u00b7 %s') % lvl_name(k))
        else:
            out += [Paragraph((tx('Training log', 'Registro de entrenamiento') + ' \u00b7 ' + lvl_name(k)).upper(), S['kick']),
                    Paragraph('%s \u00b7 %s' % (tx(de, ds).upper(), pick(lab).upper()), S['h1']),
                    HRFlowable(width=46, thickness=3, color=RED, spaceBefore=0, spaceAfter=9, hAlign='LEFT')]
        out.append(P('<b>%s \u00b7 %s</b> \u2013 %s' % (tx(de, ds), pick(lab), pick(DAY_FOCUS[dk])), 'body'))
        out.append(log_table(k, dk, LCW[0]))
        out.append(Spacer(1, 8))
        out.append(P(tx('Write your top-set <b>weight x reps</b> for each exercise every week. Gold columns are deload weeks. Beat last week by one rep or a small weight step where the plan allows.',
                        'Anota el <b>peso x repeticiones</b> de tu serie principal de cada ejercicio cada semana. Las columnas doradas son semanas de descarga. Supera la semana anterior con una repetición o un pequeño salto de peso cuando el plan lo permita.'), 'small'))
        notes = Table([[Paragraph(tx('Notes: sleep, energy, pain, ideas for next week', 'Notas: sueño, energía, molestias, ideas para la próxima semana'), S['cellsm'])], ['']], colWidths=[LCW[0]], rowHeights=[16, 46])
        notes.setStyle(TableStyle([('BOX', (0, 0), (-1, -1), 0.5, LINE), ('LINEBELOW', (0, 0), (-1, 0), 0.5, LINE)]))
        out += [Spacer(1, 6), notes]
        nxt = 'portrait' if (last and dk == 'LB') else 'landscape'
        out += [NextPageTemplate(nxt), PageBreak()]
    return out

def block_tracker():
    out = H1(tx('Tracking', 'Seguimiento'), tx('Body and recovery tracker', 'Seguimiento de cuerpo y recuperación'))
    out.append(P(tx('Weigh yourself under the same conditions (morning, after the bathroom) and use the weekly average, not single days. Measurements and photos are optional. Track what helps you, and skip anything that harms your relationship with food or your body.',
                    'Pésate en las mismas condiciones (por la mañana, tras ir al baño) y usa la media semanal, no los días sueltos. Las medidas y las fotos son opcionales. Registra lo que te ayude y omite todo lo que perjudique tu relación con la comida o con tu cuerpo.')))
    hdr = [Paragraph(x, S['thc']) for x in [tx('Week', 'Sem.'), tx('Body weight avg', 'Peso medio'), tx('Waist', 'Cintura'), tx('Steps avg/day', 'Pasos/día'), tx('Sleep h/night', 'Sueño h/noche'), tx('Energy 1-5', 'Energía 1-5'), tx('Sessions done /6', 'Sesiones /6')]]
    data = [hdr] + [[Paragraph('<b>%s</b>' % ('0' if i == 0 else str(i)), S['cellc'])] + [''] * 6 for i in range(0, 13)]
    t = Table(data, colWidths=[36] + [(CW[0] - 36) / 6.0] * 6, rowHeights=[28] + [18] * 13)
    st = [('BACKGROUND', (0, 0), (-1, 0), BLACK), ('LINEBELOW', (0, 0), (-1, 0), 1.5, RED), ('GRID', (0, 1), (-1, -1), 0.5, LINE), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')]
    st += [('BACKGROUND', (0, i + 1), (-1, i + 1), GOLDBG) for i in (6, 12) if True]
    t.setStyle(TableStyle(st)); out.append(t)
    out.append(P(tx('Week 0 = your starting point. Rows 6 and 12 are shaded because they are deload weeks in the Beginner and Intermediate programs (Advanced: weeks 4, 8 and 12).',
                    'Semana 0 = tu punto de partida. Las filas 6 y 12 están sombreadas porque son semanas de descarga en los programas Principiante e Intermedio (Avanzado: semanas 4, 8 y 12).'), 'small'))
    out.append(P(tx('Key lifts check (weight x reps)', 'Control de básicos (peso x reps)'), 'h2'))
    data = [[Paragraph(x, S['thc']) for x in [tx('Exercise', 'Ejercicio'), tx('Week 1', 'Sem. 1'), tx('Week 6', 'Sem. 6'), tx('Week 11', 'Sem. 11')]]]
    data[0][0] = Paragraph(tx('Exercise', 'Ejercicio'), S['th'])
    data += [[''] * 4 for _ in range(5)]
    t = Table(data, colWidths=[CW[0] - 3 * 82] + [82] * 3, rowHeights=[22] + [22] * 5)
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), BLACK), ('LINEBELOW', (0, 0), (-1, 0), 1.5, RED), ('GRID', (0, 1), (-1, -1), 0.5, LINE)])); out.append(t)
    out.append(P(tx('Weekly check-in questions', 'Preguntas de revisión semanal'), 'h2'))
    for q in [tx('Did I hit the rep targets with clean technique?', '¿Alcancé los objetivos de repeticiones con técnica limpia?'),
              tx('Where can I add one rep or one small weight step next week?', '¿Dónde puedo añadir una repetición o un pequeño salto de peso la próxima semana?'),
              tx('Did I sleep 7-9 hours on most nights?', '¿Dormí 7-9 horas la mayoría de las noches?'),
              tx('Did I eat enough protein on most days?', '¿Comí suficiente proteína la mayoría de los días?'),
              tx('Is any joint or muscle bothering me beyond normal soreness?', '¿Me molesta alguna articulación o músculo más allá de las agujetas normales?')]:
        out.append(B(q))
    out.append(PageBreak())
    return out

def block_technique(levels):
    used = []
    for k in levels:
        for rows in LEVELS[k]['days'].values():
            for r in rows:
                if r[0] not in used: used.append(r[0])
    order = [e for e in EX if e in used]
    out = H1(tx('Technique', 'Técnica'), tx('Exercise technique cues', 'Claves de técnica de cada ejercicio'))
    out.append(P(tx('Short, practical cues. Film a set from the side now and then and compare it with the cue. Quality of reps beats quantity of weight.',
                    'Claves cortas y prácticas. Grábate de lado de vez en cuando y compara con la clave. La calidad de las repeticiones vale más que el peso.')))
    data = [th([tx('Exercise', 'Ejercicio'), tx('Key cues', 'Claves')], 0)]
    for e in order:
        data.append([Paragraph('<b>%s</b><br/><font size="6.8" color="#5B6270">%s</font>' % (pick(EX[e]['n']), pick(MUSCLES[EX[e]['m']])), S['cell']), Paragraph(pick(EX[e]['cue']), S['cell'])])
    t = Table(data, colWidths=[128, CW[0] - 128], repeatRows=1); t.setStyle(tstyle(zebra(len(data)))); out.append(t)
    out.append(PageBreak())
    return out, order

def block_subs(order):
    out = H1(tx('Flexibility', 'Flexibilidad'), tx('Gym and home substitutions', 'Sustituciones de gimnasio y de casa'))
    out.append(P(tx('Equipment busy, injured spot, or training at home? Swap the exercise, keep the sets, reps and RIR from the table. The goal stays the same: train the same muscle through a similar movement with good tension.',
                    '¿Máquina ocupada, una zona molesta o entrenas en casa? Cambia el ejercicio y mantén las series, repeticiones y RIR de la tabla. El objetivo es el mismo: trabajar el mismo músculo con un movimiento parecido y buena tensión.')))
    data = [th([tx('Exercise', 'Ejercicio'), tx('Gym swap', 'Cambio en gimnasio'), tx('Home swap', 'Cambio en casa')], 0)]
    for e in order:
        data.append([Paragraph('<b>%s</b>' % pick(EX[e]['n']), S['cell']), Paragraph(pick(EX[e]['gym']), S['cell']), Paragraph(pick(EX[e]['home']), S['cell'])])
    t = Table(data, colWidths=[CW[0] * 0.34, CW[0] * 0.33, CW[0] * 0.33], repeatRows=1); t.setStyle(tstyle(zebra(len(data)))); out.append(t)
    out.append(P(tx('Home training: dumbbells, bands, a backpack filled with books, a bench or sturdy chair, and a pull-up bar cover almost everything. Use higher reps and slower tempo when loads are light.',
                    'Entrenar en casa: mancuernas, bandas, una mochila con libros, un banco o silla firme y una barra de dominadas cubren casi todo. Usa más repeticiones y un tempo más lento cuando las cargas sean ligeras.'), 'small'))
    out.append(PageBreak())
    return out

def block_nutrition():
    out = H1(tx('Fuel', 'Combustible'), tx('Nutrition basics for muscle gain and fat loss', 'Bases de nutrición para ganar músculo y perder grasa'))
    out.append(callout(tx('<b>General education only.</b> These are common ranges used in sports nutrition, not a personal prescription or medical advice. If you have a medical condition, take medication, are pregnant, have a history of disordered eating or are under 18, talk to a physician or registered dietitian first.',
                          '<b>Solo educación general.</b> Son rangos habituales en nutrición deportiva, no una prescripción personal ni consejo médico. Si tienes alguna condición médica, tomas medicación, estás embarazada, tienes antecedentes de trastornos de la conducta alimentaria o eres menor de edad, consulta antes con un médico o dietista-nutricionista.'), REDBG, RED))
    out.append(P(tx('Step 1: find your starting calories', 'Paso 1: calcula tus calorías de partida'), 'h2'))
    out.append(P(tx('A common starting estimate for maintenance is <b>14-16 kcal per lb (30-35 kcal per kg)</b> of body weight per day for people who train 6 days a week. It is only an estimate. Track your weekly average body weight for 2-3 weeks and adjust.',
                    'Una estimación de partida habitual para mantenimiento es de <b>30-35 kcal por kg</b> de peso corporal al día en personas que entrenan 6 días por semana. Es solo una estimación. Registra tu peso medio semanal durante 2-3 semanas y ajusta.')))
    data = [th([tx('Goal', 'Objetivo'), tx('Calories vs maintenance', 'Calorías vs mantenimiento'), tx('Common weekly body-weight change', 'Cambio semanal de peso habitual')], 0)]
    for a, b, c in [(tx('Lean muscle gain', 'Ganar músculo (volumen limpio)'), tx('+5 to +15% (about +250 to +400 kcal)', '+5 a +15% (aprox. +250 a +400 kcal)'), tx('+0.25 to +0.5% of body weight', '+0,25 a +0,5% del peso corporal')),
                    (tx('Maintain / recomposition', 'Mantener / recomposición'), tx('about maintenance', 'aprox. mantenimiento'), tx('stable', 'estable')),
                    (tx('Fat loss', 'Perder grasa'), tx('-10 to -25% (about -300 to -500 kcal)', '-10 a -25% (aprox. -300 a -500 kcal)'), tx('-0.5 to -1% of body weight', '-0,5 a -1% del peso corporal'))]:
        data.append([Paragraph('<b>%s</b>' % a, S['cell']), Paragraph(b, S['cell']), Paragraph(c, S['cell'])])
    t = Table(data, colWidths=[110, CW[0] - 110 - 150, 150]); t.setStyle(tstyle(zebra(len(data)))); out.append(t)
    out.append(P(tx('Beginners often gain muscle near maintenance. Slower is safer: if training performance drops or you feel run down, eat a little more or take a deload.',
                    'Los principiantes suelen ganar músculo cerca del mantenimiento. Ir más despacio es más seguro: si baja el rendimiento o te notas agotado, come algo más o haz una descarga.'), 'small'))
    out.append(P(tx('Step 2: set protein, fat and carbs', 'Paso 2: fija proteína, grasas y carbohidratos'), 'h2'))
    out.append(B(tx('<b>Protein:</b> about <b>1.6-2.2 g per kg (0.7-1.0 g per lb)</b> of body weight per day, spread over 3-5 meals. In a fat-loss phase aim for the upper half.',
                    '<b>Proteína:</b> unos <b>1,6-2,2 g por kg</b> de peso corporal al día, repartidos en 3-5 comidas. En una fase de pérdida de grasa apunta a la mitad alta.')))
    out.append(B(tx('<b>Fat:</b> roughly <b>20-35% of calories</b>. Do not go very low for long periods.', '<b>Grasas:</b> aproximadamente el <b>20-35% de las calorías</b>. No bajes mucho durante largos periodos.')))
    out.append(B(tx('<b>Carbohydrates:</b> the rest of your calories. They fuel hard training, so most people do well with about 3-6 g per kg per day.',
                    '<b>Carbohidratos:</b> el resto de tus calorías. Alimentan el entrenamiento duro, así que a la mayoría le funcionan unos 3-6 g por kg al día.')))
    out.append(P(tx('Worked example (80 kg / 176 lb person, not a prescription)', 'Ejemplo resuelto (persona de 80 kg, no es una prescripción)'), 'h2'))
    n = lambda a, b: tx(a, b)
    data = [th([tx('Goal', 'Objetivo'), tx('Calories', 'Calorías'), tx('Protein', 'Proteína'), tx('Fat', 'Grasas'), tx('Carbs', 'Carbohidratos')], 1)]
    for a, c, p, f, ch in [(tx('Lean gain', 'Ganar músculo'), n('3,000', '3.000'), '150 g', '80 g', '420 g'),
                          (tx('Maintenance', 'Mantenimiento'), n('2,650', '2.650'), '150 g', '75 g', '345 g'),
                          (tx('Fat loss', 'Perder grasa'), n('2,250', '2.250'), '160 g', '65 g', '255 g')]:
        data.append([Paragraph('<b>%s</b>' % a, S['cell'])] + [Paragraph(x, S['cellc']) for x in (c, p, f, ch)])
    t = Table(data, colWidths=[CW[0] - 4 * 70] + [70] * 4); t.setStyle(tstyle(zebra(len(data)))); out.append(t)
    out.append(P(tx('Maintenance estimate: 80 kg x 33 kcal = about 2,650 kcal. Check: protein 4 kcal/g, carbs 4 kcal/g, fat 9 kcal/g.',
                    'Estimación de mantenimiento: 80 kg x 33 kcal = unas 2.650 kcal. Comprobación: proteína 4 kcal/g, carbohidratos 4 kcal/g, grasas 9 kcal/g.'), 'small'))
    out.append(P(tx('Step 3: build your plate', 'Paso 3: construye tu plato'), 'h2'))
    data = [th([tx('Group', 'Grupo'), tx('Examples', 'Ejemplos')], 0)]
    for a, b in [(tx('Protein', 'Proteína'), tx('chicken, turkey, lean beef, fish, eggs, Greek yogurt, cottage cheese, tofu, tempeh, lentils, whey', 'pollo, pavo, ternera magra, pescado, huevos, yogur griego, queso fresco batido, tofu, tempeh, lentejas, proteína de suero')),
                 (tx('Carbs', 'Carbohidratos'), tx('rice, oats, potatoes, pasta, bread, fruit, beans, corn tortillas', 'arroz, avena, patata, pasta, pan, fruta, legumbres, tortillas de maíz')),
                 (tx('Fats', 'Grasas'), tx('olive oil, nuts, avocado, seeds, fatty fish', 'aceite de oliva, frutos secos, aguacate, semillas, pescado azul')),
                 (tx('Fiber and micronutrients', 'Fibra y micronutrientes'), tx('vegetables and fruit at most meals, around 25-35 g fiber per day', 'verduras y fruta en la mayoría de comidas, unos 25-35 g de fibra al día'))]:
        data.append([Paragraph('<b>%s</b>' % a, S['cell']), Paragraph(b, S['cell'])])
    t = Table(data, colWidths=[110, CW[0] - 110]); t.setStyle(tstyle(zebra(len(data)))); out.append(t)
    out.append(P(tx('Easy rules that work', 'Reglas sencillas que funcionan'), 'h2'))
    for b in [tx('Build every meal around a protein source, add a carb source around training, and add vegetables or fruit.', 'Construye cada comida alrededor de una fuente de proteína, añade carbohidratos en torno al entrenamiento y suma verduras o fruta.'),
              tx('Prefer minimally processed foods 80-90% of the time and leave room for foods you enjoy.', 'Prioriza alimentos poco procesados el 80-90% del tiempo y deja espacio para lo que disfrutas.'),
              tx('Drink water through the day; pale-yellow urine is a simple hydration check.', 'Bebe agua a lo largo del día; la orina amarillo pálido es un control sencillo de hidratación.'),
              tx('Supplements are optional. Creatine monohydrate (3-5 g per day) is among the best-studied options; ask your physician or pharmacist if it fits you. Food and training come first.',
                 'Los suplementos son opcionales. La creatina monohidrato (3-5 g al día) es de las opciones más estudiadas; consulta con tu médico o farmacéutico si te encaja. La comida y el entrenamiento van primero.')]:
        out.append(B(b))
    out.append(PageBreak())
    return out

def block_recovery():
    out = H1(tx('Recovery', 'Recuperación'), tx('Recovery and safety', 'Recuperación y seguridad'))
    out.append(P(tx('Muscle is built during recovery. Training is the stimulus; sleep, food and rest days are where adaptation happens.',
                    'El músculo se construye durante la recuperación. El entrenamiento es el estímulo; el sueño, la comida y los días de descanso es donde ocurre la adaptación.')))
    for a, b in [(tx('Sleep', 'Sueño'), tx('Aim for 7-9 hours. A fixed bedtime, a dark cool room and less screen time before bed help most people.', 'Apunta a 7-9 horas. Un horario fijo, una habitación oscura y fresca y menos pantallas antes de dormir ayudan a la mayoría.')),
                 (tx('Daily movement', 'Movimiento diario'), tx('Walk 7,000-10,000 steps on most days. It supports recovery and fat loss without adding fatigue.', 'Camina 7.000-10.000 pasos la mayoría de los días. Favorece la recuperación y la pérdida de grasa sin añadir fatiga.')),
                 (tx('Stress and rest days', 'Estrés y días de descanso'), tx('Sunday is a real rest day. Mobility, a walk and sunlight count. High life stress? Keep sessions but trim a set or two.', 'El domingo es un descanso real. Movilidad, caminar y luz solar cuentan. ¿Mucho estrés? Mantén las sesiones pero recorta una o dos series.')),
                 (tx('Alcohol', 'Alcohol'), tx('Less is better for sleep, recovery and results. If you drink, keep it low and away from training days.', 'Cuanto menos, mejor para el sueño, la recuperación y los resultados. Si bebes, que sea poco y lejos de los días de entreno.')),
                 (tx('Cardio', 'Cardio'), tx('2-3 easy sessions of 20-30 minutes per week are optional and support heart health. Keep them away from heavy leg days if recovery is short.', 'Son opcionales 2-3 sesiones suaves de 20-30 minutos por semana y favorecen la salud cardiovascular. Aléjalas de los días pesados de pierna si la recuperación es corta.'))]:
        out.append(P(a, 'h3')); out.append(P(b))
    out.append(P(tx('Safety first', 'La seguridad primero'), 'h2'))
    for b in [tx('Muscle soreness that fades in 1-3 days is normal. Sharp, pinching or joint pain is not: stop the exercise, use a substitute and seek professional advice if it persists.', 'Las agujetas que desaparecen en 1-3 días son normales. El dolor agudo, de pinzamiento o articular no lo es: detén el ejercicio, usa un sustituto y busca consejo profesional si persiste.'),
              tx('Stop immediately and seek medical care for chest pain, dizziness, fainting, unusual shortness of breath or numbness.', 'Detente de inmediato y busca atención médica ante dolor en el pecho, mareo, desmayo, falta de aire inusual o adormecimiento.'),
              tx('Use safeties or spotters for heavy bench presses and squats. Never train to failure on exercises where a failed rep can trap you.', 'Usa topes de seguridad o un compañero en press de banca y sentadillas pesadas. Nunca llegues al fallo en ejercicios donde una repetición fallida pueda atraparte.'),
              tx('Persistent fatigue, poor sleep and falling performance for 2+ weeks: take an early deload week and review food, sleep and stress.', 'Cansancio persistente, mal sueño y bajada de rendimiento durante más de 2 semanas: haz una semana de descarga anticipada y revisa comida, sueño y estrés.')]:
        out.append(B(b))
    out.append(PageBreak())
    return out

def block_legal():
    out = H1(tx('Important', 'Importante'), tx('Disclaimer and license', 'Aviso legal y licencia'))
    out.append(callout(tx('<b>Consult a physician before starting.</b> This pack is for healthy adults. It is educational content and <b>not medical advice</b>. It does not diagnose, treat or prevent any condition and is not a substitute for a professional who knows your history. Exercise involves risk of injury. You train at your own risk and are responsible for choosing loads and techniques that are safe for you.',
                          '<b>Consulta a un médico antes de empezar.</b> Este pack está pensado para adultos sanos. Es contenido educativo y <b>no es consejo médico</b>. No diagnostica, trata ni previene ninguna condición y no sustituye a un profesional que conozca tu historial. El ejercicio conlleva riesgo de lesión. Entrenas bajo tu propia responsabilidad y eres responsable de elegir cargas y técnicas seguras para ti.'), REDBG, RED))
    out.append(P(tx('No guarantee of results', 'Sin garantía de resultados'), 'h2'))
    out.append(P(tx('Results vary from person to person and depend on training quality, consistency, nutrition, sleep, genetics and health. Nothing in this pack is a promise of any specific result.',
                    'Los resultados varían de una persona a otra y dependen de la calidad del entrenamiento, la constancia, la alimentación, el sueño, la genética y la salud. Nada en este pack es una promesa de un resultado concreto.')))
    out.append(P(tx('Nutrition and supplements', 'Nutrición y suplementos'), 'h2'))
    out.append(P(tx('Calorie and protein ranges are general educational information for healthy adults. They are not individual dietary prescriptions. Supplements are optional; consult a qualified professional before using them, especially if you have a medical condition, take medication, are pregnant or breastfeeding.',
                    'Los rangos de calorías y proteína son información educativa general para adultos sanos. No son prescripciones dietéticas individuales. Los suplementos son opcionales; consulta con un profesional cualificado antes de usarlos, sobre todo si tienes una condición médica, tomas medicación, estás embarazada o en lactancia.')))
    out.append(P(tx('License', 'Licencia'), 'h2'))
    out.append(P(tx('© Community16 LLC (New Mexico, USA). DAZ Performance is a brand of Community16 LLC. This pack is licensed for your personal use. Please do not resell, share, upload or redistribute the files. You may print them for your own training.',
                    '© Community16 LLC (Nuevo México, EE. UU.). DAZ Performance es una marca de Community16 LLC. Este pack tiene licencia de uso personal. Por favor, no lo revendas, compartas, subas ni redistribuyas. Puedes imprimirlo para tu propio entrenamiento.')))
    out.append(P(tx('Questions or support: social@dazperformance.com · dazperformance.com', 'Dudas o soporte: social@dazperformance.com · dazperformance.com')))
    out.append(Spacer(1, 12))
    try:
        out.append(Image(LOGO, width=90, height=90, hAlign='CENTER'))
    except Exception:
        pass
    out.append(P('<font name="P-BI" size="11">%s</font>' % tx('Train hard. Recover well. Repeat.', 'Entrena fuerte. Recupera bien. Repite.'), ParagraphStyle('end', alignment=TA_CENTER, fontName='P-BI', fontSize=11, leading=14, textColor=INK)))
    return out

# ------------------------------------------------------------------ build
NAMES = {'complete': ('PPL-12-Week-Complete-Pack', 'PPL-12-Semanas-Pack-Completo'),
         'beginner': ('PPL-12-Week-Beginner', 'PPL-12-Semanas-Principiante'),
         'intermediate': ('PPL-12-Week-Intermediate', 'PPL-12-Semanas-Intermedio'),
         'advanced': ('PPL-12-Week-Advanced', 'PPL-12-Semanas-Avanzado')}
LCW = [0]

def build(lang, variant, outdir):
    global LANG
    LANG = lang
    size = letter if lang == 'en' else A4
    lsize = landscape(size)
    m = 42
    CW[0] = size[0] - 2 * m
    LCW[0] = lsize[0] - 2 * m
    levels = ['beginner', 'intermediate', 'advanced'] if variant == 'complete' else [variant]
    complete = variant == 'complete'
    fname = 'DAZ-Performance-%s-%s.pdf' % (NAMES[variant][0 if lang == 'en' else 1], lang.upper())
    path = os.path.join(outdir, lang, fname)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if complete:
        level_label = tx('COMPLETE PACK · 3 LEVELS', 'PACK COMPLETO · 3 NIVELES')
        tag = tx('COMPLETE PACK', 'PACK COMPLETO')
    else:
        level_label = tx('%s LEVEL', 'NIVEL %s') % lvl_name(variant).upper()
        tag = lvl_name(variant).upper()
    sub = [tx('Frequency 2 · Monday to Saturday · Progressive overload', 'Frecuencia 2 · De lunes a sábado · Sobrecarga progresiva'),
           tx('Deload weeks · Exercise tables · Training log · Nutrition basics', 'Semanas de descarga · Tablas de ejercicios · Registro · Bases de nutrición')]
    doc = DocT(path, pagesize=size, leftMargin=m, rightMargin=m, topMargin=70, bottomMargin=52,
               title='DAZ Performance - PPL 12-Week Pack (%s)' % tag, author='DAZ Performance - Community16 LLC',
               subject='Push/Pull/Legs 12-week hypertrophy program', creator='DAZ Performance')
    def f_cover(c, d): draw_cover(c, d, size, level_label, sub)
    def f_port(c, d): draw_header_footer(c, d, size, tag)
    def f_land(c, d): draw_header_footer(c, d, lsize, tag)
    fr = Frame(m, 52, size[0] - 2 * m, size[1] - 52 - 70, id='p', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    fl = Frame(m, 52, lsize[0] - 2 * m, lsize[1] - 52 - 70, id='l', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    fc = Frame(0, 0, size[0], size[1], id='c')
    doc.addPageTemplates([PageTemplate(id='cover', frames=[fc], onPage=f_cover, pagesize=size),
                          PageTemplate(id='portrait', frames=[fr], onPage=f_port, pagesize=size),
                          PageTemplate(id='landscape', frames=[fl], onPage=f_land, pagesize=lsize)])
    story = [NextPageTemplate('portrait'), Spacer(1, 1), PageBreak()]
    story += block_welcome(levels, complete)
    story += block_choose(levels)
    story += block_rules()
    story += block_warmup()
    for i, k in enumerate(levels, 1):
        story += block_level(k, i if complete else None, complete)
    tech, order = block_technique(levels)
    story += tech
    story += block_subs(order)
    story += block_nutrition()
    story += block_recovery()
    story.pop()  # trailing PageBreak
    story += [NextPageTemplate('landscape'), PageBreak()]
    for i, k in enumerate(levels):
        story += block_logs(k, last=(i == len(levels) - 1))
    story += block_tracker()
    story += block_legal()
    doc.multiBuild(story)
    return path

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'out')
    only = sys.argv[2:]
    for lang in ['en', 'es']:
        for v in ['complete', 'beginner', 'intermediate', 'advanced']:
            if only and (lang + ':' + v) not in only: continue
            print(build(lang, v, out))

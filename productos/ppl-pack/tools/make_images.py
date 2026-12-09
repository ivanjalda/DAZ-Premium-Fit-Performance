# -*- coding: utf-8 -*-
"""Cover + 3 previews + square thumbnail from the real PDF pages. Usage: make_images.py PDFDIR IMGDIR"""
import os, sys, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
FD = '/usr/share/fonts/truetype/google-fonts/'
LOGO = os.path.join(HERE, 'logo-transparent.png')
W, H = 1600, 900
RED=(225,29,29); GOLD=(201,162,39); BLK=(11,11,11)
def F(n, s): return ImageFont.truetype(FD + n + '.ttf', s)

def bg():
    im = Image.new('RGB', (W, H), BLK); d = ImageDraw.Draw(im)
    for y in range(H):
        t = max(0, 1 - y / (H * 0.9)); d.line([(0, y), (W, y)], fill=(int(11 + 60 * t * t), int(11 + 4 * t), int(11 + 4 * t)))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    x = -H
    while x < W:
        od.line([(x, H), (x + int(H * .55), 0)], fill=(255, 255, 255, 9), width=1); x += 26
    return Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')

def find_page(pdf, marker):
    n = int(subprocess.check_output(['pdfinfo', pdf]).decode().split('Pages:')[1].split()[0])
    for p in range(4, n + 1):
        t = subprocess.check_output(['pdftotext', '-f', str(p), '-l', str(p), pdf, '-']).decode()
        if marker in t: return p
    raise SystemExit('marker not found ' + marker)

def render(pdf, page, width):
    tmp = tempfile.mkdtemp(); subprocess.check_call(['pdftoppm', '-r', '130', '-png', '-f', str(page), '-l', str(page), pdf, tmp + '/p'])
    f = [x for x in os.listdir(tmp) if x.endswith('.png')][0]
    im = Image.open(os.path.join(tmp, f)).convert('RGB'); r = width / im.width
    return im.resize((width, int(im.height * r)), Image.LANCZOS)

def shadow_paste(base, im, xy, angle=0):
    pad = 40
    card = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', card.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([pad, pad + 10, pad + im.width, pad + im.height + 10], fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(18)); card = Image.alpha_composite(card, sh)
    card.paste(im, (pad, pad))
    if angle: card = card.rotate(angle, expand=True, resample=Image.BICUBIC)
    base.paste(card, (xy[0] - pad, xy[1] - pad), card)

def text_c(d, xy, s, font, fill, anchor='la'): d.text(xy, s, font=font, fill=fill, anchor=anchor)
def pill(d, x, y, s, font):
    w = d.textlength(s, font=font) + 44; d.rounded_rectangle([x, y, x + w, y + 46], 23, fill=RED); d.text((x + 22, y + 23), s, font=font, fill='white', anchor='lm'); return w
def logo(im, size, xy):
    l = Image.open(LOGO).convert('RGBA').resize((size, size), Image.LANCZOS); im.paste(l, xy, l)
def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t2 = (cur + ' ' + w).strip()
        if d.textlength(t2, font=font) <= maxw: cur = t2
        else: lines.append(cur); cur = w
    return lines + [cur]
def footer(d): text_c(d, (W - 60, H - 50), 'dazperformance.com', F('Poppins-BoldItalic', 26), GOLD, 'ra')

T = {'en': dict(k='12-WEEK HYPERTROPHY PROGRAM', pill='3 LEVELS · BEGINNER TO ADVANCED', b=['Frequency 2 · Monday to Saturday', 'Progressive overload + deload weeks', 'Exercise tables, warm-ups, technique cues', 'Gym and home substitutions', 'Training log + nutrition basics'],
            p1=['CHOOSE YOUR LEVEL', 'Beginner', 'Intermediate', 'Advanced'], p2='12 WEEKS, PLANNED PROGRESSION', p2s='Sets, target RIR and deloads for every week', p3='TRACK EVERY SESSION', p3s='Printable logs for all six sessions', pdf='en'),
     'es': dict(k='PROGRAMA DE HIPERTROFIA DE 12 SEMANAS', pill='3 NIVELES · PRINCIPIANTE A AVANZADO', b=['Frecuencia 2 · De lunes a sábado', 'Sobrecarga progresiva + semanas de descarga', 'Tablas de ejercicios, calentamientos y técnica', 'Sustituciones de gimnasio y de casa', 'Registro de entrenamiento + bases de nutrición'],
            p1=['ELIGE TU NIVEL', 'Principiante', 'Intermedio', 'Avanzado'], p2='12 SEMANAS, PROGRESIÓN PLANIFICADA', p2s='Series, RIR objetivo y descargas de cada semana', p3='REGISTRA CADA SESIÓN', p3s='Registros imprimibles de las seis sesiones', pdf='es')}

def build(pdfdir, outdir):
    os.makedirs(outdir, exist_ok=True)
    for lang, t in T.items():
        name = 'DAZ-Performance-PPL-12-Week-Complete-Pack-EN.pdf' if lang == 'en' else 'DAZ-Performance-PPL-12-Semanas-Pack-Completo-ES.pdf'
        pdf = os.path.join(pdfdir, lang, name)
        pw = find_page(pdf, 'INTERMEDIATE · 12' if lang == 'en' else 'INTERMEDIO · 12')
        pd_ = pw + 1
        pl = find_page(pdf, 'Training log · Intermediate' if lang == 'en' else 'Registro de entrenamiento · Intermedio')
        # ---- cover
        im = bg(); d = ImageDraw.Draw(im)
        logo(im, 150, (70, 60))
        text_c(d, (240, 100), 'DAZ PERFORMANCE', F('Poppins-BoldItalic', 34), 'white'); text_c(d, (242, 142), 'dazperformance.com', F('Poppins-Medium', 20), GOLD)
        text_c(d, (70, 270), t['k'], F('Poppins-Bold', 24), GOLD)
        y = 310
        for w_ in ['PUSH', 'PULL', 'LEGS']:
            text_c(d, (66, y), w_, F('Poppins-BoldItalic', 128), 'white'); y += 120
        d.rectangle([70, y + 18, 150, y + 24], fill=RED)
        pill(d, 70, y + 48, t['pill'], F('Poppins-BoldItalic', 23))
        # mockups
        a = render(pdf, pd_, 420); b = render(pdf, pw, 420); c = render(pdf, 15 if False else pw + 1, 1) if False else None
        shadow_paste(im, b, (810, 120), 0)
        shadow_paste(im, a, (1090, 190), 0)
        im.save(os.path.join(outdir, 'cover-%s-1600x900.png' % lang))
        # ---- preview 1 : levels
        im = bg(); d = ImageDraw.Draw(im); logo(im, 110, (60, 40))
        text_c(d, (W / 2, 120), t['p1'][0], F('Poppins-BoldItalic', 64), 'white', 'mm')
        d.rectangle([W / 2 - 40, 168, W / 2 + 40, 174], fill=RED)
        stats = [('5-6', '45-60 min', '2-3 sets'), ('6-7', '60-75 min', '3-4 sets'), ('7-8', '70-90 min', '3-4 sets')]
        for i in range(3):
            x = 90 + i * 480; y0 = 230
            d.rounded_rectangle([x, y0, x + 430, y0 + 520], 22, fill=(18, 21, 28), outline=GOLD if i == 1 else (60, 64, 74), width=3)
            d.rectangle([x, y0 + 30, x + 8, y0 + 110], fill=RED)
            text_c(d, (x + 40, y0 + 70), t['p1'][i + 1].upper(), F('Poppins-BoldItalic', 38), 'white', 'lm')
            lab = ['exercises per session', 'minutes per session', 'sets per exercise'] if lang == 'en' else ['ejercicios por sesión', 'minutos por sesión', 'series por ejercicio']
            vals = [stats[i][0], stats[i][1].replace(' min', ''), stats[i][2].replace(' sets', '')]
            for r_ in range(3):
                yy = y0 + 160 + r_ * 115
                text_c(d, (x + 40, yy), vals[r_], F('Poppins-BoldItalic', 64), GOLD if r_ == 0 else 'white', 'lm')
                text_c(d, (x + 40, yy + 52), lab[r_], F('Poppins-Medium', 24), (190, 194, 204), 'lm')
        text_c(d, (W / 2, 810), '12 ' + ('weeks · 2 deloads or more built in · Monday to Saturday' if lang == 'en' else 'semanas · descargas incluidas · de lunes a sábado'), F('Poppins-Medium', 28), (200, 203, 212), 'mm')
        footer(d); im.save(os.path.join(outdir, 'preview-1-levels-%s.png' % lang))
        # ---- preview 2 : week table + session
        im = bg(); d = ImageDraw.Draw(im); logo(im, 110, (60, 40))
        yy = 200
        for ln in wrap(d, t['p2'], F('Poppins-BoldItalic', 44), 520):
            text_c(d, (70, yy), ln, F('Poppins-BoldItalic', 44), 'white'); yy += 56
        yy += 8
        for ln in wrap(d, t['p2s'], F('Poppins-Medium', 25), 520):
            text_c(d, (70, yy), ln, F('Poppins-Medium', 25), (200, 203, 212)); yy += 34
        d.rectangle([72, yy + 14, 150, yy + 20], fill=RED); yy += 60
        for s_ in t['b'][:4]:
            ls = wrap(d, s_, F('Poppins-Medium', 23), 500)
            d.ellipse([70, yy + 8, 84, yy + 22], fill=RED)
            for ln in ls:
                text_c(d, (96, yy), ln, F('Poppins-Medium', 23), 'white'); yy += 31
            yy += 14
        pg = render(pdf, pw, 470); pg2 = render(pdf, pd_, 470)
        shadow_paste(im, pg.crop((0, 0, 470, 640)), (640, 90)); shadow_paste(im, pg2.crop((0, 0, 470, 640)), (1110, 190))
        text_c(d, (70, H - 50), 'dazperformance.com', F('Poppins-BoldItalic', 26), GOLD, 'la')
        im.save(os.path.join(outdir, 'preview-2-program-%s.png' % lang))
        # ---- preview 3 : log (landscape) + tracker
        im = bg(); d = ImageDraw.Draw(im); logo(im, 110, (60, 40))
        text_c(d, (W / 2, 175), t['p3'], F('Poppins-BoldItalic', 56), 'white', 'mm'); text_c(d, (W / 2, 240), t['p3s'], F('Poppins-Medium', 28), (200, 203, 212), 'mm')
        lg = render(pdf, pl, 1180)
        shadow_paste(im, lg.crop((0, 0, 1180, 520)), (210, 300))
        footer(d); im.save(os.path.join(outdir, 'preview-3-log-%s.png' % lang))
    # ---- thumbnail
    im = Image.new('RGB', (600, 600), BLK); d = ImageDraw.Draw(im)
    for y in range(600):
        tt = max(0, 1 - y / 520.); d.line([(0, y), (600, y)], fill=(int(11 + 60 * tt * tt), 11, 11))
    logo(im, 250, (175, 20))
    for i, w_ in enumerate(['PUSH', 'PULL', 'LEGS']):
        text_c(d, (300, 290 + i * 78), w_, F('Poppins-BoldItalic', 78), 'white', 'mm')
    text_c(d, (300, 555), '12-WEEK PPL PACK', F('Poppins-BoldItalic', 26), GOLD, 'mm')
    im.save(os.path.join(outdir, 'thumbnail-600x600.png'))

if __name__ == '__main__': build(sys.argv[1], sys.argv[2])

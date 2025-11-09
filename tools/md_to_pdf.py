#!/usr/bin/env python3
"""
Simple Markdown to PDF converter.

Supports headings (#, ##, ###), paragraphs, and image embeds using reportlab.
Designed for the project's `docs/Submission_Report.md` and local images.

Usage:
  python tools/md_to_pdf.py INPUT.md OUTPUT.pdf

This script keeps dependencies minimal: reportlab and Pillow.
"""
import sys
import os
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from PIL import Image


def wrap_text(text, max_width, canvas_obj, font_name, font_size):
    words = text.split()
    lines = []
    cur = []
    for w in words:
        cur_line = " ".join(cur + [w])
        if canvas_obj.stringWidth(cur_line, font_name, font_size) <= max_width:
            cur.append(w)
        else:
            if cur:
                lines.append(" ".join(cur))
            cur = [w]
    if cur:
        lines.append(" ".join(cur))
    return lines


def draw_image(c, img_path, x, y, max_width):
    try:
        im = Image.open(img_path)
    except Exception as e:
        print(f"Failed to open image {img_path}: {e}")
        return 0
    iw, ih = im.size
    scale = min(1.0, max_width / iw)
    iw = iw * scale
    ih = ih * scale
    c.drawImage(ImageReader(im), x, y - ih, width=iw, height=ih)
    return ih


def parse_markdown_lines(lines):
    # yields ('heading', level, text) | ('para', text) | ('image', alt, path)
    buf = []
    for ln in lines:
        ln = ln.rstrip("\n")
        if not ln.strip():
            if buf:
                yield ('para', ' '.join(buf))
                buf = []
            continue
        if ln.lstrip().startswith('#'):
            if buf:
                yield ('para', ' '.join(buf))
                buf = []
            # heading
            level = len(ln) - len(ln.lstrip('#'))
            text = ln.lstrip('#').strip()
            yield ('heading', level, text)
            continue
        # image pattern ![alt](path)
        if ln.strip().startswith('![') and '](' in ln and ln.strip().endswith(')'):
            if buf:
                yield ('para', ' '.join(buf))
                buf = []
            try:
                alt = ln.split('![')[1].split('](')[0]
                path = ln.split('](')[1].rstrip(')')
                yield ('image', alt, path)
                continue
            except Exception:
                pass
        buf.append(ln.strip())
    if buf:
        yield ('para', ' '.join(buf))


def md_to_pdf(in_md, out_pdf):
    with open(in_md, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    c = canvas.Canvas(out_pdf, pagesize=letter)
    width, height = letter
    margin = 0.75 * inch
    x = margin
    y = height - margin

    default_font = 'Helvetica'
    for item in parse_markdown_lines(lines):
        if item[0] == 'heading':
            level, text = item[1], item[2]
            size = max(18 - (level - 1) * 2, 12)
            c.setFont(default_font, size)
            # if not enough space, new page
            needed = size + 6
            if y - needed < margin:
                c.showPage()
                y = height - margin
            c.drawString(x, y - size, text)
            y -= (size + 8)
        elif item[0] == 'para':
            text = item[1]
            c.setFont(default_font, 10)
            maxw = width - 2 * margin
            lines_wrapped = wrap_text(text, maxw, c, default_font, 10)
            for l in lines_wrapped:
                if y - 12 < margin:
                    c.showPage()
                    y = height - margin
                    c.setFont(default_font, 10)
                c.drawString(x, y - 10, l)
                y -= 14
            y -= 6
        elif item[0] == 'image':
            alt, path = item[1], item[2]
            # resolve relative path
            if not os.path.isabs(path):
                path = os.path.join(os.path.dirname(in_md), path)
            if not os.path.exists(path):
                # try without docs/ prefix
                alt_path = path
                if os.path.exists(alt_path):
                    path = alt_path
            maxw = width - 2 * margin
            # if not enough vertical space, new page
            est_h = 3 * inch
            if y - est_h < margin:
                c.showPage()
                y = height - margin
            used_h = draw_image(c, path, x, y, maxw)
            if used_h == 0:
                # draw alt text
                c.setFont(default_font, 9)
                c.drawString(x, y - 12, f'[Image: {alt} not found: {path}]')
                y -= 18
            else:
                y -= (used_h + 12)

    c.save()


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print('Usage: python tools/md_to_pdf.py INPUT.md OUTPUT.pdf')
        sys.exit(2)
    in_md = sys.argv[1]
    out_pdf = sys.argv[2]
    if not os.path.exists(in_md):
        print('Input markdown not found:', in_md)
        sys.exit(2)
    md_to_pdf(in_md, out_pdf)

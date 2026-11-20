#!/usr/bin/env python3
"""在模板上生成实验汇报 PPT（python-pptx）。

用法：python build_deck.py <spec.js> <out.pptx> [--template t.pptx]
  先调用 node export_spec.js 把 spec 导出成 JSON，再在模板上逐页生成。

模板约定（默认 assets/template_zgca.pptx，四页）：
  第 1 页封面：改写标题与汇报人、日期；第 2 页目录、第 3 页正文：只借用它们的版式（背景、标题栏、校徽）；
  第 4 页结尾：原样保留，放在最后。
配色（用户指定）：深蓝 7,44,127；红 192,0,0；黑。正文以黑、深蓝为主，红色只用于强调；
  部分名（标题栏内）白色；子标题深蓝；底部结论一律红色。
行内标记：[[深蓝加粗]]　{{红色加粗}}　**加粗**　__斜体__
块（spec 里写）：P 段落、H 页内小标题、L 引导词、T 多行 / 列表、CALL 强调框、E 公式、ARR 箭头、FIGB 结果图 / 原文图、
  IMG 示意图、VID 视频、GAP 留白（P、CALL 里的 \n 分段；FIGB / IMG / VID 可带 cap 图注）；页面级组件：table 表、chart 柱状图、
  stats 数字卡片、steps 步骤条。实验汇报和论文精读共用。详见 references/spec_api.md。
"""
import json
import math
import os
import re
import struct
import subprocess
import sys

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
DEFAULT_TPL = os.path.join(SKILL, 'assets', 'template_zgca.pptx')

FONT = '微软雅黑'
BLUE, RED, BLACK, WHITE = RGBColor(0x07, 0x2C, 0x7F), RGBColor(0xC0, 0x00, 0x00), RGBColor(0, 0, 0), RGBColor(0xFF, 0xFF, 0xFF)
GREY, TEAL, LIGHT, ALT, LINE = RGBColor(0xA6, 0xA6, 0xA6), RGBColor(0x78, 0xC4, 0xB1), RGBColor(0xE6, 0xEC, 0xF7), RGBColor(0xF3, 0xF6, 0xFB), 'BFC8D8'
LIGHT_RED = RGBColor(0xFB, 0xEA, 0xEA)
NAMED = {'blue': BLUE, 'red': RED, 'black': BLACK, 'grey': RGBColor(0x7F, 0x7F, 0x7F), 'white': WHITE}

# 正文页版面（英寸），对应模板第 3 页：标题栏 0–0.65，底部细条 7.43
MX, CW, TOP, BOT = 0.6, 12.13, 1.92, 6.62
SEC_BOX, TITLE_BOX, SUB_BOX, SUM_BOX = (0.65, 0.07, 9.0, 0.5), (0.65, 0.76, 11.9, 0.6), (0.65, 1.36, 11.9, 0.45), (0.6, 6.78, 12.13, 0.5)
EQS = 1.05
TOKEN = re.compile(r'(\[\[.+?\]\]|\{\{.+?\}\}|\*\*.+?\*\*|__.+?__)')
warnings = []


def rgb(c):
    if isinstance(c, RGBColor):
        return c
    if c in NAMED:
        return NAMED[c]
    return RGBColor.from_string(c)


def plain(s):
    return TOKEN.sub(lambda m: m.group(0)[2:-2], s)


def parse(s, color=BLACK, bold=False, italic=False):
    out = []
    for part in TOKEN.split(s):
        if not part:
            continue
        if part.startswith('[['):
            out.append((part[2:-2], BLUE, True, italic))
        elif part.startswith('{{'):
            out.append((part[2:-2], RED, True, italic))
        elif part.startswith('**'):
            out.append((part[2:-2], color, True, italic))
        elif part.startswith('__'):
            out.append((part[2:-2], color, bold, True))
        else:
            out.append((part, color, bold, italic))
    return out


def png_size(f):
    b = open(f, 'rb').read(24)
    return struct.unpack('>II', b[16:24])


def tlen(s):
    return sum(0.55 if ord(ch) < 256 else 1.0 for ch in s)


def text_h(s, w, fs, spacing=1.42):
    cpl = max(1, int(w * 72 / fs))
    lines = sum(max(1, math.ceil(tlen(line) / cpl)) for line in s.split('\n'))
    return lines * fs * spacing / 72 + 0.06


def set_font(run, size, color=None, bold=False, italic=False):
    f = run.font
    f.size, f.bold, f.italic = Pt(size), bool(bold), bool(italic)
    if color is not None:
        f.color.rgb = rgb(color)
    f.name = FONT
    rpr = run._r.get_or_add_rPr()
    for tag in ('a:ea', 'a:cs'):
        el = rpr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rpr, qn(tag))
        el.set('typeface', FONT)


def add_runs(p, runs, size):
    for text, color, bold, italic in runs:
        r = p.add_run()
        r.text = text
        set_font(r, size, color, bold, italic)


def textbox(slide, x, y, w, h, name=None, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    return tf


def para_fmt(p, align=PP_ALIGN.LEFT, spacing=1.15, bullet=False):
    p.alignment = align
    p.line_spacing = spacing
    if bullet:
        ppr = p._p.get_or_add_pPr()
        ppr.set('marL', str(int(Emu(Inches(0.3)))))
        ppr.set('indent', str(-int(Emu(Inches(0.3)))))
        bu = etree.SubElement(ppr, qn('a:buChar'))
        bu.set('char', '•')


class Deck:
    def __init__(self, J, tpl_path):
        self.J = J
        self.prs = Presentation(tpl_path)
        sl = list(self.prs.slides)
        assert len(sl) >= 4, '模板需要四页：封面、目录、正文、结尾'
        self.cover, self.toc_layout, self.body_layout, self.end = sl[0], sl[1].slide_layout, sl[2].slide_layout, sl[3]
        self.tpl_toc, self.tpl_body = sl[1], sl[2]
        A = J['assets']
        self.FIG, self.EQ, self.DIA, self.VID = A['fig'], A['eq'], A['dia'], A['vid']
        self.sections = J['sections']

    # ---------------------------------------------------------------- 块的高度与绘制
    def block_h(self, b, w):
        t = b['t']
        if t in ('para', 'text'):
            fs = b.get('fs', 18)
            ww = w - 0.3 if b.get('bullet') else w
            return text_h(plain(b['s']), ww, fs)
        if t == 'lead':
            return text_h(plain(b['lead'] + b['rest']), w, b.get('fs', 18))
        if t == 'head':
            return text_h(plain(b['s']), w, b.get('fs', 20))
        if t == 'call':
            return text_h(plain(b['s']), w - 0.45, b.get('fs', 18)) + 0.2
        if t in ('fig', 'img', 'vid') and b.get('cap'):
            return self.pic_box(b, w)[1] + 0.05 + text_h(plain(b['cap']), w, 16, 1.3)
        if t == 'arrow':
            return text_h('↓', w, 18)
        if t == 'eq':
            pw, ph = png_size(os.path.join(self.EQ, b['img'] + '.png'))
            iw, ih = pw / 200 * EQS * b.get('k', 1), ph / 200 * EQS * b.get('k', 1)
            return ih * (w / iw if iw > w else 1)
        if t in ('fig', 'img', 'vid'):
            return self.pic_box(b, w)[1]
        if t in ('ph', 'gap'):
            return b['h']
        return 0

    def pic_path(self, b):
        if b['t'] == 'fig':
            return os.path.join(self.FIG, b['img'] + '.png')
        if b['t'] == 'img':
            return os.path.join(self.DIA, b['img'] + '.png')
        return os.path.join(self.VID, (b.get('poster') or b['file'][:-4]) + '.png')

    def pic_box(self, b, w):
        pw, ph = png_size(self.pic_path(b))
        iw = min(b.get('w') or w, w)
        ih = iw * ph / pw
        if b.get('maxH') and ih > b['maxH']:
            ih = b['maxH']
            iw = ih * pw / ph
        return iw, ih

    def place_col(self, s, title, blocks, x, w, y0=None, y1=None):
        y0 = TOP if y0 is None else y0
        y1 = BOT if y1 is None else y1
        gap = 0.1
        total = sum(self.block_h(b, w) for b in blocks) + gap * (len(blocks) - 1)
        over = total - (y1 - y0)
        if over > 0.3:
            warnings.append(f'OVERFLOW「{title}」超出 {over:.2f} in（必须压缩或拆页）')
        elif over > 0.05:
            warnings.append(f'CHECK「{title}」估算略超 {over:.2f} in（渲染后目检）')
        y = y0
        for b in blocks:
            h = self.block_h(b, w)
            self.draw_block(s, b, x, y, w, h)
            y += h + gap

    def draw_block(self, s, b, x, y, w, h):
        t = b['t']
        if t in ('para', 'text', 'lead', 'head', 'arrow'):
            tf = textbox(s, x, y, w, h)
            p = tf.paragraphs[0]
            align = {'center': PP_ALIGN.CENTER, 'right': PP_ALIGN.RIGHT}.get(b.get('align'), PP_ALIGN.LEFT)
            if t == 'para':
                for k, line in enumerate(b['s'].split('\n')):
                    q = p if k == 0 else tf.add_paragraph()
                    para_fmt(q, align)
                    add_runs(q, parse(line, rgb(b.get('color', 'black')), b.get('bold', False), b.get('italic', False)), b.get('fs', 18))
            elif t == 'text':
                lines = b['s'].split('\n')
                for k, line in enumerate(lines):
                    q = p if k == 0 else tf.add_paragraph()
                    para_fmt(q, align, bullet=b.get('bullet', False))
                    add_runs(q, parse(line, rgb(b.get('color', 'black')), b.get('bold', False), b.get('italic', False)), b.get('fs', 18))
            elif t == 'lead':
                para_fmt(p, align)
                add_runs(p, [(b['lead'], BLUE, True, False)] + parse(b['rest']), b.get('fs', 18))
            elif t == 'head':
                para_fmt(p, align)
                add_runs(p, parse(b['s'], BLUE, True), b.get('fs', 20))
            else:
                para_fmt(p, PP_ALIGN.CENTER)
                add_runs(p, [(b['s'], BLUE, True, False)], 18)
        elif t == 'call':
            red = b.get('tone') == 'red'
            bg = s.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
            bg.fill.solid()
            bg.fill.fore_color.rgb = LIGHT_RED if red else LIGHT
            bg.line.fill.background()
            bg.shadow.inherit = False
            bar = s.shapes.add_shape(1, Inches(x), Inches(y), Inches(0.08), Inches(h))
            bar.fill.solid()
            bar.fill.fore_color.rgb = RED if red else BLUE
            bar.line.fill.background()
            bar.shadow.inherit = False
            tf = textbox(s, x + 0.27, y + 0.1, w - 0.42, h - 0.2, anchor=MSO_ANCHOR.MIDDLE)
            for k, line in enumerate(b['s'].split('\n')):
                p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
                para_fmt(p)
                add_runs(p, parse(line, rgb(b.get('color', 'black'))), b.get('fs', 18))
        elif t == 'eq':
            f = os.path.join(self.EQ, b['img'] + '.png')
            pw, ph = png_size(f)
            iw, ih = pw / 200 * EQS * b.get('k', 1), ph / 200 * EQS * b.get('k', 1)
            if iw > w:
                ih *= w / iw
                iw = w
            xx = x + (w - iw) / 2 if b.get('center') else x + 0.25
            s.shapes.add_picture(f, Inches(xx), Inches(y), Inches(iw), Inches(ih))
        elif t in ('fig', 'img'):
            iw, ih = self.pic_box(b, w)
            xx = x if b.get('align') == 'left' else x + (w - iw) / 2
            s.shapes.add_picture(self.pic_path(b), Inches(xx), Inches(y), Inches(iw), Inches(ih))
            self.caption(s, b, x, y + ih, w)
        elif t == 'vid':
            iw, ih = self.pic_box(b, w)
            xx = x if b.get('align') == 'left' else x + (w - iw) / 2
            s.shapes.add_movie(os.path.join(self.VID, b['file']), Inches(xx), Inches(y), Inches(iw), Inches(ih),
                               poster_frame_image=self.pic_path(b), mime_type='video/mp4')
            self.caption(s, b, x, y + ih, w)
        elif t == 'ph':
            tf = textbox(s, x, y, w, h, anchor=MSO_ANCHOR.MIDDLE)
            p = tf.paragraphs[0]
            para_fmt(p, PP_ALIGN.CENTER)
            add_runs(p, [(f'此处插入：{b["file"]}', RGBColor(0x7F, 0x7F, 0x7F), False, False)], 16)

    def caption(self, s, b, x, y, w):
        """图注：图 / 示意图 / 视频下方一行 16 号斜体，居中。论文图写出处（“论文图 3：……”）。"""
        if not b.get('cap'):
            return
        h = text_h(plain(b['cap']), w, 16, 1.3)
        tf = textbox(s, x, y + 0.05, w, h)
        p = tf.paragraphs[0]
        para_fmt(p, PP_ALIGN.CENTER, spacing=1.0)
        add_runs(p, parse(b['cap'], BLACK, False, True), 16)

    # ---------------------------------------------------------------- 表格与图表
    def table(self, s, it):
        rows, x, y, w, colW, fs, opt = it['rows'], it['x'], it['y'], it['w'], it['colW'], max(16, it.get('fs', 16)), it.get('opt', {})
        hl = {tuple(v) for v in opt.get('highlight', [])}
        nr, nc = len(rows), len(rows[0])
        heights = []
        for i, r in enumerate(rows):
            lines = max(sum(max(1, math.ceil(tlen(plain(line)) / max(1, int((colW[j] - 0.16) * 72 / fs)))) for line in str(c).split('\n'))
                        for j, c in enumerate(r))
            heights.append(lines * fs * 1.25 / 72 + 0.14)
        shape = s.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(sum(heights)))
        tbl = shape.table
        tblpr = shape._element.graphic.graphicData.tbl.tblPr
        tblpr.set('firstRow', '0')
        tblpr.set('bandRow', '0')
        sid = tblpr.find(qn('a:tableStyleId'))
        if sid is None:
            sid = etree.SubElement(tblpr, qn('a:tableStyleId'))
        sid.text = '{5940675A-B579-460E-94D1-54222C63F5DA}'
        for j, cw in enumerate(colW):
            tbl.columns[j].width = Inches(cw)
        for i, r in enumerate(rows):
            tbl.rows[i].height = Inches(heights[i])
            for j, c in enumerate(r):
                cell = tbl.cell(i, j)
                cell.margin_left = cell.margin_right = Inches(0.08)
                cell.margin_top = cell.margin_bottom = Inches(0.04)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                cell.fill.solid()
                cell.fill.fore_color.rgb = BLUE if i == 0 else (WHITE if i % 2 else ALT)
                tc = cell._tc.get_or_add_tcPr()
                for side in ('a:lnL', 'a:lnR', 'a:lnT', 'a:lnB'):
                    ln = tc.find(qn(side))
                    if ln is None:
                        ln = etree.SubElement(tc, qn(side))
                    ln.set('w', str(int(Pt(0.75))))
                    for ch in list(ln):
                        ln.remove(ch)
                    sf = etree.SubElement(ln, qn('a:solidFill'))
                    etree.SubElement(sf, qn('a:srgbClr')).set('val', LINE)
                tf = cell.text_frame
                tf.word_wrap = True
                for k, line in enumerate(str(c).split('\n')):
                    p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
                    center = opt.get('alignNum') and j > 0 and i > 0
                    para_fmt(p, PP_ALIGN.CENTER if (center or (i == 0 and j > 0 and opt.get('alignNum'))) else PP_ALIGN.LEFT, spacing=1.0)
                    if i == 0:
                        add_runs(p, [(plain(line), WHITE, True, False)], fs)
                    elif (i, j) in hl:
                        add_runs(p, [(plain(line), RED, True, False)], fs)
                    else:
                        add_runs(p, parse(line, BLACK, j == 0), fs)
        return sum(heights)

    def chart(self, s, o):
        cd = CategoryChartData()
        cd.categories = o['cats']
        for se in o['series']:
            cd.add_series(se['name'], se['values'])
        gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(o['x']), Inches(o['y']), Inches(o['w']), Inches(o['h']), cd)
        ch = gf.chart
        ch.font.size = Pt(16)
        ch.font.name = FONT
        drpr = ch.font._rPr
        for tag in ('a:ea', 'a:cs'):
            el = drpr.find(qn(tag))
            if el is None:
                el = etree.SubElement(drpr, qn(tag))
            el.set('typeface', FONT)
        ch.has_legend = len(o['series']) > 1
        if ch.has_legend:
            ch.legend.position = XL_LEGEND_POSITION.TOP
            ch.legend.include_in_layout = False
            ch.legend.font.size = Pt(16)
        plot = ch.plots[0]
        plot.gap_width = o.get('gap', 60)
        plot.overlap = -8
        plot.has_data_labels = True
        dl = plot.data_labels
        dl.font.size = Pt(16)
        dl.font.bold = True
        dl.number_format = '0'
        dl.number_format_is_linked = False
        dl.position = XL_LABEL_POSITION.OUTSIDE_END
        default = [BLUE, RED, RGBColor(0x7F, 0x7F, 0x7F)]
        for k, se in enumerate(o['series']):
            ser = plot.series[k]
            ser.format.fill.solid()
            ser.format.fill.fore_color.rgb = rgb(se['color']) if se.get('color') else default[k % 3]
        va = ch.value_axis
        va.minimum_scale, va.maximum_scale = 0, o['max']
        va.major_unit = o.get('major', 16)
        va.has_major_gridlines = True
        va.major_gridlines.format.line.color.rgb = RGBColor(0xE3, 0xE8, 0xEE)
        va.tick_labels.font.size = Pt(16)
        va.format.line.fill.background()
        if o.get('unit'):
            va.has_title = True
            va.axis_title.text_frame.text = o['unit']
            for p in va.axis_title.text_frame.paragraphs:
                for r in p.runs:
                    set_font(r, 16, RGBColor(0x59, 0x59, 0x59))
        ca = ch.category_axis
        ca.tick_labels.font.size = Pt(16)
        ca.format.line.color.rgb = RGBColor(0xA6, 0xA6, 0xA6)

    def stats(self, s, o):
        """数字卡片：items = [{num, unit, cap, color}]，按 cols 列排开（默认一行）。数字 36 磅粗体，说明 16 磅。"""
        items = o['items']
        cols = o.get('cols', len(items))
        rows = math.ceil(len(items) / cols)
        gap = o.get('gap', 0.2)
        cw = (o['w'] - gap * (cols - 1)) / cols
        ch = (o['h'] - gap * (rows - 1)) / rows
        for k, it in enumerate(items):
            r, c = divmod(k, cols)
            x, y = o['x'] + c * (cw + gap), o['y'] + r * (ch + gap)
            col = rgb(it.get('color', 'blue'))
            bg = s.shapes.add_shape(1, Inches(x), Inches(y), Inches(cw), Inches(ch))
            bg.fill.solid()
            bg.fill.fore_color.rgb = LIGHT_RED if col == RED else ALT
            bg.line.fill.background()
            bg.shadow.inherit = False
            top = s.shapes.add_shape(1, Inches(x), Inches(y), Inches(cw), Inches(0.06))
            top.fill.solid()
            top.fill.fore_color.rgb = col
            top.line.fill.background()
            top.shadow.inherit = False
            nh = min(0.75, ch * 0.55)
            tf = textbox(s, x + 0.1, y + 0.12, cw - 0.2, nh, anchor=MSO_ANCHOR.MIDDLE)
            p = tf.paragraphs[0]
            para_fmt(p, PP_ALIGN.CENTER, spacing=1.0)
            add_runs(p, [(str(it['num']), col, True, False)], o.get('numSize', 36))
            if it.get('unit'):
                add_runs(p, [(it['unit'], col, True, False)], o.get('unitSize', 18))
            tf = textbox(s, x + 0.1, y + 0.12 + nh, cw - 0.2, ch - nh - 0.18, anchor=MSO_ANCHOR.TOP)
            p = tf.paragraphs[0]
            para_fmt(p, PP_ALIGN.CENTER, spacing=1.05)
            add_runs(p, parse(it['cap'], BLACK), o.get('capSize', 16))

    def steps(self, s, o):
        """步骤条：items = [{title, text}]；圆圈编号 + 连线 + 标题（深蓝粗体）+ 一句说明。"""
        items = o['items']
        n = len(items)
        cw = o['w'] / n
        d = 0.5
        y = o['y']
        for k in range(n - 1):
            x0 = o['x'] + k * cw + cw / 2 + d / 2 + 0.05
            ln = s.shapes.add_connector(1, Inches(x0), Inches(y + d / 2), Inches(x0 + cw - d - 0.1), Inches(y + d / 2))
            ln.line.color.rgb = BLUE
            ln.line.width = Pt(2)
        for k, it in enumerate(items):
            cx = o['x'] + k * cw + cw / 2
            col = RED if it.get('key') else BLUE
            c = s.shapes.add_shape(9, Inches(cx - d / 2), Inches(y), Inches(d), Inches(d))
            c.fill.solid()
            c.fill.fore_color.rgb = col
            c.line.fill.background()
            c.shadow.inherit = False
            tf = c.text_frame
            tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]
            para_fmt(p, PP_ALIGN.CENTER, spacing=1.0)
            add_runs(p, [(str(k + 1), WHITE, True, False)], 18)
            tf = textbox(s, cx - cw / 2 + 0.08, y + d + 0.1, cw - 0.16, 0.42)
            p = tf.paragraphs[0]
            para_fmt(p, PP_ALIGN.CENTER, spacing=1.0)
            add_runs(p, parse(it['title'], col, True), 18)
            if it.get('text'):
                tf = textbox(s, cx - cw / 2 + 0.08, y + d + 0.55, cw - 0.16, o.get('textH', 0.9))
                p = tf.paragraphs[0]
                para_fmt(p, PP_ALIGN.CENTER, spacing=1.05)
                add_runs(p, parse(it['text'], BLACK), 16)

    # ---------------------------------------------------------------- 页面
    def cover_page(self):
        m = self.J['meta']
        shapes = {sh.name: sh for sh in self.cover.shapes}
        t = shapes.get('矩形 1')
        if t is not None:
            tf = t.text_frame
            for p in list(tf.paragraphs)[1:]:
                p._p.getparent().remove(p._p)
            p = tf.paragraphs[0]
            for r in list(p.runs):
                r._r.getparent().remove(r._r)
            para_fmt(p, PP_ALIGN.CENTER, spacing=1.0)
            add_runs(p, [(m['title'], WHITE, True, False)], m.get('titleSize', 40))
            if m.get('subtitle'):
                q = tf.add_paragraph()
                para_fmt(q, PP_ALIGN.CENTER, spacing=1.0)
                add_runs(q, [(m['subtitle'], TEAL, True, False)], m.get('subtitleSize', 30))
        a = shapes.get('矩形 2')
        if a is not None:
            tf = a.text_frame
            for p in list(tf.paragraphs)[1:]:
                p._p.getparent().remove(p._p)
            p = tf.paragraphs[0]
            for r in list(p.runs):
                r._r.getparent().remove(r._r)
            para_fmt(p, PP_ALIGN.CENTER, spacing=1.0)
            add_runs(p, [(f'汇报人：{m["reporter"]}', BLACK, False, False)], 28)
            q = tf.add_paragraph()
            para_fmt(q, PP_ALIGN.CENTER, spacing=1.2)
            add_runs(q, [(m['date'], BLACK, False, False)], 20)
        self.cover.notes_slide.notes_text_frame.text = m.get('coverNotes', '')

    def toc_page(self, cur, notes):
        s = self.prs.slides.add_slide(self.toc_layout)
        tf = textbox(s, 0.45, 1.45, 3.2, 0.85)
        p = tf.paragraphs[0]
        para_fmt(p)
        add_runs(p, [('目录', WHITE, True, False)], 40)
        tf = textbox(s, 0.5, 2.3, 3.2, 0.5)
        p = tf.paragraphs[0]
        para_fmt(p)
        add_runs(p, [('CONTENTS', WHITE, False, False)], 20)
        n = len(self.sections)
        pitch = min(1.2, 4.8 / n)
        y0 = 1.55 + (4.8 - pitch * n) / 2
        for i, sec in enumerate(self.sections):
            y = y0 + i * pitch
            on = cur < 0 or cur == i
            if cur == i:
                bar = s.shapes.add_shape(1, Inches(4.55), Inches(y - 0.05), Inches(8.25), Inches(pitch - 0.2))
                bar.fill.solid()
                bar.fill.fore_color.rgb = LIGHT
                bar.line.fill.background()
                acc = s.shapes.add_shape(1, Inches(4.55), Inches(y - 0.05), Inches(0.09), Inches(pitch - 0.2))
                acc.fill.solid()
                acc.fill.fore_color.rgb = RED
                acc.line.fill.background()
            tf = textbox(s, 4.85, y, 1.1, pitch - 0.3, anchor=MSO_ANCHOR.MIDDLE)
            p = tf.paragraphs[0]
            para_fmt(p)
            add_runs(p, [(f'{i + 1:02d}', BLUE if on else GREY, True, False)], 30)
            tf = textbox(s, 6.0, y, 6.6, pitch - 0.3, anchor=MSO_ANCHOR.MIDDLE)
            p = tf.paragraphs[0]
            para_fmt(p)
            add_runs(p, [(sec['name'], BLUE if on else GREY, on, False)], 26)
        s.notes_slide.notes_text_frame.text = notes or ''

    def body_page(self, pg):
        title = pg['title']
        sec = self.sections[pg['sec']]
        if title not in sec['items']:
            warnings.append(f'TOC「{title}」不在 sections[{pg["sec"]}].items 中')
        notes = pg.get('notes', '')
        if len(notes) < 80:
            warnings.append(f'NOTES「{title}」备注过短或缺失')
        if not pg.get('sum'):
            warnings.append(f'SUM「{title}」缺底部结论')
        elif tlen(plain(pg['sum'])) > 50:
            warnings.append(f'SUM「{title}」结论过长（{tlen(plain(pg["sum"])):.0f} 字，一行约 48 字）')
        s = self.prs.slides.add_slide(self.body_layout)
        tf = textbox(s, *SEC_BOX, name='ERD_SEC', anchor=MSO_ANCHOR.MIDDLE)
        p = tf.paragraphs[0]
        para_fmt(p, spacing=1.0)
        add_runs(p, [(sec['name'], WHITE, True, False)], 24)
        tf = textbox(s, *TITLE_BOX, name='ERD_TITLE', anchor=MSO_ANCHOR.MIDDLE)
        p = tf.paragraphs[0]
        para_fmt(p, spacing=1.0)
        add_runs(p, [(title, BLUE, True, False)], 24)
        if pg.get('sub'):
            tf = textbox(s, *SUB_BOX, name='ERD_SUB', anchor=MSO_ANCHOR.MIDDLE)
            p = tf.paragraphs[0]
            para_fmt(p, spacing=1.0)
            add_runs(p, parse(pg['sub'], BLACK, False, True), 18)
        for it in pg['items']:
            if it['kind'] == 'col':
                self.place_col(s, title, it['blocks'], it['x'], it['w'], it.get('y0'), it.get('y1'))
            elif it['kind'] == 'table':
                self.table(s, it)
            elif it['kind'] == 'chart':
                self.chart(s, it)
            elif it['kind'] == 'stats':
                self.stats(s, it)
            elif it['kind'] == 'steps':
                self.steps(s, it)
        if pg.get('sum'):
            tf = textbox(s, *SUM_BOX, name='ERD_SUM', anchor=MSO_ANCHOR.MIDDLE)
            p = tf.paragraphs[0]
            para_fmt(p, PP_ALIGN.CENTER, spacing=1.0)
            add_runs(p, [(plain(pg['sum']), RED, True, False)], 18)
        s.notes_slide.notes_text_frame.text = notes

    def build(self, out):
        self.cover_page()
        self.toc_page(-1, self.J['meta'].get('tocNotes', ''))
        for pg in self.J['pages']:
            if pg['type'] == 'toc':
                self.toc_page(pg['cur'], pg.get('notes', ''))
            else:
                self.body_page(pg)
        # 删除模板里的示例目录页、示例正文页；结尾页移到最后
        lst = self.prs.slides._sldIdLst

        def find_el(part):
            for el in lst:
                if self.prs.part.related_part(el.get(qn('r:id'))) is part:
                    return el
            return None

        for sl in (self.tpl_toc, self.tpl_body):
            el = find_el(sl.part)
            if el is not None:
                rid = el.get(qn('r:id'))
                lst.remove(el)
                self.prs.part.drop_rel(rid)
        el = find_el(self.end.part)
        lst.remove(el)
        lst.append(el)
        self.end.notes_slide.notes_text_frame.text = self.J['meta'].get('endNotes', '谢谢大家，欢迎老师和同学们批评指正。')
        self.prs.save(out)


def main():
    args = sys.argv[1:]
    tpl = None
    if '--template' in args:
        i = args.index('--template')
        tpl = args[i + 1]
        del args[i:i + 2]
    if len(args) != 2:
        print(__doc__)
        sys.exit(1)
    spec, out = args
    J = json.loads(subprocess.run(['node', os.path.join(HERE, 'export_spec.js'), spec], check=True, capture_output=True, text=True).stdout)
    tpl = tpl or J.get('template') or DEFAULT_TPL
    if not os.path.exists(tpl):
        print(f'模板 {tpl} 不存在，改用 skill 自带模板 {DEFAULT_TPL}')
        tpl = DEFAULT_TPL
    Deck(J, tpl).build(out)
    print('wrote', out, '（模板：', os.path.basename(tpl), '）')
    if warnings:
        print(f'\n{len(warnings)} 条提示：')
        for w in warnings:
            print('  -', w)
        if any(not w.startswith('CHECK') for w in warnings):
            print('存在必须处理的问题（OVERFLOW / NOTES / TOC / SUM）')
            sys.exit(2)
    else:
        print('无警告')


if __name__ == '__main__':
    main()

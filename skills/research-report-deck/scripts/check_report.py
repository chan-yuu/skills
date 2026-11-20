#!/usr/bin/env python3
"""检查实验汇报 PPT：版式硬性要求 + 配色 + 语言要求 + 把底部结论连起来通读。

用法：python check_report.py <deck.pptx> [--ban 词1,词2,...] [--ban-file banned.txt]
  --ban / --ban-file：这份汇报自己的内部代号（任务编号、组名、回合编号、种子号等），页面和备注里都不许出现。

错误（必须修改后重建）：
  1. 字体不是微软雅黑（微软雅黑 / Microsoft YaHei 都算），或字号小于 16
  2. 内容页没有备注或备注少于 80 字
  3. 页面文字含「」，或残留占位文字（此处插入、TODO、手写区、xxx）——示意图要导出成图片放上去，不留占位
  4. 页面或备注里出现任务编号（T85 这类）、提交哈希、--ban 里的代号
  5. 模板版（build_deck.py 生成，形状名 ERD_*）：底部结论不是红色 C00000；部分名不是白色；页面标题不是深蓝 072C7F
提示（逐条看，必要时改）：
  6. 正文出现规定以外的颜色（正文只用深蓝 072C7F、红 C00000、黑；表头白字）
  7. 页面上出现常见的内部术语 / 缩写（旁路、初态、留出集、p95 …）：要么换成白话，要么在第一次出现时解释
  8. 底部结论过长（> 50 字）、过短（< 14 字）、含空话（非常、显著提升、有效地、进一步 …）或口语（咱们、其实、说白了 …）
  9. “AI 腔”：一段里“标签：分句；分句；分句”（引导词后接两个以上分号）；一栏里连续三段以上都以“短标签：”开头
 10. 全篇没有视频
最后打印“底部结论通读”：只读这些句子，应能讲出完整的故事。
需要：python-pptx
"""
import re
import sys

from pptx import Presentation
from pptx.util import Emu

TASK_ID = re.compile(r'(?<![A-Za-z0-9])T\d{2,3}(?![0-9])')
HASH = re.compile(r'(?<![0-9a-zA-Z])(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{7,40}(?![0-9a-zA-Z])')
PLACEHOLDER = ('此处插入', 'TODO', '手写区', 'xxx')
JARGON = ('旁路', '初态', '留出集', '开发集', '代理', '激活', '近场', '球·步', '部位·步', 'p95', 'p99', 'p05', 'MDa', '冻结代理',
          'shadow', 'held-out', 'heldout', 'seed', 'ckpt', '检查点', '适配种子', '判据 v', '帧 45')
FILLER = ('非常', '显著提升', '有效地', '进一步', '综上', '充分', '极大', '全面', '深入', '赋能', '助力')
COLLOQUIAL = ('咱们', '其实', '说白了', '一句话', '搞定', '超级', '啥', '咋', '挺', '蛮')
FONTS = ('微软雅黑', 'Microsoft YaHei')
BODY_COLORS = {'072C7F', 'C00000', '000000', 'FFFFFF'}
LABEL = re.compile(r'^[^，。；：:]{1,8}[：:]')


def tlen(s):
    return sum(0.55 if ord(ch) < 256 else 1 for ch in s)


def shape_texts(sh):
    if sh.has_text_frame:
        yield sh.text_frame
    if getattr(sh, 'has_table', False) and sh.has_table:
        for r in sh.table.rows:
            for c in r.cells:
                yield c.text_frame


def run_color(r):
    try:
        if r.font.color is not None and r.font.color.type is not None and r.font.color.rgb is not None:
            return str(r.font.color.rgb)
    except (AttributeError, TypeError):
        return None
    return None


def main(path, banned):
    p = Presentation(path)
    errors, hints, sums, n_video = [], [], [], 0
    for i, sl in enumerate(p.slides, 1):
        runs, alltext = [], []
        names = {sh.name for sh in sl.shapes}
        templ = 'ERD_SUM' in names or 'ERD_TITLE' in names        # build_deck.py 生成的内容页
        tpl_end = i == len(p.slides) and not templ and not any(n.startswith('ERD_') for n in names)  # 模板原样的结尾页
        label_streak = 0
        for sh in sl.shapes:
            if sh.shape_type == 16 or 'movie' in sh.name.lower() or 'media' in sh.name.lower():
                n_video += 1
            for tf in shape_texts(sh):
                for para in tf.paragraphs:
                    ptxt = ''.join(r.text for r in para.runs)
                    if templ and sh.has_text_frame and not sh.name.startswith('ERD_'):
                        if LABEL.match(ptxt) and ptxt.count('；') >= 2:
                            hints.append(f'第 {i} 页：“标签：分句；分句；分句”式写法，改成通顺的句子或拆开（{ptxt[:24]}…）')
                        label_streak = label_streak + 1 if LABEL.match(ptxt) else 0
                        if label_streak == 3:
                            hints.append(f'第 {i} 页：连续三段以上以“短标签：”开头，像机器列点；换成小标题、表格或成段叙述')
                    for r in para.runs:
                        runs.append(r)
                        alltext.append(r.text)
                        if r.font.size and r.font.size.pt < 16:
                            errors.append(f'第 {i} 页：字号 {r.font.size.pt} < 16（{r.text[:20]}）')
                        if r.font.name and r.font.name not in FONTS and not tpl_end:
                            errors.append(f'第 {i} 页：字体 {r.font.name}（{r.text[:20]}）')
                        col = run_color(r)
                        if templ and col and r.text.strip():
                            if sh.name == 'ERD_SUM' and col != 'C00000':
                                errors.append(f'第 {i} 页：底部结论不是红色 C00000（{col}）')
                            elif sh.name == 'ERD_SEC' and col != 'FFFFFF':
                                errors.append(f'第 {i} 页：部分名不是白色（{col}）')
                            elif sh.name == 'ERD_TITLE' and col != '072C7F':
                                errors.append(f'第 {i} 页：页面标题不是深蓝 072C7F（{col}）')
                            elif col not in BODY_COLORS:
                                hints.append(f'第 {i} 页：正文颜色 {col} 不在深蓝 / 红 / 黑之内（{r.text[:16]}）')
            # 底部结论：模板版按形状名 ERD_SUM；旧版按 y ≈ 6.74 in 的居中文字
            if sh.has_text_frame and sh.text_frame.text.strip() and (
                    sh.name == 'ERD_SUM' or (not templ and abs(Emu(sh.top).inches - 6.74) < 0.05)):
                sums.append((i, sh.text_frame.text.strip()))
        text = ''.join(alltext)
        note = sl.notes_slide.notes_text_frame.text.strip() if sl.has_notes_slide else ''
        if '「' in text or '」' in text:
            errors.append(f'第 {i} 页：页面文字含「」')
        for bad in PLACEHOLDER:
            if bad in text:
                errors.append(f'第 {i} 页：残留占位文字「{bad}」')
        is_content = any(s[0] == i for s in sums)
        if i > 1 and len(note) < (80 if is_content else 30):
            errors.append(f'第 {i} 页：备注缺失或过短（{len(note)} 字）')
        for where, s in (('页面', text), ('备注', note)):
            for m in TASK_ID.findall(s):
                errors.append(f'第 {i} 页{where}：出现任务编号 {m}')
            for m in HASH.findall(s):
                errors.append(f'第 {i} 页{where}：疑似提交哈希 {m}')
            for b in banned:
                if b and b in s:
                    errors.append(f'第 {i} 页{where}：出现内部代号「{b}」')
        for j in JARGON:
            if j in text:
                hints.append(f'第 {i} 页：页面出现「{j}」——换成白话或在首次出现处解释')
    for i, s in sums:
        n = tlen(s)
        if n > 50:
            hints.append(f'第 {i} 页结论过长（{n:.0f} 字）：{s}')
        if n < 14:
            hints.append(f'第 {i} 页结论过短，可能没有说出中心意思：{s}')
        for f in FILLER + COLLOQUIAL:
            if f in s:
                hints.append(f'第 {i} 页结论含空话或口语「{f}」：{s}')
    if n_video == 0:
        hints.append('全篇没有视频：过程类内容（动作、对比、时间序列）优先用视频表达')

    print(f'共 {len(p.slides)} 页，视频 {n_video} 段')
    if errors:
        print(f'\n{len(errors)} 个错误（必须修改）：')
        for x in errors:
            print('  -', x)
    if hints:
        print(f'\n{len(hints)} 条提示：')
        for x in hints:
            print('  -', x)
    print('\n底部结论通读（只读这些句子，应能讲出完整的故事）：')
    for i, s in sums:
        print(f'  [{i:>2}] {s}')
    if errors:
        sys.exit(2)
    print('\n版式、配色与语言硬性检查全部通过')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    banned = []
    args = sys.argv[2:]
    for k, a in enumerate(args):
        if a == '--ban' and k + 1 < len(args):
            banned += [x.strip() for x in args[k + 1].split(',') if x.strip()]
        if a == '--ban-file' and k + 1 < len(args):
            banned += [x.strip() for x in open(args[k + 1], encoding='utf-8').read().splitlines() if x.strip() and not x.startswith('#')]
    main(sys.argv[1], banned)

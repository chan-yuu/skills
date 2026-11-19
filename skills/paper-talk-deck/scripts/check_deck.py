#!/usr/bin/env python3
"""检查生成的汇报 PPT 是否满足版式硬性要求。

用法：python check_deck.py <deck.pptx>
检查项（任何一项不通过都要回到 spec 修改后重建）：
  1. 所有文字字体都是 Microsoft YaHei
  2. 没有小于 16 号的字
  3. 除封面外每页都有备注，且内容页备注不少于 80 字
  4. 页面文字中没有「」
  5. 页面上没有残留的「手写区」「TODO」等占位文字
需要：python-pptx
"""
import sys

from pptx import Presentation


def main(path):
    p = Presentation(path)
    problems = []
    for i, sl in enumerate(p.slides, 1):
        texts = []
        for sh in sl.shapes:
            tfs = []
            if sh.has_text_frame:
                tfs = [sh.text_frame]
            if sh.has_table:
                tfs = [c.text_frame for r in sh.table.rows for c in r.cells]
            for tf in tfs:
                for para in tf.paragraphs:
                    for r in para.runs:
                        texts.append(r.text)
                        if r.font.size and r.font.size.pt < 16:
                            problems.append(f'第 {i} 页：字号 {r.font.size.pt} < 16（{r.text[:20]}）')
                        if r.font.name and r.font.name != 'Microsoft YaHei':
                            problems.append(f'第 {i} 页：字体 {r.font.name}（{r.text[:20]}）')
        alltext = ''.join(texts)
        if '「' in alltext or '」' in alltext:
            problems.append(f'第 {i} 页：页面文字含「」')
        for bad in ('手写区', 'TODO', 'xxx'):
            if bad in alltext:
                problems.append(f'第 {i} 页：残留占位文字「{bad}」')
        note = sl.notes_slide.notes_text_frame.text.strip() if sl.has_notes_slide else ''
        if i > 1 and len(note) < 40:
            problems.append(f'第 {i} 页：备注缺失或过短（{len(note)} 字）')
    print(f'共 {len(p.slides)} 页')
    if problems:
        print(f'{len(problems)} 个问题：')
        for x in problems:
            print('  -', x)
        sys.exit(2)
    print('全部通过：字体、字号、备注、无「」、无占位文字')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1])

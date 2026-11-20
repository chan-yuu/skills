"""storyboard.md → voice/lines.json + voice/lines.md + voice/pronunciation_report.md（方案 §3.1–3.3）。

    ~/.venvs/manim/bin/python voice/make_lines.py
每句三份文本：display（字幕，即讲稿原文）、spoken（规范化朗读文本）、tts（含拼音修补标记，送入 CosyVoice）。
"""
import json
import os
import re

import yaml
from pypinyin import Style, pinyin
import pypinyin.constants as pyc

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

DIG = '零一二三四五六七八九'


def int_cn(n: int) -> str:
    if n < 10:
        return DIG[n]
    if n < 20:
        return '十' + (DIG[n % 10] if n % 10 else '')
    if n < 100:
        return DIG[n // 10] + '十' + (DIG[n % 10] if n % 10 else '')
    if n < 1000:
        h, r = divmod(n, 100)
        s = DIG[h] + '百'
        if r == 0:
            return s
        if r < 10:
            return s + '零' + DIG[r]
        return s + (DIG[r // 10] + '十' + (DIG[r % 10] if r % 10 else ''))
    if n < 10000:
        k, r = divmod(n, 1000)
        s = DIG[k] + '千'
        if r == 0:
            return s
        if r < 100:
            return s + '零' + int_cn(r)
        return s + int_cn(r)
    return ''.join(DIG[int(c)] for c in str(n))


def num_cn(s: str) -> str:
    """'37.6' → 三十七点六；'0.03' → 零点零三"""
    if '.' in s:
        a, b = s.split('.', 1)
        return int_cn(int(a)) + '点' + ''.join(DIG[int(c)] for c in b)
    return int_cn(int(s))


def normalize(text: str, lex: dict) -> str:
    t = text
    # 1) 词典替换（最长优先）
    entries = {}
    for sec in ('names', 'abbr', 'symbols'):
        entries.update(lex.get(sec, {}) or {})
    for k in sorted(entries, key=len, reverse=True):
        v = entries[k]
        if re.fullmatch(r'[A-Za-z0-9 \-]+', k):
            t = re.sub(r'(?<![A-Za-z0-9])' + re.escape(k) + r'(?![A-Za-z0-9])', v, t)
        else:
            t = t.replace(k, v)
    # 2) 数字规则
    N = r'(\d+(?:\.\d+)?)'
    t = re.sub(N + r'\s*%', lambda m: '百分之' + num_cn(m.group(1)), t)
    t = re.sub(N + r'\s*倍', lambda m: num_cn(m.group(1)) + '倍', t)
    units = lex.get('units', {})
    for u in sorted(units, key=len, reverse=True):
        t = re.sub(N + r'\s*' + re.escape(u) + r'(?![A-Za-z])', lambda m, u=u: num_cn(m.group(1)) + units[u], t)
    # 年份逐位读：2025 年 → 二零二五年
    t = re.sub(r'(\d{4})\s*年', lambda m: ''.join(DIG[int(c)] for c in m.group(1)) + '年', t)
    # 附录 C.2 → 附录 C 点二；3.3 节 → 三点三节
    t = re.sub(r'([A-Z])\.(\d)', lambda m: m.group(1) + ' 点' + DIG[int(m.group(2))], t)
    t = re.sub(r'(\d+)\.(\d+)\s*节', lambda m: num_cn(m.group(1) + '.' + m.group(2)) + '节', t)
    # 2a / 2c（图中子图编号）→ 二 a
    t = re.sub(r'(?<![A-Za-z0-9.])(\d)([a-d])(?![A-Za-z])', lambda m: DIG[int(m.group(1))] + ' ' + m.group(2), t)
    # 其余数字
    t = re.sub(N, lambda m: num_cn(m.group(1)), t)
    t = re.sub(r'[ ]{2,}', ' ', t)
    t = re.sub(r'(?<=[^\x00-\x7f]) (?=[^\x00-\x7f])', '', t)
    t = re.sub(r' ?([，。、：；！？“”（）]) ?', r'\1', t)
    return t.strip()


def is_han(c):
    return '一' <= c <= '鿿'


# 常用多音字（只有这些字才可能标红；pypinyin 字典里的生僻读音不算）
COMMON_POLY = set('重行长还调处奇量系着只应冲曲背差率得给校数倒空为省折钉落降传种分划难乐模解觉'
                  '卡少强参称乘担当弹发好号间将教据便切任相兴要约正中转似结累没塞散识提角几尽圈扎载晕'
                  '朝露薄藏供横济禁看蒙磨铺屏任丧扇舍属刷说挑吐委吓鲜削血压咽涨挣仆漂佛')
# 读音可信的常用多音虚词，不标红（避免把整句都变成拼音标记）
TRUSTED = set('的了地得着和都还要为一不个是在会么那这上下大小来过把给好分相当中看说没几')


def split_pinyin(py: str):
    """'chóng' → ('ch', 'óng')；零声母 'yìng' → ('y', 'ìng')"""
    for ini in ('zh', 'ch', 'sh', 'b', 'p', 'm', 'f', 'd', 't', 'n', 'l', 'g', 'k', 'h',
                'j', 'q', 'x', 'r', 'z', 'c', 's', 'y', 'w'):
        if py.startswith(ini):
            return ini, py[len(ini):]
    return '', py


def analyze(spoken: str, poly: dict):
    """返回 (逐字读音列表, 报告项列表, tts 文本)"""
    n = len(spoken)
    forced = {}   # 位置 → (拼音, inject, 来源词)
    for w in sorted(poly, key=len, reverse=True):
        ch, py, inj = poly[w]
        for m in re.finditer(re.escape(w), spoken):
            pos = m.start() + w.index(ch)
            if pos not in forced:
                forced[pos] = (py, bool(inj), w)
    # pypinyin（带短语词典）+ 分词，判定每个字是否由短语确定
    pys = pinyin(spoken, style=Style.TONE, errors=lambda x: [[c] for c in x], heteronym=False)
    flat = [x[0] for x in pys]
    if len(flat) != n:  # 防御：长度不一致时逐字回退
        flat = [pinyin(c, style=Style.TONE)[0][0] for c in spoken]
    report, out = [], []
    for i, c in enumerate(spoken):
        if not is_han(c):
            out.append(c)
            continue
        multi = c in COMMON_POLY
        if i in forced:
            py, inj, w = forced[i]
            report.append(dict(pos=i, char=c, py=py, src=f'领域词典「{w}」', inject=inj, red=False))
            if inj:
                ini, fin = split_pinyin(py)
                out.append(f'[{ini}][{fin}]')
            else:
                out.append(c)
            continue
        out.append(c)
        if multi:
            covered = any(spoken[a:a + L] in pyc.PHRASES_DICT
                          for L in (4, 3, 2) for a in range(i - L + 1, i + 1) if a >= 0 and a + L <= n)
            red = (not covered) and c not in TRUSTED
            report.append(dict(pos=i, char=c, py=flat[i], src='pypinyin 短语' if covered else 'pypinyin 单字默认',
                               inject=False, red=red))
    return report, ''.join(out)


def parse_storyboard(path):
    lines, chapter, shot, shot_title, src = [], None, None, '', ''
    for raw in open(path, encoding='utf-8'):
        s = raw.rstrip('\n')
        m = re.match(r'^## 第 (\d+) 章 (.+?)（', s)
        if m:
            chapter = int(m.group(1))
            continue
        m = re.match(r'^### (\d+\.\d+) (.+?) ｜ (.+?)(?: ｜ .*)?$', s)   # 第三栏（旧版的时长）可有可无
        if m:
            shot, shot_title, src = m.group(1), m.group(2).strip(), m.group(3).strip()
            continue
        m = re.match(r'^- \[(\d+\.\d+\.\d+)\] (.+)$', s)
        if m:
            lines.append(dict(id=m.group(1), chapter=chapter, shot=shot, shot_title=shot_title,
                              source=src, display=m.group(2).strip()))
    return lines


def main():
    lex = yaml.safe_load(open(os.path.join(HERE, 'lexicon.yaml'), encoding='utf-8'))
    poly = yaml.safe_load(open(os.path.join(HERE, 'polyphones.yaml'), encoding='utf-8'))
    overrides_p = os.path.join(HERE, 'overrides.yaml')   # 人工改写：id → spoken（读音修补第 3 种手段）
    overrides = yaml.safe_load(open(overrides_p, encoding='utf-8')) if os.path.exists(overrides_p) else {}
    overrides = overrides or {}
    lines = parse_storyboard(os.path.join(ROOT, 'storyboard.md'))
    rep_md = ['# 多音字判定报告（自动生成）', '',
              '> 🔴 = pypinyin 无法依据短语确定读音的字；💉 = 已在 tts 文本中注入拼音标记', '',
              '| 句号 | 字 | 判定读音 | 依据 | 上下文 |', '|---|---|---|---|---|']
    md = ['# 逐句三份文本（自动生成，勿手改；改读音请改 lexicon.yaml / polyphones.yaml / overrides.yaml）', '']
    for L in lines:
        sp = overrides.get(L['id']) or normalize(L['display'], lex)
        L['spoken'] = sp
        report, tts = analyze(sp, poly)
        L['tts'] = tts
        L['poly'] = [dict(char=r['char'], py=r['py'], inject=r['inject'], red=r['red'],
                          ctx=sp[max(0, r['pos'] - 4): r['pos'] + 5]) for r in report]
        for r in report:
            if r['inject'] or r['red'] or r['src'].startswith('领域'):
                mark = ('🔴' if r['red'] else '') + ('💉' if r['inject'] else '')
                ctx = sp[max(0, r['pos'] - 4): r['pos'] + 5]
                rep_md.append(f"| {L['id']} | {r['char']} {mark} | {r['py']} | {r['src']} | {ctx} |")
        md += [f"### [{L['id']}]", f"- display: {L['display']}", f"- spoken: {sp}", f"- tts: {tts}", '']
    json.dump(lines, open(os.path.join(HERE, 'lines.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(os.path.join(HERE, 'lines.md'), 'w', encoding='utf-8').write('\n'.join(md))
    open(os.path.join(HERE, 'pronunciation_report.md'), 'w', encoding='utf-8').write('\n'.join(rep_md) + '\n')
    nred = sum(1 for L in lines for r in L['poly'] if r['red'])
    ninj = sum(1 for L in lines for r in L['poly'] if r['inject'])
    print(f'{len(lines)} lines, {sum(len(L["display"]) for L in lines)} chars; red={nred} injected={ninj}')


if __name__ == '__main__':
    main()

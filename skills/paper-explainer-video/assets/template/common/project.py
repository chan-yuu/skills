"""读取工程配置 video.yaml（不依赖 manim，合成环境和动画环境都能用）。"""
import os

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_CFG = None


def cfg():
    global _CFG
    if _CFG is None:
        with open(os.path.join(ROOT, 'video.yaml'), encoding='utf-8') as f:
            _CFG = yaml.safe_load(f) or {}
        n = 0
        for i, c in enumerate(_CFG.get('chapters', [])):
            c['index'] = i
            c.setdefault('numbered', True)
            c.setdefault('theme', 'steady')
            if c['numbered']:
                n += 1
                c['number'] = n
            else:
                c['number'] = None
    return _CFG


def chapters():
    return cfg()['chapters']


def scenes():
    return [c['scene'] for c in chapters()]


def chapter_of(scene):
    for c in chapters():
        if c['scene'] == scene:
            return c
    raise KeyError(f'video.yaml 里没有场景 {scene}')


def speed():
    return float(os.environ.get('VOICE_SPEED', cfg().get('speed', 1.2)))


def final_speed():
    return float(os.environ.get('FINAL_SPEED', cfg().get('final_speed', 1.0)))


def voice_ref():
    v = cfg().get('voice', {}) or {}
    return (os.path.join(ROOT, v.get('ref_wav', 'voice/reference.wav')),
            os.path.join(ROOT, v.get('ref_text', 'voice/reference.txt')))


if __name__ == '__main__':          # build/render.sh 用：打印 "Scene module" 每行一个
    for c in chapters():
        print(c['scene'], c['module'])

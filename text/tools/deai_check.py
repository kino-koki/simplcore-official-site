# -*- coding: utf-8 -*-
"""文本包去 AI 味守护：扫描导览腔、自指腔与营销词。

用法：python3 text/tools/deai_check.py
命中即列出并以退出码 1 结束。技术口径词（原生/纯度/严格/明确/一律/始终/
优雅排空/核心/引擎/稳健）不禁用——它们是本站的证据纪律术语，不是 AI 腔。
"""
from __future__ import annotations
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
TEXT = ROOT/'text'
BAN = ['这一页','这一站','本页只做','本站只负责','讲清','说清边界','写清',
       '怎么读','该怎么读','通俗','总结复述','继续探索','三件套',
       '赋能','打造','引领','颠覆','一站式','全方位','重新定义','无缝','极致',
       '下一代','新篇章','值得注意的是','显而易见','综上','总之','不难看出',
       '沉浸式','一目了然','带你','我们一起','先说清','留成口号','诚实边界',
       '边界写得比成绩更清楚','优秀的','强大的','显著的','革命性','前沿']

def main():
    hits=[]
    for p in sorted((TEXT/'pages').glob('*.md'))+[TEXT/'ui.md',TEXT/'meta.md',TEXT/'runtime.md']:
        if p.name=='改写记录.md': continue
        for i,ln in enumerate(p.read_text(encoding='utf-8').splitlines(),1):
            if '\t' not in ln or ln.lstrip().startswith(('#','>')): continue
            k,tag,t=ln.split('\t',2)
            for w in BAN:
                if w in t: hits.append((p.name,k,w,t[:120]))
    if hits:
        print(f'FAIL: {len(hits)} 处 AI 味命中')
        for f,k,w,t in hits: print(f'  {f} {k} <{w}> {t}')
        sys.exit(1)
    print('OK: 文本包无导览腔与营销词命中')

if __name__=='__main__': main()

# -*- coding: utf-8 -*-
"""数字与拉丁术语守护：多轮改文案时，证据不能被改走。

用法：
    python3 text/tools/numeric_guard.py --init   # 首次生成基线（只做一次）
    python3 text/tools/numeric_guard.py          # 每轮改写后校验

按 key 提取「数字 / 单位 / 拉丁技术词」的多重集，与 tools/数字基线.json 比对。
只改中文措辞时这个集合应当逐条不变；动了读数、单位、型号、缩写就会直接报错。
"""
from __future__ import annotations
from pathlib import Path
import json, re, sys, collections

ROOT = Path(__file__).resolve().parents[2]
TEXT = ROOT/'text'
BASE = Path(__file__).resolve().parent/'数字基线.json'
TOKEN = re.compile(r'[A-Za-z0-9][A-Za-z0-9.×+−/%\-]*')

def load_pack():
    out = {}
    for p in sorted((TEXT/'pages').glob('*.md')) + [TEXT/'ui.md', TEXT/'meta.md', TEXT/'runtime.md']:
        for ln in p.read_text(encoding='utf-8').splitlines():
            if '\t' not in ln or ln.lstrip().startswith(('#','>')): continue
            k, tag, t = ln.split('\t',2)
            out[k] = dict(collections.Counter(TOKEN.findall(t)))
    return out

def main():
    pack = load_pack()
    if '--init' in sys.argv:
        BASE.write_text(json.dumps(pack, ensure_ascii=False, indent=1)+'\n', encoding='utf-8')
        n = sum(sum(v.values()) for v in pack.values())
        print(f'基线已生成：{len(pack)} 条文案 / {n} 个数字或术语 token')
        return
    if not BASE.exists(): sys.exit('缺基线，先跑 --init')
    base = json.loads(BASE.read_text(encoding='utf-8'))
    bad = []
    if set(pack) != set(base):
        bad.append(('key 集合', f'基线 {len(base)} 条', f'当前 {len(pack)} 条'))
    for k in base:
        if k not in pack: continue
        b, c = base[k], pack[k]
        if b != c:
            diff = {w: (b.get(w,0), c.get(w,0)) for w in set(b)|set(c) if b.get(w,0)!=c.get(w,0)}
            bad.append((k, str(diff), ''))
    if bad:
        print(f'FAIL: {len(bad)} 条文案的数字/术语被改动')
        for k,a,b in bad[:20]: print(f'  {k}\n    基线: {a[:200]}\n    当前: {b[:200]}')
        sys.exit(1)
    n = sum(sum(v.values()) for v in pack.values())
    print(f'OK: {len(pack)} 条文案 / {n} 个数字与术语 token 与基线逐条一致')

if __name__=='__main__': main()

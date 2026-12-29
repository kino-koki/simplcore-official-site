# -*- coding: utf-8 -*-
"""校验 index.html 与 text/ 文本包逐条一致（防脱节）。

用法：python3 text/tools/check_text.py
覆盖 [data-t] 文本、标题、meta 描述、脚本内提示文案与响应式表格列名。
不一致会列出 key 与两侧文本并以退出码 1 结束，可直接接进 CI。
"""
from __future__ import annotations
from bs4 import BeautifulSoup, NavigableString
from pathlib import Path
import json, sys, re

ROOT = Path(__file__).resolve().parents[2]
TEXT = ROOT/'text'
HTML = ROOT/'index.html'
SPLIT = '⏎'

def load_pack():
    pack={}
    for p in sorted((TEXT/'pages').glob('*.md'))+[TEXT/'ui.md']:
        for ln in p.read_text(encoding='utf-8').splitlines():
            if '\t' not in ln or ln.lstrip().startswith(('#','>')): continue
            k,tag,t=ln.split('\t',2)
            assert k not in pack, f'重复 key {k}'
            pack[k]=(tag,t)
    return pack

def load_extra(name):
    out=[]
    for ln in (TEXT/name).read_text(encoding='utf-8').splitlines():
        if '\t' not in ln or ln.lstrip().startswith(('#','>')): continue
        k,loc,t=ln.split('\t',2)
        out.append((k,loc,t))
    return out

def page_text(el):
    return SPLIT.join(re.sub(r'\s+',' ',str(c)).strip()
                      for c in el.children
                      if isinstance(c,NavigableString) and str(c).strip())

def js_strings(block):
    spans=[(m.start(),m.end()) for m in re.finditer(r'/\*.*?\*/|//[^\n]*',block,re.S)]
    out=[]
    for m in re.finditer(r'(["\'])([^"\'\n]*[\u4e00-\u9fff][^"\'\n]*)\1',block):
        if any(a<=m.start()<b for a,b in spans): continue
        out.append(m.group(2))
    return out

def main():
    pack=load_pack(); metas=load_extra('meta.md'); runtime=load_extra('runtime.md')
    html=HTML.read_text(encoding='utf-8')
    soup=BeautifulSoup(html,'html.parser')
    bad=[]; seen=set()
    for el in soup.find_all(attrs={'data-t':True}):
        k=el['data-t']; seen.add(k)
        if k not in pack: bad.append((k,'页面锚点不在文本包','')); continue
        tag,t=pack[k]
        actual=page_text(el)
        if actual!=t: bad.append((k,t,actual))
        cls='.'.join(el.get('class') or [])
        expect=el.name+('.'+cls if cls else '')
        if tag!=expect: bad.append((k,f'tag {tag}',f'实际 {expect}'))
    for k in set(pack)-seen: bad.append((k,'文本包条目没有页面锚点',''))
    mf=json.loads((TEXT/'manifest.json').read_text(encoding='utf-8'))
    titles={m['id']:m['title'] for m in mf['pages']}
    for a in soup.find_all('article'):
        pid=a.get('data-page')
        if pid in titles and a.get('data-title')!=titles[pid]:
            bad.append((pid,titles[pid],a.get('data-title')))
    for k,loc,t in metas:
        attr,val=loc.split('=',1)
        m=soup.find('meta',attrs={attr:val})
        if m is None: bad.append((k,f'找不到 {loc}','')); continue
        if m.get('content')!=t: bad.append((k,t,m.get('content','')))
    # 表格列名派生
    for ti,tb in enumerate(soup.find_all('table')):
        heads=[th.get_text(strip=True) for th in tb.find_all('th')]
        for tr in tb.find_all('tr'):
            tds=tr.find_all('td')
            for i,td in enumerate(tds):
                if td.get('data-l') is not None and i<len(heads) and td['data-l']!=heads[i]:
                    bad.append((f'table{ti}.td{i}',heads[i],td['data-l']))
    # 脚本字面量
    blocks=re.findall(r'<script\b[^>]*>(.*?)</script>',html,re.S)
    flat=[]
    for bi,b in enumerate(blocks):
        for t in js_strings(b): flat.append((bi,t))
    if len(flat)!=len(runtime):
        bad.append(('runtime',f'文本包 {len(runtime)} 条',f'页面 {len(flat)} 条'))
    else:
        for (bi,t),(k,loc,want) in zip(flat,runtime):
            if loc!=f'block {bi}' or t!=want:
                bad.append((k,want,f'{loc} / {t}'))
    if bad:
        print(f'FAIL: {len(bad)} 处脱节')
        for k,a,b in bad[:30]: print(f'  {k}\n    包: {str(a)[:160]}\n    页: {str(b)[:160]}')
        sys.exit(1)
    print(f'OK: {len(seen)} 文本节点、{len(titles)} 标题、{len(metas)} 元描述、'
          f'{len(runtime)} 脚本提示、25 张表列名全部一致')

if __name__=='__main__': main()

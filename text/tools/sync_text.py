# -*- coding: utf-8 -*-
"""把 text/ 文本包同步回 index.html（文本包是全站中文文案的唯一来源）。

用法：python3 text/tools/sync_text.py

覆盖四类文案：
  pages/*.md + ui.md  → [data-t] 元素的直接文本（⏎ 分段保留内联链接）
  manifest.json       → article[data-title]
  meta.md             → <meta> 中文描述
  runtime.md          → <script> 里的中文字符串字面量（按出现顺序）
另把响应式表格 td[data-l] 派生为对应表头文本，避免列名与正文脱节。

只改文案，不动样式、脚本逻辑、结构与路由。同步完跑 check_text.py 验收。
"""
from __future__ import annotations
from bs4 import BeautifulSoup, NavigableString
from pathlib import Path
import json, re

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

def js_strings(block):
    """返回 (start,end,text)：块内中文字符串字面量，排除注释里的。"""
    spans=[(m.start(),m.end()) for m in re.finditer(r'/\*.*?\*/|//[^\n]*',block,re.S)]
    out=[]
    for m in re.finditer(r'(["\'])([^"\'\n]*[\u4e00-\u9fff][^"\'\n]*)\1',block):
        if any(a<=m.start()<b for a,b in spans): continue
        out.append((m.start(2),m.end(2),m.group(2)))
    return out

def main():
    pack=load_pack(); metas=load_extra('meta.md'); runtime=load_extra('runtime.md')
    soup=BeautifulSoup(HTML.read_text(encoding='utf-8'),'html.parser')
    seen=set()
    for el in soup.find_all(attrs={'data-t':True}):
        k=el['data-t']
        assert k in pack, f'页面锚点 {k} 不在文本包里'
        tag,t=pack[k]; seen.add(k)
        parts=t.split(SPLIT)
        ns=[c for c in el.children if isinstance(c,NavigableString) and str(c).strip()]
        assert len(ns)==len(parts), f'{k} 分段数不符: 页面 {len(ns)} / 文本包 {len(parts)}'
        for node,new in zip(ns,parts): node.replace_with(NavigableString(new))
    assert not (set(pack)-seen), '文本包里有页面没有的 key'
    # 标题
    mf=json.loads((TEXT/'manifest.json').read_text(encoding='utf-8'))
    titles={m['id']:m['title'] for m in mf['pages']}
    for a in soup.find_all('article'):
        pid=a.get('data-page')
        if pid in titles: a['data-title']=titles[pid]
    # meta 描述
    for k,loc,t in metas:
        attr,val=loc.split('=',1)
        m=soup.find('meta',attrs={attr:val})
        assert m is not None, f'{k} 找不到 {loc}'
        m['content']=t
    # 响应式表格列名派生：td[data-l] = 对应表头文本
    for tb in soup.find_all('table'):
        heads=[th.get_text(strip=True) for th in tb.find_all('th')]
        for tr in tb.find_all('tr'):
            tds=tr.find_all('td')
            if not tds: continue
            for i,td in enumerate(tds):
                if td.get('data-l') is not None and i<len(heads): td['data-l']=heads[i]
    html=str(soup)
    # script 内字面量：按出现顺序替换（从后往前，避免偏移）
    blocks=list(re.finditer(r'(<script\b[^>]*>)(.*?)(</script>)',html,re.S))
    flat=[]
    for bi,b in enumerate(blocks):
        for st,en,t in js_strings(b.group(2)): flat.append((bi,st,en,t))
    assert len(flat)==len(runtime), f'脚本字面量数不符: 页面 {len(flat)} / 文本包 {len(runtime)}'
    # 用序号直接对齐，从后往前替换以免偏移
    for idx in range(len(flat)-1,-1,-1):
        bi,st,en,old=flat[idx]
        k,loc,t=runtime[idx]
        assert loc==f'block {bi}', f'{k} 块号不符: {loc} vs block {bi}'
        b=blocks[bi]
        abs_s=b.start(2)+st; abs_e=b.start(2)+en
        html=html[:abs_s]+t+html[abs_e:]
    HTML.write_text(html,encoding='utf-8')
    print(f'synced {len(seen)} 文本节点 / {len(titles)} 标题 / {len(metas)} 元描述 / '
          f'{len(runtime)} 脚本提示 / 表格列名派生 -> index.html')

if __name__=='__main__': main()

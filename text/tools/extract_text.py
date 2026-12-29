# -*- coding: utf-8 -*-
"""从 index.html 抽取全部直接文本节点，生成独立文本包 text/。

只在首次建立文本包或页面结构变动后运行；之后 text/ 是单一来源，
由 sync_text.py 反向同步页面，check_text.py 负责防脱节校验。

格式：text/pages/*.md 与 text/ui.md 每行一条
    key <TAB> tag.class <TAB> 文本
文本中若夹着内联链接，用 ⏎ 分段（对应元素内多个直接文本片段），
同步时按段回填，不破坏 <a> 等子标签。
"""
from __future__ import annotations
from bs4 import BeautifulSoup, NavigableString, Tag
from pathlib import Path
import json, re

ROOT = Path(__file__).resolve().parents[2]
HTML = ROOT / 'index.html'
TEXT = ROOT / 'text'
SPLIT = '⏎'          # 直接文本片段分隔符（中间夹着内联标签）
SKIP = {'script','style','svg','canvas','select','option','use','symbol','path'}

soup = BeautifulSoup(HTML.read_text(encoding='utf-8'), 'html.parser')
def parts(el: Tag):
    return [re.sub(r'\s+',' ',str(c)).strip()
            for c in el.children
            if isinstance(c,NavigableString) and str(c).strip()]
def blocked(el: Tag):
    p = el
    while p is not None:
        if getattr(p,'name',None) in SKIP: return True
        p = p.parent
    return False

arts = soup.find_all('article')
print('articles:', len(arts))
manifest = []
for ai, a in enumerate(arts, 1):
    pid = a.get('data-page') or f'p{ai:02d}'
    num = a.get('data-num') or f'{ai:02d}'
    title = a.get('data-title') or ''
    k = a.select_one('.page-kicker')
    kicker = (parts(k) or [''])[0] if k else ''
    nodes=[]
    for el in a.find_all(True):
        if blocked(el): continue
        ps = parts(el)
        if not ps: continue
        key = f'p{ai:02d}.{len(nodes)+1:03d}'
        el['data-t'] = key
        cls='.'.join(el.get('class') or [])
        nodes.append((key, el.name+('.'+cls if cls else ''), SPLIT.join(ps)))
    manifest.append({'num':num,'id':pid,'kicker':kicker,'title':title,
                     'keys':[n[0] for n in nodes],'count':len(nodes)})
    lines=[f'# {num} · {title}','',
           f'> 页 id: {pid} ｜ 眉标: {kicker} ｜ 文本节点: {len(nodes)} 条',
           '> 按 data-t 锚点对应 index.html；改这里，跑 text/tools/sync_text.py 同步回页面。',
           f'> 文本里的 {SPLIT} 表示中间夹着内联链接，保留该符号。','']
    lines += [f'{k}\t{tag}\t{t}' for k,tag,t in nodes]
    (TEXT/'pages'/f'{num}-{pid}.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

ui=[]
for el in soup.find_all(True):
    if blocked(el) or el.find_parent('article') is not None: continue
    ps=parts(el)
    if not ps: continue
    key=f'ui.{len(ui)+1:03d}'
    el['data-t']=key
    cls='.'.join(el.get('class') or [])
    ui.append((key, el.name+('.'+cls if cls else ''), SPLIT.join(ps)))
lines=['# 全站 UI 文案','',
       '> 不在 33 页之内的可见文本：导航、面板、按钮、提示、页脚等。',
       f'> 同样按 data-t 锚点同步；{SPLIT} 表示中间夹着内联标签；aria-label 不在此包内。','']
lines += [f'{k}\t{tag}\t{t}' for k,tag,t in ui]
(TEXT/'ui.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
(TEXT/'manifest.json').write_text(
    json.dumps({'pages':manifest,'ui_count':len(ui)},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
HTML.write_text(str(soup),encoding='utf-8')
print('page nodes:',sum(m['count'] for m in manifest),'| ui nodes:',len(ui))

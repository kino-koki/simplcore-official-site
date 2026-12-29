# 文本包

本站**唯一文案来源**。33 个路由页的全部可见文字，加上导航、面板、按钮、提示、页脚等全站 UI 文案，都放在这里；`index.html` 不再承担文案维护，只保留带 `data-t` 锚点的结构。

以前文案写在页面里、本地另存一份稿子，两份很容易各改各的。现在文本独立成包，并由 `tools/check_text.py` 逐条比对页面与文本包，任何一处脱节都会直接报错。

## 目录

```
text/
├── README.md         本说明
├── 改写记录.md       去 AI 味改写的逐条对照（含两轮）
├── AI味特征清单.md   网络公开清单 → 中文映射 → 本站判定与白名单
├── manifest.json     33 页的页序、id、眉标、标题与 key 清单
├── pages/
│   ├── 01-home.md    … 33 页各一份，按页序命名
│   └── …
├── ui.md            不在 33 页之内的全站 UI 文案
├── meta.md          <meta> 中文描述（检索与分享卡用）
├── runtime.md       脚本内可见提示：翻页条、复制反馈、播报语、3D 控件、降级说明
└── tools/
    ├── extract_text.py  首次建包 / 页面结构变动时，从 index.html 反抽文本
    ├── sync_text.py     把文本包同步回 index.html
    ├── check_text.py    校验页面与文本包逐条一致（防脱节）
    ├── numeric_guard.py 守住数字、单位与技术术语不被改走
    └── deai_check.py    扫描导览腔与营销词（去 AI 味守护）
```

## 格式

`pages/*.md`、`ui.md`、`meta.md`、`runtime.md` 的数据行都是 TAB 分隔三列：

```
key <TAB> tag.class <TAB> 文本
```

- `key`：`pNN.MMM`（第 NN 页第 MMM 条）或 `ui.MMM`，对应 `index.html` 里元素的 `data-t` 属性
- 第二列是元素名加 class，用来校验锚点没落错位置
- 文本里的 `⏎` 表示这一句中间夹着内联链接（如 `<a>`），同步时按段回填，不破坏子标签；**不要删这个符号**
- 以 `#` 或 `>` 开头的行是标题与注释，不参与同步
- `meta.md` 第二列是定位（`name=description` 之类），`runtime.md` 第二列是 script 块号；两者按出现顺序对应页面
- 响应式表格的 `td[data-l]` 列名不单列条目：由同一张表的表头文本派生，改表头即同步，避免窄屏显示旧列名
- `aria-label` 一类无障碍属性不在包内：它们不是文案，改了会动到可访问性语义

## 改文案

```
python3 text/tools/sync_text.py     # 文本包 → index.html
python3 text/tools/check_text.py    # 逐条比对，不一致就报错
python3 text/tools/deai_check.py    # 导览腔 / 营销词守护
python3 text/tools/numeric_guard.py # 数字与术语基线守护
```

四条都过了再提交 `index.html`。`sync_text.py` 只改 `[data-t]` 元素的直接文本、`article[data-title]`、`<meta>` 描述、脚本里的中文字符串字面量与表格列名派生，不动样式、脚本逻辑、结构与路由。

标题同步：改 `pages/*.md` 里的 `h1` 行后，还要改 `manifest.json` 对应页的 `title`，`sync_text.py` 会把它写回 `article[data-title]`；`ui.md` 里的面板短名是独立简写，不必跟着改。

## 为什么发布页仍然自包含

`index.html` 是零外部依赖的单文件，双击即可离线打开，无脚本时 33 页按顺序展开。因此文案是**构建期**由文本包同步进页面的，不做运行时 `fetch`：否则 `file://` 下会被 CORS 挡住，无脚本降级也会白屏。文本独立与离线自包含在这套流程里并不冲突——文本包是唯一来源，页面只是它的发布形态。

## 去 AI 味口径

`改写记录.md` 记了这次全篇清理的逐条对照：去掉「这一页／这一站／讲清／怎么读／通俗归纳」这类自指导览腔，平化口号式对仗标题，收敛评价词。数字、术语、口径、链接、反例与边界声明一律原样保留——去 AI 味不是删证据。

`tools/deai_check.py` 是长期守护，分三层：禁用词与姿势正则硬命中即报错、限用语走密度上限、白名单写进代码注释。依据与逐项判定见 `AI味特征清单.md`（汇总 Wikipedia *Signs of AI writing*、中文去 AI 腔备忘、LLM anti-patterns 等公开清单）。技术口径词（`原生`、`纯度`、`严格`、`一律`、`始终`、`优雅排空`、`核心`、`引擎`、`稳健`）与边界辨析句（`不等于`、`不代表`、`不构成`）不禁用，它们是本站的证据纪律术语；也不做句长方差刷分、不加口语情绪、不为检测分改标点。

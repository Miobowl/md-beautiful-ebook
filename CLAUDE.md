# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

Markdown to eBook：一个本地 GUI 工具，将多篇 Markdown 文件（支持 Obsidian 语法）合并处理成 PDF 或 EPUB 电子书。目标是在 11 英寸 iPad Pro 上竖屏阅读。

## 常用命令

```bash
# 安装依赖
pip install -r requirements.txt

# 安装 Playwright 浏览器（PDF 生成需要）
playwright install chromium

# 运行应用
python src/main.py

# 运行测试
pytest tests/ -v

# 运行单个测试文件
pytest tests/test_markdown_parser.py -v

# 运行特定测试类
pytest tests/test_obsidian_parser.py::TestHighlight -v

# 打包为可执行文件（Windows）
pyinstaller markdown_to_ebook.spec
# 输出到 dist/Markdown to eBook/
```

## 架构

```
┌─────────────────────────────────────────────────────┐
│   src/gui/main_window.py (MainWindow + DropZone)   │
│   src/gui/file_list.py (FileListWidget - 拖拽排序)  │
└─────────────────────┬───────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────────┐
│        src/processor.py (DocumentProcessor)         │
│        整合解析、渲染、导出的核心协调器                 │
└─────────────────────┬───────────────────────────────┘
                      ↓
├── parser/obsidian.py   # Obsidian 语法预处理 + markdown-it-py
├── renderer/html.py     # HTML 渲染 + styles/flexoki.css
└── exporter/
    ├── pdf.py           # Playwright async 导出
    └── epub.py          # ebooklib 打包
```

**核心数据流：**
1. `MainWindow` 通过 `DropZone` 接收文件，`FileListWidget` 管理排序
2. 点击生成时启动 `GenerateWorker`（QThread 后台线程）
3. `DocumentProcessor.process_files()` 遍历文件，调用 `ObsidianParser.parse_with_metadata()`
4. 解析结果传入 `HTMLRenderer.render()` 生成完整 HTML
5. `PDFExporter` 使用 Playwright Chromium 渲染 HTML 为 PDF
6. `EPUBExporter` 使用 ebooklib 将章节打包为 EPUB

## 关键实现细节

### Obsidian 语法预处理顺序
`ObsidianParser.parse()` 按此顺序处理：callouts → highlights → wikilinks → markdown-it 渲染

### PDF 导出的线程兼容
`PDFExporter.export()` 创建新的 event loop 以兼容 PyQt6 的 QThread：
```python
loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)
```

### 打包后 Playwright 路径处理
`pdf.py` 中 `_setup_playwright_browsers()` 检测 PyInstaller 环境并设置 `PLAYWRIGHT_BROWSERS_PATH`

## 技术栈

- **GUI:** PyQt6（MainWindow、FileListWidget 支持拖拽排序）
- **MD 解析:** markdown-it-py + 正则预处理 Obsidian 语法
- **PDF 生成:** Playwright async_api（Chromium headless）
- **EPUB 生成:** ebooklib
- **Frontmatter:** PyYAML
- **测试:** pytest, pytest-qt

## Obsidian 语法支持

| 语法 | 示例 | 处理方式 |
|------|------|----------|
| 高亮 | `==text==` | 转为 `<mark>` 标签 |
| Wikilinks | `[[笔记名]]` | 转为纯文本 |
| 带别名链接 | `[[笔记名\|显示文本]]` | 使用别名文本 |
| Callouts | `> [!note] 标题` | 转为 `<div class="callout callout-{type}">` |
| Frontmatter | `---\ntitle: ...\n---` | `yaml.safe_load()` 提取元数据 |

## 排版规范

- 页面尺寸：6.0" × 8.5"（适配 iPad Pro 竖屏）
- 边距：上下 0.3-0.4"，左右 0.4"（见 `PDFExporter.default_margin`）
- 正文字体：14pt，行距 1.7
- 配色方案：Flexoki（`--bg-primary: #FFFCF0`）

## 实现计划

详细实现计划见 `docs/plans/2026-01-16-markdown-to-ebook.md`，包含 13 个 Task 的逐步指导。

## 交互规范

- 和用户的对话语言使用简体中文，术语使用原始语言
- 如果发现当前方法做不到，可以上网检索包括 GitHub 在内的资料学习代码，或者自己构建工具操作

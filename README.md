# Markdown to eBook

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![GitHub stars](https://img.shields.io/github/stars/Miobowl/md-beautiful-ebook.svg)](https://github.com/Miobowl/md-beautiful-ebook/stargazers)
[![GitHub last commit](https://img.shields.io/github/last-commit/Miobowl/md-beautiful-ebook.svg)](https://github.com/Miobowl/md-beautiful-ebook/commits/master)

一个本地 GUI 工具，将多篇 Markdown 文件（支持 Obsidian 语法）合并处理成 PDF 或 EPUB 电子书。

专为 **11 英寸 iPad Pro 竖屏阅读**优化排版。

## 功能特性

- **拖拽导入** - 直接拖拽 Markdown 文件到窗口
- **自由排序** - 拖拽调整文件顺序，决定章节排列
- **Obsidian 语法支持** - 高亮、Wikilinks、Callouts、Frontmatter
- **双格式导出** - 支持 PDF 和 EPUB 两种格式
- **精美排版** - 使用 Flexoki 配色方案，优化的字体和行距

## 安装

### 环境要求

- Python 3.10+
- Windows / macOS / Linux

### 安装步骤

```bash
# 克隆仓库
git clone https://github.com/Miobowl/md-beautiful-ebook.git
cd md-beautiful-ebook

# 安装依赖
pip install -r requirements.txt

# 安装 Playwright 浏览器（PDF 生成需要）
playwright install chromium
```

## 使用方法

```bash
python src/main.py
```

1. 启动应用后，将 Markdown 文件拖拽到窗口中
2. 拖拽文件列表中的项目调整顺序
3. 选择输出格式（PDF 或 EPUB）
4. 点击生成按钮，选择保存位置

## Obsidian 语法支持

| 语法 | 示例 | 效果 |
|------|------|------|
| 高亮 | `==重点内容==` | 黄色背景高亮 |
| Wikilinks | `[[笔记名]]` | 转为纯文本 |
| 带别名链接 | `[[笔记名\|显示文本]]` | 显示别名 |
| Callouts | `> [!note] 标题` | 彩色提示框 |
| Frontmatter | `---`<br>`title: 标题`<br>`---` | 提取元数据 |

## 排版规范

- **页面尺寸**: 6.0" × 8.5"（适配 iPad Pro 竖屏）
- **正文字体**: 14pt
- **行距**: 1.7
- **配色**: Flexoki（护眼暖色调）

## 技术栈

| 组件 | 技术 |
|------|------|
| GUI | PyQt6 |
| Markdown 解析 | markdown-it-py |
| PDF 生成 | Playwright (Chromium) |
| EPUB 生成 | ebooklib |
| Frontmatter | PyYAML |

## 开发

```bash
# 运行测试
pytest tests/ -v

# 打包为可执行文件（Windows）
pyinstaller markdown_to_ebook.spec
```

## 项目结构

```
src/
├── main.py              # 应用入口
├── processor.py         # 文档处理协调器
├── gui/
│   ├── main_window.py   # 主窗口 + 拖拽区域
│   └── file_list.py     # 文件列表（支持拖拽排序）
├── parser/
│   ├── markdown.py      # Markdown 解析
│   └── obsidian.py      # Obsidian 语法预处理
├── renderer/
│   ├── html.py          # HTML 渲染
│   └── styles/          # CSS 样式
└── exporter/
    ├── pdf.py           # PDF 导出
    └── epub.py          # EPUB 导出
```

## License

MIT

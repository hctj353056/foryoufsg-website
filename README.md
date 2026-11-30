# 蜉蝣阁 · 词库

> 面向公众的百科式词库，先从基础字符开始。当前版本 **v0.0.3**

## 定位

| 站点 | 地址 | 职责 |
|------|------|------|
| 主站 | <https://foryoufsg.com> | 博客与作品 |
| 词库 | <https://fsg.foryoufsg.com> | 本仓库，词条式知识库 |

两者内容不重复：偏叙事的放主站，偏定义、可被反复引用的放这里。

## 收录范围

只收有公开资料可查证的通用概念，首批主题是基础字符。作者自创、尚无公开来源的概念不进词库。详见词库内的“关于”页。

## 项目结构

```
foryoufsg-website/
├── wiki-src/                 # 词库源码（只改这里）
│   ├── 内容/                 # 词条，文件夹名即分组
│   ├── 数据/                 # 稳定 ID、概念关系、Tokenizer 映射登记簿
│   ├── 素材/
│   │   ├── 样式.css
│   │   └── 检索.js
│   ├── 构建.py               # 静态网站生成器
│   └── 校验数据.py           # 数据校验与静态 JSON 导出
├── knowledge-base/           # 早期博客数据存档，不参与构建
├── _site/                    # 产物（构建生成，不入库）
├── CNAME
└── .github/workflows/        # 自动校验与 Pages 发布
```

## 写一条词条

在 `wiki-src/内容/<分组>/` 下新建 `.md`：

```markdown
---
标题: 模态逻辑
别名: Modal Logic, 必然算子
标签: 逻辑学, 哲学
---

正文里直接写 [[形式系统]]，或 [[形式系统|换个显示名]]。
```

`标题` 是唯一必填项，缺省时取文件名。`别名` 参与检索加权，`标签` 同时作为分类线索。

## 双链与红链

`[[词条名]]` 在构建时解析为相对路径，**改文件夹、改文件名都不会断链**。

指向尚不存在的词条会渲染成红色虚线——它就是待办清单，首页统计里的「待建」数量即来自这里。写在行内代码里的 `[[示例]]` 不计入。

构建同时统计反向链接，显示在词条页底部。

## 机器可读知识接口

词条 Markdown 面向人类阅读；`wiki-src/数据/registry.json` 是带稳定 ID 的结构化登记簿。两者分工不同：

- Entry ID 标识文档条目；
- Concept ID 标识概念身份；
- Expression ID 标识具体语言/符号表达；
- Tokenizer Profile 标识某个特定版本的分词器；
- Token Mapping 记录精确输入文本在该 Tokenizer 下的 Token ID 序列及往返验证。

**Token ID 不跨 Tokenizer 通用。**同一个词可能切成一个或多个 Token；上下文也可能改变切分。当前登记簿不猜测任何模型的 Token ID，等取得可复核的实测结果再登记。

部署后静态 JSON 位于 `https://fsg.foryoufsg.com/data/v1/`，入口为：

- `manifest.json`：版本和文件清单
- `registry.json`：完整数据
- `entries.json`、`concepts.json`、`expressions.json`、`relations.json`
- `tokenizers.json`、`token-mappings.json`
- `schema.json`：JSON Schema

这是一组静态 GET 资源，不是在线写入 API。数据修改仍通过 Git 提交，校验后由 Pages 发布。

详细规则见 [[跨模型语义互操作与 Token 映射规范]]。

## 构建

```bash
python3 wiki-src/构建.py
python3 wiki-src/校验数据.py --check
python3 wiki-src/校验数据.py --export
```

产物写入 `_site/`（已在 `.gitignore` 中）。**只改 `wiki-src/`，不要手改 `_site/`**，每次构建都会清空重建。

## 部署

推送 `main` 即自动部署：

```
push → 构建网站 → 校验并导出 JSON → upload _site → deploy
```

⚠️ 仓库的 Pages 构建来源必须是 **GitHub Actions**（`build_type: workflow`），不能是「从分支部署」——否则 `_site/` 不在 git 里，页面会是 404。

## 版本

网站版本号在 `wiki-src/构建.py` 顶部，当前为 `0.0.3`。构建时注入每个页面的 meta、顶栏徽章和页脚。数据登记簿版本独立记录在 `registry.json` 的 `dataset_version` 与 `schema_version` 中。

## 检索规则

| 输入 | 行为 |
|------|------|
| `形式` | 子串匹配，加权排序：标题 > 别名 > 标签 > 摘要 > 正文 |
| `形式 系统` | 空格分词，AND 语义 |
| `/证明.*验证/` | 正则模式，非法表达式会被捕获并提示 |

索引内嵌在首页，因此 `file://` 直接打开也能检索，不需要起服务器。

## 技术栈

- Python 3 标准库（构建器与数据校验，零第三方依赖）
- 原生 JavaScript（检索，无框架）
- JSON + JSON Schema（机器可读知识登记簿）
- GitHub Actions / GitHub Pages（校验、构建与静态托管）

## 许可证

- 代码和配置（`wiki-src/*.py`、`wiki-src/素材/`、`.github/` 等）：MIT，见 [LICENSE](LICENSE)。
- 词条正文和机器可读数据（`wiki-src/内容/`、`wiki-src/数据/`，以及站点上的 `data/v1/`）：CC BY-SA 4.0，见 [LICENSE-CONTENT.md](LICENSE-CONTENT.md)。
- 不在上述许可范围内：`knowledge-base/` 和 `图片/`，保留所有权利。

***

蜉蝣子 ♡

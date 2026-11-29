# 蜉蝣阁 · 词库

> 概念、项目与研究的条目化沉淀。当前网站版本 v0.0.3

## 定位

| 站点 | 地址 | 职责 |
|------|------|------|
| 主站 | <https://foryoufsg.com> | 博客与作品 |
| 词库 | <https://fsg.foryoufsg.com> | 本仓库，词条式知识库 |

两者内容不重复：偏叙事的放主站，偏定义、可被反复引用的放这里。

## 项目结构

- wiki-src/内容/：词条 Markdown 源文件
- wiki-src/数据/：稳定 ID、概念关系、Tokenizer 映射登记簿及 JSON Schema
- wiki-src/构建.py：静态网站生成器
- wiki-src/校验数据.py：数据校验与静态 JSON 导出
- _site/：构建产物，不入库
- .github/workflows/：自动校验与 Pages 发布

## 写一条词条

在 wiki-src/内容/ 下新建 Markdown 文件，使用现有 front matter：

    ---
    标题: 模态逻辑
    别名: Modal Logic, 必然算子
    标签: 逻辑学, 哲学
    ---

正文里直接写 [[形式系统]]，或 [[形式系统|换个显示名]]。

标题是唯一必填项，缺省时取文件名。别名参与检索加权，标签同时作为分类线索。

## 双链与红链

[[词条名]] 在构建时解析为相对路径，改文件夹、改文件名都不会断链。

指向尚不存在的词条会渲染成红色虚线——它就是待办清单，首页统计里的「待建」数量即来自这里。写在行内代码里的双链示例不计入。

构建同时统计反向链接，显示在词条页底部。

## 机器可读知识接口

词条 Markdown 面向人类阅读；wiki-src/数据/registry.json 是带稳定 ID 的结构化登记簿。两者分工不同：

- Entry ID 标识文档条目；
- Concept ID 标识概念身份；
- Expression ID 标识具体语言/符号表达；
- Tokenizer Profile 标识某个特定版本的分词器；
- Token Mapping 记录精确输入文本在该 Tokenizer 下的 Token ID 序列及往返验证。

**Token ID 不跨 Tokenizer 通用。**同一个词可能切成一个或多个 Token；上下文也可能改变切分。当前登记簿不猜测任何模型的 Token ID，等取得可复核的实测结果再登记。

部署后静态 JSON 位于 https://fsg.foryoufsg.com/data/v1/，入口为：

- manifest.json：版本和文件清单
- registry.json：完整数据
- entries.json、concepts.json、expressions.json、relations.json
- tokenizers.json、token-mappings.json
- schema.json：JSON Schema

这是一组静态 GET 资源，不是在线写入 API。数据修改仍通过 Git 提交，校验后由 Pages 发布。

详细规则见《跨模型语义互操作与 Token 映射规范》。

## 构建

在仓库根目录执行：

    python3 wiki-src/构建.py
    python3 wiki-src/校验数据.py --check
    python3 wiki-src/校验数据.py --export

产物写入 _site/（已在 .gitignore 中）。只改 wiki-src/，不要手改 _site/。

## 部署

推送 main 即自动部署：

    push → 构建网站 → 校验并导出 JSON → upload _site → deploy

Pages 构建来源必须是 GitHub Actions（build_type: workflow）。

## 版本

网站版本号在 wiki-src/构建.py 顶部；数据登记簿版本独立记录在 registry.json 的 dataset_version 与 schema_version 中。

## 技术栈

- Python 3 标准库
- 原生 JavaScript
- JSON + JSON Schema
- GitHub Actions / GitHub Pages

## 许可证

个人网站不开源

***

蜉蝣子 ♡

---
标题: 跨模型语义互操作与 Token 映射规范
别名: 机器可读词库规范, Tokenizer 映射规范
标签: 规范, 数据结构, 大模型, Tokenizer, 语义互操作
摘要: 定义共享概念身份、语言表达与模型专属 Tokenizer 编码之间的分层关系，以及静态 JSON 接口。
---

# 目的

让人类、不同语言系统和不同大模型能够引用同一套可追溯的知识记录。该协议把语义身份与模型内部编码分离，避免把某个模型的 Token ID 当成跨模型通用标识。

# 一、三层身份

1. **知识条目（Entry）**：仓库中的文档记录，负责定义、来源、讨论和版本历史。路径可变，稳定 ID 不变。
2. **概念（Concept）**：知识体系中被定义、分类或用于推理的语义对象。概念 ID 不依赖语言、文件名或模型。
3. **表达（Expression）**：某种语言或符号系统中的具体表达形式。一个概念可关联多种表达；一种表达也可能关联多个义项或概念，必须通过有范围的关系区分。

Token 是独立的机器编码层，不与前三者合并。

# 二、Tokenizer 身份

Token ID 仅在特定 Tokenizer 词表及其版本中有意义。协议中的 Tokenizer Profile 至少记录：

- 稳定的 profile ID；
- 提供方、Tokenizer 名称与版本；
- 可选的实现库及其版本；
- 可选的词表指纹（vocabulary fingerprint）；
- 已知兼容的模型标识及参考来源；
- 验证状态。

模型名称和 Tokenizer 名称不能互相替代。同一 Tokenizer 可能服务多个模型；同一模型系列也可能在版本演进中更换 Tokenizer。

# 三、Token 映射记录

映射不是“一个词等于一个 Token”，而是一个**精确输入文本在某个 Tokenizer Profile 下产生的 Token 序列**，并可将其中的字符区间关联到表达条目。

必须记录：

- tokenizer_profile_id：编码器身份；
- expression_id：关联的表达；
- input_text：实际送入 Tokenizer 的完整原文，保留空格与上下文；
- normalized_text 与规范化方式；
- matched_surface 和 target_span：表达在规范化文本中的 Unicode 码点区间；
- token_ids：按顺序排列的 Token ID；
- 可选的 Token 可读片段及其字符区间；
- 解码结果、往返验证状态和证据。

上下文可能改变切分。不能仅凭孤立词语的 Token 序列推断它在句子中的 Token 序列。若 Tokenizer 无法提供 Token 到字符的对齐区间，应明确留空，不得伪造。

# 四、编码与反向解码

编码路径：

原始文本 → 记录规范化规则 → 选定 Tokenizer Profile → Token ID 序列 → 记录输入与验证信息。

反向解码路径：

Token ID 序列 + 完全匹配的 Tokenizer Profile/词表版本 → 解码文本 → 与原始或规范化文本比较 → 再通过表达和语境关系查找概念。

反向解码不能只凭 Token ID 完成：缺少正确的 Tokenizer 版本时，ID 没有可移植的解释。解码文本也不自动等于概念理解。

# 五、验证状态

- candidate：候选映射，尚未验证。
- unverified：已有记录，但没有完整往返验证。
- verified：有明确的 Tokenizer 版本与可复核证据，且解码结果符合声明的往返规则。
- deprecated：旧版本或已不再推荐使用。

不得为未实际运行过的模型填写猜测 Token ID。当前种子库不预填任何模型 Token ID 或 Tokenizer Profile；先建立结构，待取得可复核的 Tokenizer 实测结果后再登记。

# 六、静态数据接口

构建后发布于站点的 /data/v1/：

| 路径 | 内容 |
|---|---|
| manifest.json | 版本、数量、文件清单 |
| registry.json | 完整登记簿 |
| entries.json | 文档条目 |
| concepts.json | 概念记录 |
| expressions.json | 语言/符号表达 |
| relations.json | 有类型、有范围的关系 |
| tokenizers.json | Tokenizer Profile |
| token-mappings.json | Token 序列映射 |
| schema.json | JSON Schema |

当前站点为静态托管。上述 JSON 文件可由浏览器、Agent 或其他服务通过 HTTP GET 读取；更新通过 Git 提交与 Pages 构建发布，不提供匿名在线写入接口。

# 七、稳定性原则

- Entry ID、Concept ID、Expression ID、Tokenizer Profile ID 分属不同命名空间。
- ID 不由标题、路径、Token ID 或数组顺序推导。
- 不因翻译关系就合并概念；不因词形相同就合并义项。
- Tokenizer 升级时新增或更新 Profile 版本及映射，不覆盖旧映射的历史证据。
- 数据源、静态导出和网页展示分离；静态 JSON 是机器读取接口，不是唯一的编辑入口。

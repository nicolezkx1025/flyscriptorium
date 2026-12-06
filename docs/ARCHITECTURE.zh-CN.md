> Public documentation preview / 公开文档预览：工程源码与创意原文尚未导入；历史状态与测试保留原日期。

[English](ARCHITECTURE.md) | [简体中文](ARCHITECTURE.zh-CN.md) · [功能索引 / Docs index](INDEX.zh-CN.md)

# 系统架构

运行链路为：data/stats统计 → fly.network替代网络 → fly.sim LIF与脉冲 → fly.decide竞争和低维状态 → fly.story人写分支图 → fly.book与CLI成书/事件 → render渲染。service只读取既有产物，不重跑神经仿真。

network负责契约、构建和存储；sim负责积分与记录；encode负责确定性128维哈希；decide负责候选群体、竞争、读出与更新；story负责加载和遍历；book负责文本和事件；cli负责命令编排与输出。渲染按选用模块需要Pillow/FFmpeg；service为本地产物适配。

网络不是FlyWire真实邻接矩阵，使用统计量和项目假设并追加人工决策边。文本不是语义表示，句子和分支由人创作。

技术债包括：决策规模/权重为模块常量，配置部分嵌入CLI，构建规模须容纳群体，当前仅支持二/三候选，API不产生新神经决策。这些是后续重构机会而非已实现能力。

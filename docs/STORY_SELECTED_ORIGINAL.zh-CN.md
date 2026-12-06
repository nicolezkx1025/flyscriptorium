[English](STORY_SHOWCASE.md) | [简体中文](STORY_SHOWCASE.zh-CN.md)

# 在阈值之前 · 原始所选文字（归档）

> 这是AI预先写好的候选段落，经原工程139,255单元统计替代网络的一次真实仿真选出路径；不是神经元生成句子，不是真实果蝇连接组或生物记录。叙述者和场景是文学创作，机制说明依据代码，不代表测得单个神经元的主观体验。英文为所选中文的翻译，不是第二次独立仿真。

凌晨两点，记录员把“它想说什么”从实验笔记里划掉，改成“这一次，哪些单元发放了”。窗外还有一盏灯亮着，屏幕里没有夜晚。那里只有初始状态、输入与一步一步推进的时间。

我曾以为信号必须携带一句话。后来我看见输入：一段文字化成排列的电流，意义没有随它进来。那扇被推开的门、门外的风，在这里都只是不同位置上的强弱。谁也没有读到风。我仍能读到它，因为我是站在记录之外的人。这是两种世界第一次相遇的地方，也是它们不能冒充彼此的地方。

光栅上渐渐有了密集的竖痕。我差一点把它们叫作意见，随后删掉了这个词。读出组只是在指定的时间窗里被计数；多一个点就多一票，并不多一分理解。纸面上将留下一个选择，屏幕上留下它的代价：许多发放，许多未发生的发放，以及没有被保存为句子的可能。

最后我保存种子、计数和版本号，再合上界面。重新运行可以让这条路再次出现，换一条噪声流却未必如此。那不是一颗心改变了主意，而是我们终于愿意保留条件。字锤落下，纸张向前挪了一格。故事在人的语言里继续，网络留给它的，是一次有据可查的分岔。

天快亮时，他在成书页脚添了一行小字：句子早已存在；这条路，刚刚发生。

## Recorded selection / 本次选择

| Stage | Counts a/b/c | Selected |
| --- | --- | --- |
| 1 | [7, 343, 2] | b |
| 2 | [2, 1, 427] | c |
| 3 | [0, 10, 80] | c |

[All nine candidates / 全部九段候选](../assets/story/candidates.json) · [Run record / 运行记录](../assets/story/selection.json) · [Selection code / 选择代码](../examples/story_showcase.py)

The network NPZ is not bundled. The stored hash identifies the local generated network used. Independent replay of this exact large run requires the same NPZ, its JSON sidecar, matching code/dependencies and seed 20261126. The public starter can run the candidates with `python -m examples.story_showcase`; that uses a 4096-unit toy and must not be expected to give the large-network result. No multi-seed claim is made. / 本次大网络未打包，仅记录哈希；精确复算须同一网络、sidecar、代码依赖及种子。公开命令默认用4096单元玩具，不能期待复现大网络的选择；没有跨种子鲁棒结论。

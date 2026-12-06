[English](STORY_SHOWCASE.md) | [简体中文](STORY_SHOWCASE.zh-CN.md)

# 在阈值之前

> 中文阅读润色版。依据既有选择路径重新编辑；原始候选与仿真记录保留，未重新计票。

凌晨两点，实验室里只剩他一个人。

屏幕左边是三段文字，右边是一片细密的白点。文字都已经写好，白点还在不断增加。他端起杯子，发现水早就凉了，便又放回桌上，等这一轮计算结束。

三段文字里有一句提到了风。读到那里时，他想起走廊尽头那扇关不严的窗。每到冬天，窗缝都会发出轻轻的哨声。

可进入网络的并不是那阵风，甚至不是“风”这个字。程序已经把文字转换成电流，送到了不同的位置。那些单元不会想起窗户，也不会觉得冷。它们的状态只是随着输入改变：有的更接近发放阈值，有的又退了回去。

右边的白点渐渐密起来。

每一个点，都记着某个单元在某一刻发放过一次。点越来越多，却没有哪个点能单独解释接下来会发生什么。他得等到计数的时间窗结束，才能知道哪一组占了上风。

第一轮的结果出来了：7，343，2。

程序选中了第二段。

他把那段文字读了一遍。它接在前文后面，竟然十分顺畅。他很自然地想：它是不是更喜欢这一段？

手刚碰到键盘，他又停住了。

“喜欢”是他读完之后的感受。网络并没有读懂这段话。它只是按照设定的连接和权重，在这一次输入与噪声作用下，给出了这样的计数。换些条件，结果也许就会不同。

他没有把刚才那个念头写进结果栏，只在笔记旁边画了一个小小的问号。

后面两轮也陆续结束。他保存了种子、计数和程序版本，随后打开那几段没有被选中的文字。它们还在原处，每一段都能通向别的情节。只是这一回，纸上不会出现它们。

打字机开始工作了。

字锤抬起，落下，纸张往前挪动。那些在屏幕上难以辨认的白点，经过程序的映射，终于影响了一个他可以读懂的东西：这一页接下来写什么。

他把台灯调暗了一些，重新读了一遍刚印出的开头。

走廊里传来一声轻响。那扇窗又被风推开了。

<details>
<summary>文字来源与实验边界</summary>

这是一版由AI重新编辑的中文阅读稿，依据原有 b → c → c 选择路径展开，调整了人称、场景、措辞与段落，未把新文字重新输入网络。它不是原始候选的逐字呈现，也不新增实验结果。

人物、场景和动作属于文学创作；实际仿真计票保留在文末。网络来自果蝇公开统计启发的仿真工程，不是真实果蝇脑或活体实验。神经动力学选择路径，语言由AI撰写和润色，文中的心理活动属于人类角色。

[原始所选文字](STORY_SELECTED_ORIGINAL.zh-CN.md)保留供对照。英文页目前保留原始所选段落的翻译，与这版中文不是逐句对应。

</details>

## Recorded selection / 本次选择

| Stage | Counts a/b/c | Selected |
| --- | --- | --- |
| 1 | [7, 343, 2] | b |
| 2 | [2, 1, 427] | c |
| 3 | [0, 10, 80] | c |

[All nine candidates / 全部九段候选](../assets/story/candidates.json) · [Run record / 运行记录](../assets/story/selection.json) · [Selection code / 选择代码](../examples/story_showcase.py)

The network NPZ is not bundled. The stored hash identifies the local generated network used. Independent replay of this exact large run requires the same NPZ, its JSON sidecar, matching code/dependencies and seed 20261126. The public starter can run the candidates with `python -m examples.story_showcase`; that uses a 4096-unit toy and must not be expected to give the large-network result. No multi-seed claim is made. / 本次大网络未打包，仅记录哈希；精确复算须同一网络、sidecar、代码依赖及种子。公开命令默认用4096单元玩具，不能期待复现大网络的选择；没有跨种子鲁棒结论。

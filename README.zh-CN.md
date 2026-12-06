[English](README.md) | [简体中文](README.zh-CN.md)

# 乘风书阁 · 微光成书

> 一间飞翔的缮写室。 / A flying scriptorium.

![AI-driven development](assets/ai-driven.svg)

**AI驱动开发的神经动力学与机械叙事项目。先运行一个小实验，再决定改哪里。**

![现有打字机渲染器的合成演示](assets/demo/typewriter.gif)

上图使用现有机械渲染器，输入是本轮新建的合成样例，不含原小说。图中神经活动来自下面的小网络仿真，不是生物记录；GIF为采样加速预览。

## 来，一起把微光变成下一页

> **带着好奇心进来，带着一个能被别人复现的小发现离开。**
> 你可以给脉冲换一种画法，检验一次选择到底偏向了谁，让一台机械打字机更像你想象中的缮写室。会写代码、读论文、画图或讲故事，都有位置。
> 不必先认同模型，也不必先成为专家：挑一个小问题，跑一次实验，把意外、失败和漂亮的结果一起带回来。我们欢迎严谨的反驳，也欢迎有证据的想象。

## 试读一章：在阈值之前

**阅读前说明：文字由AI预先写作，路径由原工程的统计替代脉冲网络实际选出；不是“果蝇神经元自行写作”。这是文学展示，不是神经元意识或生物行为的实验报告。**

凌晨两点，记录员把“它想说什么”从实验笔记里划掉，改成“这一次，哪些单元发放了”。窗外还有一盏灯亮着，屏幕里没有夜晚。那里只有初始状态、输入与一步一步推进的时间。

我曾以为信号必须携带一句话。后来我看见输入：一段文字化成排列的电流，意义没有随它进来。那扇被推开的门、门外的风，在这里都只是不同位置上的强弱。谁也没有读到风。我仍能读到它，因为我是站在记录之外的人。这是两种世界第一次相遇的地方，也是它们不能冒充彼此的地方。

光栅上渐渐有了密集的竖痕。我差一点把它们叫作意见，随后删掉了这个词。读出组只是在指定的时间窗里被计数；多一个点就多一票，并不多一分理解。纸面上将留下一个选择，屏幕上留下它的代价：许多发放，许多未发生的发放，以及没有被保存为句子的可能。

最后我保存种子、计数和版本号，再合上界面。重新运行可以让这条路再次出现，换一条噪声流却未必如此。那不是一颗心改变了主意，而是我们终于愿意保留条件。字锤落下，纸张向前挪了一格。故事在人的语言里继续，网络留给它的，是一次有据可查的分岔。

天快亮时，他在成书页脚添了一行小字：句子早已存在；这条路，刚刚发生。

![Recorded branch counts](assets/story/selection.png)

[检查候选、计票与复算边界](docs/STORY_SHOWCASE.zh-CN.md)

## 五分钟跑起来

```bash
git clone https://github.com/nicolezkx1025/flyscriptorium.git
cd flyscriptorium
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -e ".[dev,render]"
python -m examples.quickstart --render
python -m pytest -q
```

只需要NumPy/Pillow，无需下载果蝇数据、原小说、模型权重或FFmpeg。默认4096个合成单元、16384条随机背景边，真实调用fly.decide中的竞争引擎并追加33408条结构边；不替代原大模型的科研验证。

默认种子7本次得到计票 `[737, 0, 0]`，赢家a。高读出放电率约230Hz说明这是工程玩具，不是已校准的生理模型。相同环境下可重放；不保证跨NumPy版本逐位相同。实际输出与环境见[运行记录](assets/demo/summary.json)，其中源码基准提交与未提交状态已披露，文件哈希标识实际代码。

![真实仿真脉冲](assets/demo/spikes.png)

## 运行后看什么、改什么

| 输出/入口 | 内容 | 你能修改的地方 |
| --- | --- | --- |
| out/demo/summary.json | 赢家、计票、速率、种子、代码哈希 | examples/quickstart.py 中的候选标签、种子、网络参数 |
| out/demo/events.jsonl | 决策转为击键、换行和章节事件 | fly/book.py 的事件时间映射 |
| out/demo/spikes.npz、spikes.png | 此次仿真的脉冲与图 | examples/visualize.py 的坐标和颜色 |
| out/demo/typewriter.gif | 现有渲染器生成的打字动画 | render/typewriter.py 的字体、机构和HUD |

改变种子试试：`python -m examples.quickstart --seed 11 --out out/seed11 --render`。计票变化不是语义理解的证据。

## 今天就能参与

1. **跨平台字体**：检查render/typewriter.py的pick_font，在Linux/macOS上加入用户指定字体入口。验收：无Windows字体仍能渲染，缺字体报可操作提示，不提交字体文件。
2. **候选顺序偏差**：在examples旁新增三候选的6种置换脚本，映射回a/b/c身份，导出逐次计票JSON。验收：包含固定种子、所有置换与身份逆映射，不宣称一次结果证明无偏。
3. **更清晰的脉冲图**：在examples/visualize.py区分S/R/D/H群体，标注神经元索引与毫秒。验收：图例准确，零脉冲可画，图中始终标明合成。

先在Issues发简短方案再开PR；以上是可认领任务说明，尚未伪装成已创建的线上issue。更多见[15项草案](docs/GOOD_FIRST_ISSUES.zh-CN.md)、[贡献指南](CONTRIBUTING.zh-CN.md)、[双语功能索引](docs/INDEX.zh-CN.md)。

## AI贡献、公开范围与许可

本项目按发起人的定义采用AI驱动开发，ChatGPT/Codex实质参与工程与文档。本轮运行代码、合成输入和图表由AI协助创建或整理并实际检查。人类维护者负责目标、策展、验收与公开决策；既有档案的逐段创作来源未全部核验，不能一概声称所有旧文字由人写或由AI写。详见[AI贡献说明](AI_ATTRIBUTION.zh-CN.md)。

已公开核心起始代码、机械渲染器与不含小说的合成演示；原小说、真实第三方数据、大影片、音频及完整艺术版资源仍未上传。旧fly.cli需要完整资源，本仓库会提示改跑quickstart。使用通用LIF仿真不等于真实果蝇连接组或活体实验。

保留原代码[MIT文件](LICENSE)，适用范围见[许可边界](LICENSE_SCOPE.md)。不为未发布小说、第三方数据或所有既有文档新增商用许可。公开内容可被克隆或fork，之后改私有不能撤回别人已经保存的副本。

[让Codex等GitHub代理真实参与](docs/GITHUB_AGENTS.zh-CN.md)

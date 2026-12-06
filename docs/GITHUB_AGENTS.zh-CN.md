[English](GITHUB_AGENTS.md) | [简体中文](GITHUB_AGENTS.zh-CN.md)

# 让真实 GitHub 代理参与

GitHub已经支持Codex等代理。此前“不能让AI身份出现”的说法过于绝对，现更正：实际代理会话可以产生PR、提交及身份记录。但这不等于本次ChatGPT对话自动成为那个账号，也不保证首页Contributors头像栏显示机器人。

操作：在仓库创建范围明确的Issue，写背景、文件、验收命令；在Assignees或Agents选择界面中选择可用的Codex，确认仓库/分支并启动；检查它产生的PR、测试与会话记录，再由维护者决定合并。若界面没有Codex，先核对付费Copilot方案、可用代理、应用安装和仓库策略，不能通过修改提交作者伪装成它。实际入口以你的账号界面为准。

可交给代理的首个任务：给examples/story_showcase.py加入候选输入校验，检查stage非空、候选数量为2或3、key唯一；新增无需大网络的测试；运行pytest。不要改神经权重，不运行大规模实验，不引入原小说或数据，不直接合并main。

这会新建一次GitHub代理任务，可能消耗Copilot额度；本轮只准备说明，没有替你开启付费会话、设置权限或伪造作者。作者/共同作者会出现在实际提交记录；首页贡献者展示还取决于GitHub规则、身份关联和默认分支，不能承诺只加一个标签就并列出现。当前保留AI徽标与贡献披露。

[GitHub agent task guide](https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/kick-off-a-task) · [Agent apps](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/use-agent-apps) · [Codex availability announcement](https://blog.github.com/changelog/2026-02-04-claude-and-codex-are-now-available-in-public-preview-on-github/)

[English](USAGE.md) | [简体中文](USAGE.zh-CN.md)

# Current starter / 当前起始版

Run `python -m pip install -e ".[dev,render]"`, then `python -m examples.quickstart --render` and `python -m pytest -q`. No original novel, biological dataset or FFmpeg is required. / 当前可直接运行合成演示，完整艺术版资源未分发。

See [step-by-step README](../README.zh-CN.md).

## Historical full-artwork workflow / 历史完整工程流程（需要未分发资源）

> Public starter / 公开起始版：已提供核心代码和合成演示，原小说及生物数据未分发；历史测试保留原日期。

[English](USAGE.md) | [简体中文](USAGE.zh-CN.md) · [功能索引 / Docs index](INDEX.zh-CN.md)

# 使用指南

需要源码目录和Python 3.10+；本轮实际验证环境见检查报告，不代表全部平台已验证。在仓库根目录创建环境并安装：

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m pytest -q
python tests/validate_story.py data/story/ch01.json --expect-chapter 1
```

macOS/Linux用 `source .venv/bin/activate` 激活。图校验依次换为ch01至ch06及对应章节号。先跑微型测试，不需要默认大网络。

```bash
python -m fly.cli --seed 20261126 net
python -m fly.cli --seed 20261126 info
python -m fly.cli --seed 20261126 run --chapters 1
python -m fly.cli --seed 20261126 run
```

依次构建、查看、运行单章、运行六章加尾声。全局seed放在子命令前。构建需要CPU、较多工作内存和约96MB网络存储；info没有缓存时也会构建。缓存名固定，变更种子不能保证替换拓扑，请隔离实验并保存元数据。

out/book.json记录决策，out/book/放书稿，out/events.jsonl放机械事件，out/spikes.npz放脉冲。生成物不进Git。wheel尚未包含小说/统计资源，因此使用源码目录。桥接测试额外依赖out/book_whalesong，当前缺导出生成器；完整CLI运行也不足以满足全部桥接测试。Windows清理问题见检查报告。

可选渲染安装 `.[render]`，按render/README.md中实际命令运行，准备合法本地字体及所需FFmpeg；历史video.build不存在。本地服务运行 `python service/server.py --host 127.0.0.1 --port 7719`，读取已生成书稿、事件和决策，不重跑神经网络且没有认证，不能直接当公网API。

导入失败先检查环境和根目录；资源缺失使用源码目录；桥接跳过检查夹具；种子不符检查缓存元数据。反馈最小复现，不上传密钥或大产物。

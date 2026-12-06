[English](USAGE.md) | [简体中文](USAGE.zh-CN.md)

# Current starter / 当前起始版

Run `python -m pip install -e ".[dev,render]"`, then `python -m examples.quickstart --render` and `python -m pytest -q`. No original novel, biological dataset or FFmpeg is required. / 当前可直接运行合成演示，完整艺术版资源未分发。

See [step-by-step README](../README.md).

## Historical full-artwork workflow / 历史完整工程流程（需要未分发资源）

> Public starter / 公开起始版：已提供核心代码和合成演示，原小说及生物数据未分发；历史测试保留原日期。

[English](USAGE.md) | [简体中文](USAGE.zh-CN.md) · [功能索引 / Docs index](INDEX.md)

# Usage guide

From a source checkout, create/activate a virtual environment and run `python -m pip install -e ".[dev]"`. Python 3.10+ is declared; only the recorded environment in the audit was tested. Run `python -m pytest -q` from the root. Tiny tests need no full network. Validate a chapter with `python tests/validate_story.py data/story/ch01.json --expect-chapter 1` (repeat for 1–6).

Build using `python -m fly.cli --seed 20261126 net`; inspect with `python -m fly.cli --seed 20261126 info`; run one chapter with `python -m fly.cli --seed 20261126 run --chapters 1`; omit --chapters for six chapters plus epilogue. Global seed must precede the subcommand. Network construction needs CPU, substantial memory and roughly 96 MB storage. info also builds a missing cache. Cache has a fixed name; isolate experiments and retain metadata instead of assuming a new seed rebuilds topology.

Outputs: out/book.json decisions, out/book/ manuscript, out/events.jsonl mechanical events, out/spikes.npz spikes. These are generated files, excluded from Git. Wheel packaging omits story/statistics resources; use the source checkout. Bridge tests additionally need out/book_whalesong export fixtures; its generator is absent. A complete CLI run alone does not satisfy those tests. See audit for failures and Windows cleanup limitations.

Optional rendering: install `.[render]`, consult render/README.md for existing invocations, supply a licensed local font and FFmpeg as needed. Historical video.build is absent. Local service: `python service/server.py --host 127.0.0.1 --port 7719` consumes existing book/events/decisions; it does not rerun neural dynamics and has no authentication. Never expose it as a public API without separate protection.

For missing imports, verify environment and repository root; for missing resources use a source checkout; for bridge skips inspect required fixtures; for seed mismatch inspect cache metadata. Never upload large outputs or credentials to solve a report. File a minimal bug using the bilingual templates.

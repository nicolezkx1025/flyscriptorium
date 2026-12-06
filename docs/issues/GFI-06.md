> Public starter / 公开起始版：已提供核心代码和合成演示，原小说及生物数据未分发；历史测试保留原日期。

[English](GFI-06.md) | [简体中文](GFI-06.zh-CN.md) · [功能索引 / Docs index](../INDEX.md)

# Test CLI help and argument failures without simulation

**Status:** unpublished draft, unassigned. **Local ID:** GFI-06
**Skills:** argparse · **Estimate:** 2–3h

## Background

fly/cli.py has global seed options and three commands.

## Scope

Test main help, missing command and malformed seed; document seed before subcommand.

## Acceptance criteria

Expected SystemExit/messages captured; no cache/out files or network; valid syntax unchanged.

## Boundaries and handoff

No full-scale experiments, model redesign, license changes or generated-media upload. Include verification commands, observed output and limitations in the PR. Maintainer confirms scope and assignment before work; no other starter issue is a prerequisite.

## Suggested labels

`good first issue`, `help wanted`, `testing`, `cli`

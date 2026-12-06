> Public documentation preview / 公开文档预览：工程源码与创意原文尚未导入；历史状态与测试保留原日期。

[English](GFI-02.md) | [简体中文](GFI-02.zh-CN.md) · [功能索引 / Docs index](../INDEX.md)

# Run all six story DAG validators with one command

**Status:** unpublished draft, unassigned. **Local ID:** GFI-02
**Skills:** Python · **Estimate:** 2–4h

## Background

tests/validate_story.py checks one chapter per call.

## Scope

Add a command checking ch01–06 with expected chapter numbers, reporting every failure and returning nonzero on failure.

## Acceptance criteria

Six current files pass; a temporary malformed graph fails; original story bytes are never rewritten.

## Boundaries and handoff

No full-scale experiments, model redesign, license changes or generated-media upload. Include verification commands, observed output and limitations in the PR. Maintainer confirms scope and assignment before work; no other starter issue is a prerequisite.

## Suggested labels

`good first issue`, `help wanted`, `testing`, `documentation`

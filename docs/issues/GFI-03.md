> Public documentation preview / 公开文档预览：工程源码与创意原文尚未导入；历史状态与测试保留原日期。

[English](GFI-03.md) | [简体中文](GFI-03.zh-CN.md) · [功能索引 / Docs index](../INDEX.md)

# Test event ordering and chapter-boundary invariants

**Status:** unpublished draft, unassigned. **Local ID:** GFI-03
**Skills:** Python · **Estimate:** 3–5h

## Background

fly/book.py builds mechanical events without targeted invariant tests.

## Scope

Use a tiny synthetic result matching the existing builder input; test nondecreasing times, event kinds and chapter transitions.

## Acceptance criteria

No novel excerpts/network/FFmpeg; cover empty text and a line/page boundary; document time units.

## Boundaries and handoff

No full-scale experiments, model redesign, license changes or generated-media upload. Include verification commands, observed output and limitations in the PR. Maintainer confirms scope and assignment before work; no other starter issue is a prerequisite.

## Suggested labels

`good first issue`, `help wanted`, `testing`, `core`

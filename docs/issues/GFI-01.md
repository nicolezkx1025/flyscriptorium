> Public documentation preview / 公开文档预览：工程源码与创意原文尚未导入；历史状态与测试保留原日期。

[English](GFI-01.md) | [简体中文](GFI-01.zh-CN.md) · [功能索引 / Docs index](../INDEX.md)

# Test deterministic hash encoding on edge-case text

**Status:** unpublished draft, unassigned. **Local ID:** GFI-01
**Skills:** Python/NumPy · **Estimate:** 2–4h

## Background

fly/encode.py lacks direct contracts.

## Scope

Test empty, ASCII and Chinese text, repeatability with fixed dimension/salt, finite shape/range and identical-string overlap.

## Acceptance criteria

Runs without a network; fixed inputs reproduce arrays; salt is exercised; identical overlap is near 1 within a stated tolerance; do not assert semantic separation.

## Boundaries and handoff

No full-scale experiments, model redesign, license changes or generated-media upload. Include verification commands, observed output and limitations in the PR. Maintainer confirms scope and assignment before work; no other starter issue is a prerequisite.

## Suggested labels

`good first issue`, `help wanted`, `testing`, `core`

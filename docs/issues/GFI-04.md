> Public documentation preview / 公开文档预览：工程源码与创意原文尚未导入；历史状态与测试保留原日期。

[English](GFI-04.md) | [简体中文](GFI-04.zh-CN.md) · [功能索引 / Docs index](../INDEX.md)

# Cover malformed network persistence input

**Status:** unpublished draft, unassigned. **Local ID:** GFI-04
**Skills:** NumPy/pytest · **Estimate:** 2–4h

## Background

Network.save/load has basic round-trip coverage.

## Scope

Test missing NPZ fields, inconsistent neuron arrays and non-finite weights; characterize existing errors before changes.

## Acceptance criteria

Malformed fixtures fail predictably; valid tiny round trip passes; no pickle-enabled loading or full-size data.

## Boundaries and handoff

No full-scale experiments, model redesign, license changes or generated-media upload. Include verification commands, observed output and limitations in the PR. Maintainer confirms scope and assignment before work; no other starter issue is a prerequisite.

## Suggested labels

`good first issue`, `help wanted`, `testing`, `core`

> Public documentation preview / 公开文档预览：工程源码与创意原文尚未导入；历史状态与测试保留原日期。

[English](GFI-05.md) | [简体中文](GFI-05.zh-CN.md) · [功能索引 / Docs index](../INDEX.md)

# Test builder argument validation before allocation

**Status:** unpublished draft, unassigned. **Local ID:** GFI-05
**Skills:** pytest · **Estimate:** 2–4h

## Background

build checks population minimum, positive edges and within fraction.

## Scope

Cover too-small n, zero/negative edges and invalid within; arrange inputs to reach each check.

## Acceptance criteria

ValueError explains context before large allocation; derive population minimum from config; never build default network.

## Boundaries and handoff

No full-scale experiments, model redesign, license changes or generated-media upload. Include verification commands, observed output and limitations in the PR. Maintainer confirms scope and assignment before work; no other starter issue is a prerequisite.

## Suggested labels

`good first issue`, `help wanted`, `testing`, `core`

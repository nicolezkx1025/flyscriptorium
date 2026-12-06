> Public documentation preview / 公开文档预览：工程源码与创意原文尚未导入；历史状态与测试保留原日期。

[English](GFI-08.md) | [简体中文](GFI-08.zh-CN.md) · [功能索引 / Docs index](../INDEX.md)

# Document fixed network-cache and seed behavior

**Status:** unpublished draft, unassigned. **Local ID:** GFI-08
**Skills:** Code reading · **Estimate:** 2–4h

## Background

load_or_build uses a fixed cache; info can trigger construction.

## Scope

Trace cache hits/misses and document isolation for two seed settings.

## Acceptance criteria

Explain which seed controls cached topology, metadata inspection and safe archiving of generated cache only; no promise that CLI seed always rebuilds topology.

## Boundaries and handoff

No full-scale experiments, model redesign, license changes or generated-media upload. Include verification commands, observed output and limitations in the PR. Maintainer confirms scope and assignment before work; no other starter issue is a prerequisite.

## Suggested labels

`good first issue`, `help wanted`, `documentation`, `reproducibility`

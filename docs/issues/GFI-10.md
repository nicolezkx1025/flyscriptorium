> Public documentation preview / 公开文档预览：工程源码与创意原文尚未导入；历史状态与测试保留原日期。

[English](GFI-10.md) | [简体中文](GFI-10.zh-CN.md) · [功能索引 / Docs index](../INDEX.md)

# Create candidate permutation schedules for two/three options

**Status:** unpublished draft, unassigned. **Local ID:** GFI-10
**Skills:** Python · **Estimate:** 3–5h

## Background

Bias studies need identity-preserving permutations.

## Scope

Standalone helper produces every permutation and inverse winner mapping for 2/3 candidates; no simulator integration.

## Acceptance criteria

Exactly 2/6 unique permutations; mapping round-trips all winners; unsupported counts fail clearly; docs do not claim a bias experiment is completed.

## Boundaries and handoff

No full-scale experiments, model redesign, license changes or generated-media upload. Include verification commands, observed output and limitations in the PR. Maintainer confirms scope and assignment before work; no other starter issue is a prerequisite.

## Suggested labels

`good first issue`, `help wanted`, `research`, `testing`

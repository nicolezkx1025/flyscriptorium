> Public starter / 公开起始版：已提供核心代码和合成演示，原小说及生物数据未分发；历史测试保留原日期。

[English](GFI-09.md) | [简体中文](GFI-09.zh-CN.md) · [功能索引 / Docs index](../INDEX.md)

# Implement decision-margin and entropy helpers with fixtures

**Status:** unpublished draft, unassigned. **Local ID:** GFI-09
**Skills:** NumPy · **Estimate:** 3–6h

## Background

Metrics need exact definitions before long runs.

## Scope

Add standalone analysis helpers for normalized top-two count margin and empirical choice entropy in bits; define tie/zero policies.

## Acceptance criteria

Cover unanimous/uniform choices, ties, all-zero and invalid/negative counts; units and undefined cases explicit; decision-engine behavior unchanged.

## Boundaries and handoff

No full-scale experiments, model redesign, license changes or generated-media upload. Include verification commands, observed output and limitations in the PR. Maintainer confirms scope and assignment before work; no other starter issue is a prerequisite.

## Suggested labels

`good first issue`, `help wanted`, `research`, `analysis`

> Public documentation preview / 公开文档预览：工程源码与创意原文尚未导入；历史状态与测试保留原日期。

[English](GFI-07.md) | [简体中文](GFI-07.zh-CN.md) · [功能索引 / Docs index](../INDEX.md)

# Specify an experiment manifest with a synthetic example

**Status:** unpublished draft, unassigned. **Local ID:** GFI-07
**Skills:** JSON · **Estimate:** 3–5h

## Background

Outputs lack a complete portable run manifest.

## Scope

Add JSON schema and example under docs/schemas for revision, separate network/noise seeds, config, dependencies, hardware, cache/output hashes; no CLI retrofit.

## Acceptance criteria

Example validates with documented command; schema version/seed roles defined; unknown fields explicit; no real usernames or novel excerpts.

## Boundaries and handoff

No full-scale experiments, model redesign, license changes or generated-media upload. Include verification commands, observed output and limitations in the PR. Maintainer confirms scope and assignment before work; no other starter issue is a prerequisite.

## Suggested labels

`good first issue`, `help wanted`, `reproducibility`, `documentation`

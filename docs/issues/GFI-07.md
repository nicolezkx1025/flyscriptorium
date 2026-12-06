> Public starter / 公开起始版：已提供核心代码和合成演示，原小说及生物数据未分发；历史测试保留原日期。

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

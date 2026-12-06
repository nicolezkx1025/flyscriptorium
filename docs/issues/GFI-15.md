> Public documentation preview / 公开文档预览：工程源码与创意原文尚未导入；历史状态与测试保留原日期。

[English](GFI-15.md) | [简体中文](GFI-15.zh-CN.md) · [功能索引 / Docs index](../INDEX.md)

# Document portable font setup for the typewriter renderer

**Status:** unpublished draft, unassigned. **Local ID:** GFI-15
**Skills:** Renderer setup · **Estimate:** 3–5h

## Background

Renderer references Windows fonts not cleared for redistribution.

## Scope

Inspect actual font lookup; document Windows/Linux/macOS troubleshooting and user-supplied licensed fonts; no bundled fonts.

## Acceptance criteria

Distinguish supported options from proposed work; include actual supported invocation and failure symptoms; cite official terms if recommending a font; no invented CLI flags.

## Boundaries and handoff

No full-scale experiments, model redesign, license changes or generated-media upload. Include verification commands, observed output and limitations in the PR. Maintainer confirms scope and assignment before work; no other starter issue is a prerequisite.

## Suggested labels

`good first issue`, `help wanted`, `visualization`, `documentation`

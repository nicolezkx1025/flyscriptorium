> Public starter / 公开起始版：已提供核心代码和合成演示，原小说及生物数据未分发；历史测试保留原日期。

[English](GFI-12.md) | [简体中文](GFI-12.zh-CN.md) · [功能索引 / Docs index](../INDEX.md)

# Add a synthetic spike-raster plotting example

**Status:** unpublished draft, unassigned. **Local ID:** GFI-12
**Skills:** Python/Pillow · **Estimate:** 4–6h

## Background

render/brain_raster.py expects real generated artifacts.

## Scope

Optional Pillow example with clearly synthetic spikes; label neuron index/time in ms; save to out/.

## Acceptance criteria

Documented small fixture runs without full network/proprietary font; empty-spike case works; visible synthetic label and image dimensions.

## Boundaries and handoff

No full-scale experiments, model redesign, license changes or generated-media upload. Include verification commands, observed output and limitations in the PR. Maintainer confirms scope and assignment before work; no other starter issue is a prerequisite.

## Suggested labels

`good first issue`, `help wanted`, `visualization`, `documentation`

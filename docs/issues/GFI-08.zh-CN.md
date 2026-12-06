> Public documentation preview / 公开文档预览：工程源码与创意原文尚未导入；历史状态与测试保留原日期。

[English](GFI-08.md) | [简体中文](GFI-08.zh-CN.md) · [功能索引 / Docs index](../INDEX.zh-CN.md)

# 说明固定缓存与种子行为

**状态：未发布、未分配。编号：GFI-08；预计：2–4h**

## 背景

load_or_build固定路径，info可能构建。

## 范围

追踪缓存命中/缺失，记录两种种子的隔离方案。

## 验收标准

说明哪个种子控制缓存拓扑、元数据检查和只归档生成缓存的方法；不保证CLI seed必重建。

## 边界与交接

不做大实验、模型重设计、许可变更或生成媒体上传。PR附验证命令、结果和局限；维护者先确认范围和认领，无其他新手任务前置依赖。技能领域与英文版一致。

## 标签建议

`good first issue`, `help wanted`, `documentation`, `reproducibility`

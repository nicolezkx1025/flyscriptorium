> Public documentation preview / 公开文档预览：工程源码与创意原文尚未导入；历史状态与测试保留原日期。

[English](GFI-05.md) | [简体中文](GFI-05.zh-CN.md) · [功能索引 / Docs index](../INDEX.zh-CN.md)

# 测试构建器分配内存前的参数校验

**状态：未发布、未分配。编号：GFI-05；预计：2–4h**

## 背景

build检查最小群体、正边数和within。

## 范围

覆盖n过小、边数零/负、within越界；安排参数使每条检查可达。

## 验收标准

大分配前ValueError给上下文；最小规模从配置推导；不构建默认网络。

## 边界与交接

不做大实验、模型重设计、许可变更或生成媒体上传。PR附验证命令、结果和局限；维护者先确认范围和认领，无其他新手任务前置依赖。技能领域与英文版一致。

## 标签建议

`good first issue`, `help wanted`, `testing`, `core`

> Public documentation preview / 公开文档预览：工程源码与创意原文尚未导入；历史状态与测试保留原日期。

[English](GFI-06.md) | [简体中文](GFI-06.zh-CN.md) · [功能索引 / Docs index](../INDEX.zh-CN.md)

# 无仿真测试CLI帮助和错误参数

**状态：未发布、未分配。编号：GFI-06；预计：2–3h**

## 背景

cli含全局seed与三个命令。

## 范围

测试帮助、缺命令、坏seed，文档示例seed放子命令前。

## 验收标准

捕获预期退出码和消息；不产生缓存/out或网络；合法语法不变。

## 边界与交接

不做大实验、模型重设计、许可变更或生成媒体上传。PR附验证命令、结果和局限；维护者先确认范围和认领，无其他新手任务前置依赖。技能领域与英文版一致。

## 标签建议

`good first issue`, `help wanted`, `testing`, `cli`

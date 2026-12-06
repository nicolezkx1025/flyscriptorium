> Public documentation preview / 公开文档预览：工程源码与创意原文尚未导入；历史状态与测试保留原日期。

[English](GFI-02.md) | [简体中文](GFI-02.zh-CN.md) · [功能索引 / Docs index](../INDEX.zh-CN.md)

# 用一条命令校验六章DAG

**状态：未发布、未分配。编号：GFI-02；预计：2–4h**

## 背景

现有校验器一次一章。

## 范围

遍历ch01–06并校验章节号；报告全部失败且返回非零退出码。

## 验收标准

当前六章通过；临时坏图失败；不改原小说字节。

## 边界与交接

不做大实验、模型重设计、许可变更或生成媒体上传。PR附验证命令、结果和局限；维护者先确认范围和认领，无其他新手任务前置依赖。技能领域与英文版一致。

## 标签建议

`good first issue`, `help wanted`, `testing`, `documentation`

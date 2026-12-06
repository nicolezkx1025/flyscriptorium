> Public starter / 公开起始版：已提供核心代码和合成演示，原小说及生物数据未分发；历史测试保留原日期。

[English](RELEASE_AUDIT.md) | [简体中文](RELEASE_AUDIT.zh-CN.md) · [功能索引 / Docs index](INDEX.zh-CN.md)

# 发布检查报告（中文）

检查记录来自2026-12-02；2026-12-06仅补双语导航和文档验证，不把旧测试冒充新测试。原始逐项证据、输入哈希及完整提交号见本页英文版。

## 输入与历史

两个ZIP均已找到，原文件与sources未修改。候选从215247字节整理版提取，原ZIP535848258字节。核心源码、小说、统计和MIT文件保持原字节；历史文档仅增加状态提示。原历史有cff4fb1核心与65ddb71影片/文档/桥接两次提交，远端是本地bare库。小文件重建树相对HEAD删除四个video文件；历史有build.py，工作快照没有，未恢复。排除的大产物不作为已重建工作树变化。候选无.git和发布提交。

## 许可与来源

保留MIT，不统一授予小说、创意、数据或输出许可。伦理说明仅建议小说CC BY-NC-SA，权利人确认仍是公开门槛。FlyWire官方公开条款为CC BY-NC 4.0，但不因此解决统计衍生物权利。Eon连接数等精确来源未补齐，见权利审查。

## 隐私、密钥与体积

启发式模式扫描51个可达历史blob、249个小于2MB的原文件及候选文本，未检出常见私钥、GitHub/API token、AWS访问ID或长凭据赋值。大媒体未扫描且不入包；未用熵扫描或远程密钥扫描，不能证明没有秘密。历史文档保留通用本机路径例子，新文档不含个人联系方式。服务无认证，仅回环；公开前须配置真实私密安全/行为渠道。

原ZIP展开542931864字节，含97614510字节影片、96249457字节网络及其他媒体和嵌套库，均排除。最大源码render/typewriter.py为63953字节。不打包.git、bundle、缓存、系统字体或测试产物。

## 基础与额外桥接检查

Windows/Python3.14、NumPy2.5.5、pytest9.2.0：源码根目录pytest为7通过8跳过；六章图校验与Python编译通过。不认证所有Python3.10+和平台；未跑完整仿真、多种子、影片或性能测试。

隔离目录使用原ZIP的书稿、book.json和events.jsonl，属于旧夹具并非新实验。受限环境初次服务未启动；权限变化后重跑为11通过、4失败、1清理错误。4个失败缺out/book_whalesong中的书籍、提纲、人物等额外导出；清理遇Windows文件占用WinError32。4项HTTP加7项核心通过。CLI不生成Whalesong导出，完整集成并未全绿，也未削弱断言掩盖问题。

## 推送与公开门槛

此前已确认账号nicolezkx1025，用户授权私有flyscriptorium审阅库。连接器无建库接口，先前浏览器访问曾被权限检查拒绝，无线上写入。2026-12-06再次读取目标返回404，可能不存在或连接不可访问，不能声称仓库已创建。公开前解决创意许可、来源和私密联系渠道；现有仓库先比较内容再建审阅分支，不能覆盖或强推。

本轮创建页面再次被已保存的浏览器权限设置拒绝。没有绕过，也没有创建、提交或推送；尚不能验证私有状态与协作者。

## Naming revision / 作品命名更新 — 2026-12-06

The artwork title is now 微光成书 (A Book from Glimmers); 乘风书阁 remains the project display name. Copies of historical text use the updated title; original archives retain the original wording and artifact names. In the separate, unpublished engineering candidate, naming literals and generated manuscript paths were updated consistently in CLI, rendering, service and tests. No network or decision parameters changed. Local core checks: 7 passed, 8 skipped; Python compilation passed. Full bridge integration was not rerun. / 当前作品名为“微光成书”，项目名为“乘风书阁”。历史文本副本中的名称已按授权统一；原始归档的用词和产物名未改。未公开的工程候选同步更新CLI、渲染、服务与测试中的名称及书稿路径；未改网络或决策参数。基础测试7通过8跳过，编译通过，未重跑完整桥接集成。

## Public starter validation — 2026-12-06

Core fly source, existing mechanical renderer, synthetic examples and targeted tests are now included. Original novel, measured/aggregate biological datasets, service/export fixtures and large film/audio are excluded. Toy seed 7: 4096 units, 16384 background + 33408 structured edges, counts [737,0,0], about 230Hz winner rate (not biologically calibrated). 8 current tests pass; renderer generated GIF/PNG using Pillow 13.0.0, NumPy 2.5.5, Python 3.14.2 on Windows. Earlier 7-pass/8-skip results refer to the previous complete-engineering candidate, not this suite. Current code does not include bridge tests requiring excluded creative fixtures. No full-scale scientific experiment was run.

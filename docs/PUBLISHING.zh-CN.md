> Public documentation preview / 公开文档预览：工程源码与创意原文尚未导入；历史状态与测试保留原日期。

[English](PUBLISHING.md) | [简体中文](PUBLISHING.zh-CN.md) · [功能索引 / Docs index](INDEX.zh-CN.md)

# 发布交接

目标为用户授权的个人账号 `nicolezkx1025` 下私有 `flyscriptorium` 仓库。2026-12-06连接可确认账号，但该仓库返回404；这可能是尚不存在或连接无权访问，不能据此宣称已创建。未执行线上写入。私有审阅不等于许可公开。

连接器没有创建仓库功能。若创建页面不可访问，需由所有者创建私有仓库并授予连接访问后提供URL。公开前解决权利来源与私密安全/行为联系渠道。

既有仓库先读取默认分支HEAD和目录，逐项比对候选路径，保留已有内容，新建 `release/bilingual-docs-20261206` 审阅分支，冲突时另取后缀。不删除既有文件、不替换整树、不强推。新仓库只导入已检查候选文件；原历史仍保存在原始ZIP，不上传.git或bundle。

解压发布包后上传flyscriptorium目录内容，包括.github和.gitignore，而不是把ZIP作为源码文件。运行测试，排除out和data/net生成物。CHECKSUMS.sha256验证文件传输。

15份议题仍为草案，正式建issue前核验标签与重复标题并获得相应授权。记录实际返回的编号/URL，不把GFI编号当线上编号。维护能力不足时分批发布。

推送后读回分支HEAD与文件，记录真实提交/分支/仓库链接，核验私有状态和无额外协作者；不要把上传成功当成科研验证或GitHub Release。

> Public documentation preview / 公开文档预览：工程源码与创意原文尚未导入；历史状态与测试保留原日期。

[English](SECURITY.md) | [简体中文](SECURITY.zh-CN.md) · [功能索引 / Docs index](docs/INDEX.md)

# Security policy

FLYSCRIPTORIUM is primarily a local research/art project. The optional `service/server.py` adapter is intended for local use and is not designed as a public internet service; it has no authentication layer. Keep it bound to `127.0.0.1` unless you have independently added appropriate authentication, access controls, and deployment hardening.

Do not submit API keys, passwords, private datasets, personal information, or machine-specific absolute paths in issues or pull requests.

For a suspected security issue, report it privately to the repository maintainers rather than opening a public issue with exploit details.

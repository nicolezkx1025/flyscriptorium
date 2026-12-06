> Public documentation preview / 公开文档预览：工程源码与创意原文尚未导入；历史状态与测试保留原日期。

[English](CONTRIBUTING.md) | [简体中文](CONTRIBUTING.zh-CN.md) · [功能索引 / Docs index](docs/INDEX.md)

# Contributing

English and Chinese are welcome. Start with the source-checkout setup in README and run `python -m pytest -q` from the root.

## Claim and scope

The [starter catalog](docs/GOOD_FIRST_ISSUES.md) contains drafts, not live issues. After publication, search existing issues/PRs, comment with an approach and wait for assignment. Maintainers should acknowledge within three working days when available (proposed target, not a guarantee). Follow up once if needed; silence is not assignment. After seven days without updates, maintainers should ask whether to release a task for others.

Use one `docs/<topic>`, `fix/<topic>` or `research/<topic>` branch per task from the confirmed default branch; fork without write access. Open a draft PR early. Never force-push shared branches. Keep generated networks, output media, embedded repositories and credentials out of PRs.

## Evidence

Explain the problem, resulting behavior, exact commands/environment, observed outcomes and limitations. Report skipped checks separately. Test observable behavior and edge cases. Documentation-only changes need command/link review rather than invented model tests. Core changes require relevant contract tests; bridge changes require seven-chapter fixtures or a disclosed integration gap.

Scientific changes need an agreed protocol before long runs: hypothesis, controls and matched quantities, separate network/noise seeds, repetitions, stopping rules, metrics and compute budget. Preserve source revision, versions, configuration, cache metadata/checksum and failed trials. Analyze independent network instances separately from repeated noise trials. Include effect sizes, uncertainty and null results. Do not select favorable seeds or infer biology from surrogate performance.

## Review and governance

The owner initially merges changes. Engineering, methods and visualization reviewers are roles to recruit, not appointed people. Seek one relevant review for routine changes and engineering plus methods review for model/readout changes. With one maintainer, disclose self-review and defer strong claims. Record disagreements and protocol changes in the issue. Credit design, implementation, curation and validation; research authorship is discussed per output, not promised for a PR.

## Rights and privacy

Contribute only material you can license. New project-code contributions should explicitly accept existing code MIT terms; this is not a copyright transfer or CLA. Creative/story changes require separately documented permission. Third-party data retains its own terms. Record primary URLs, versions, access dates, terms and attribution; see [rights review](RIGHTS_AND_PROVENANCE.md).

Remove personal data, keys and machine paths from reports. Keep service use on loopback. Follow SECURITY and CODE_OF_CONDUCT. A real private security/conduct contact must be configured before public launch; no address is invented here.

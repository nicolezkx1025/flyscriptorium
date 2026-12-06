> Public documentation preview / 公开文档预览：工程源码与创意原文尚未导入；历史状态与测试保留原日期。

[English](ROADMAP.md) | [简体中文](ROADMAP.zh-CN.md) · [功能索引 / Docs index](INDEX.md)

# Research developer collaboration roadmap

Proposed windows begin after repository and rights decisions; they depend on available contributors. No online milestones or team appointments are claimed.

| Gate / window | Core engineering | Neural dynamics | Experimental validation | Visualization | Exit evidence |
| --- | --- | --- | --- | --- | --- |
| M0, weeks 1–2 | Rights/target, reviewed import, CI plan, starter tasks | Freeze model/readout config | Contracts, six graph checks, integration gap list | Missing-video and font setup notes | Approved rights matrix, audit, reviewable branch |
| M1, weeks 3–4 | Cache provenance, small fixtures, run manifests | Inventory actual S/R/D/H and tie rules | Budgeted seed pilot, permutation schedule, metric tests | Synthetic raster with provenance/units | Complete pilot records including failures |
| M2, weeks 5–8 | Stable runner and resource budget | Background/competition/state interventions, randomized networks | Matched controls, paired noise, independent networks, uncertainty | Comparable activity/choice/latency panels | Reviewed protocol, all seeds, null findings |
| M3, weeks 9–12 | Clean-checkout reproduction and archive | Interpret rate/parameter regimes and limits | Independent rerun, effect sizes, sensitivity | Evidence-derived demo using cleared assets | Reproduction report and versioned artifact; claims follow results |

M0 blocks public launch; M1 blocks expensive comparisons; M2 blocks claims of structural benefit or memory. The owner decides release/rights questions. Reviewer roles are to recruit. Coordinate in a protocol issue and small PRs. Weekly asynchronous updates should report evidence, changed assumptions and the next falsifiable check.

## Questions and controls

1. Structure: compare the present surrogate, a degree-controlled randomized network and local-circuit-only model. Match population sizes, weight/sign conventions, inputs and readout where possible; disclose unmatched properties. Use independently generated network instances.
2. Competition: remove designed inhibitory/competitive edges and log exactly what changes. Include simple random-choice/direct-score baselines. Separate aggregate biological inspiration from designed circuitry.
3. State: compare evolving, zeroed and frozen four-dimensional state with identical candidate inputs and paired noise streams. Distinguish interventions from numerical drift.
4. Bias/rate: test all permutations of two/three candidates and map winners back to identity. Scan disclosed readout-driving parameter ranges; record rate distributions, not just winners.

Metrics: choice proportions/consistency with an explicit repeat unit; normalized top-two margin with tie/zero policy; choice entropy in bits; latency with threshold, persistence and censoring; rates in Hz; resource use; perturbation effect sizes. Fix definitions/exclusions before collection. Estimate uncertainty over independent networks; many noise repeats on one network are not many independent networks.

Start with a bounded pilot to justify sample size, then freeze the confirmatory plan; keep pilot and confirmatory results separate. Persist revision, network/noise seeds, dependencies, hardware, config and cache checksum. Existing fixed cache names can reuse topology unintentionally: isolate runs until improved.

New Python developers: GFI-01–07. Documentation: GFI-08/13/14. Researchers: GFI-09–11. Visualization: GFI-12/15. These tasks build infrastructure, not proof of the hypotheses. Major acceleration, circuit redesign and video recovery need separate proposals.

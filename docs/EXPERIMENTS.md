> Public documentation preview / 公开文档预览：工程源码与创意原文尚未导入；历史状态与测试保留原日期。

[English](EXPERIMENTS.md) | [简体中文](EXPERIMENTS.zh-CN.md) · [功能索引 / Docs index](INDEX.md)

# Experiment protocol (initial)

This document defines a reproducible comparison protocol. It does not claim that the proposed experiments have already been run.

## Minimum comparison groups

1. **Current surrogate + structured decision circuit**: reference implementation.
2. **Degree-preserving randomized modules**: same node/edge counts and degree sequences, with module assignment or pairing randomized as the intervention.
3. **Structured decision circuit without background edges**: isolates the contribution of the large background network.
4. **Background network without structured competition edges**: tests whether the hand-designed S/R/D/H circuit is necessary.
5. **Simple non-neural baselines**: random choice and a transparent score/WTA baseline using the same candidate inputs.

Do not call group 2 a biological connectome. Randomization procedures must preserve the quantities needed for a fair comparison and document any quantities that cannot be held fixed.

## Task matrix

Start with the existing 12 narrative decision nodes, then add controlled synthetic patterns where input similarity and sparsity can be varied independently. Test candidate counts 2 and 3 first; larger K requires an explicit architecture change because the current circuit allocates three candidate groups.

## Repetitions

For an exploratory pass, use at least 20 independently generated network instances where applicable and 100 noise seeds per condition. Increase repetitions based on observed variance and compute budget. Treat these as starting targets, not a universal power calculation.

## Metrics

- choice consistency across noise seeds;
- decision latency under a predeclared stopping/readout rule;
- winner-vs-runner-up count margin;
- choice entropy across repetitions;
- sensitivity to candidate permutation and group assignment;
- sensitivity to parameter perturbations;
- runtime and peak memory.

Report distributions and confidence intervals, not only a single winner or mean. Preserve all seeds and raw per-run results.

## Ablations

At minimum: remove background edges, remove global inhibition, remove lateral D-to-D inhibition, remove D self-excitation, freeze/zero the four-dimensional state, and compare with a reset state. Change one factor at a time before testing interactions.

## Required run record

Every experiment record should include: git commit, dirty/clean status, Python and NumPy versions, OS/CPU, network seed, noise seed, task/node ID, candidate order, model/config parameters, run duration, raw counts/spikes or a declared summary, and output artifact checksums.

## Interpretation safeguards

Same-seed reproducibility is not robustness. A high winner score is not evidence of biological fidelity. A statistical surrogate's performance cannot establish that real connectome wiring caused the behavior. Negative or null results should be retained.

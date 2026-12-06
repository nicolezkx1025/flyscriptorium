> Public documentation preview / 公开文档预览：工程源码与创意原文尚未导入；历史状态与测试保留原日期。

[English](ARCHITECTURE.md) | [简体中文](ARCHITECTURE.zh-CN.md) · [功能索引 / Docs index](INDEX.md)

# Architecture

## Runtime flow

```text
FAFB aggregate statistics (data/stats)
        |
        v
fly.network  -- builds/loads a statistical surrogate Network
        |
        v
fly.sim      -- LIF state integration and spike recording
        |
        v
fly.decide   -- structured S/R/D/H competition and low-dimensional state
        |
        v
fly.story    -- traverses the authored branching story graph
        |
        v
fly.book     -- emits manuscript, event stream, and spike archive
        |
        v
render       -- mechanical typewriter and scientific visualizations

service      -- reads existing outputs; it does not rerun the neural simulation
```

## Module responsibilities

- `fly/network.py`: network data contract, surrogate construction, serialization.
- `fly/sim.py`: LIF simulator, state variables, integration, spike recording.
- `fly/encode.py`: deterministic text fingerprint and 128-dimensional pattern encoding.
- `fly/decide.py`: candidate-to-population assignment, structured competition, readout, state update.
- `fly/story.py`: story graph loading and traversal.
- `fly/book.py`: conversion from decisions to text and event records.
- `fly/cli.py`: command-line orchestration and output writing.
- `render/`: visualization and mechanical rendering; optional Pillow/FFmpeg requirements depend on the selected renderer.
- `service/`: local OpenAI-compatible adapter over already generated artifacts; it is not an inference API for a new neural simulation.

## Scientific boundary

The network is not a reconstructed FlyWire adjacency matrix. It is generated from selected aggregate statistics and project-defined assumptions, with additional hand-designed decision edges. The 128-dimensional text fingerprint is not a semantic language representation. The story text and branch graph are authored by humans; the network selects among predefined options.

## Current coupling / known design debt

- Decision circuit sizes and weights are module-level constants in `fly/decide.py`.
- Run configuration is partly embedded in `fly/cli.py` rather than a single versioned config file.
- `fly.network.build()` assumes the configured population sizes fit the requested network size.
- The story runner supports two or three candidates per decision; general K-way decisions are not currently implemented.
- The API adapter consumes `out/` artifacts and does not create a new neural decision.

These are explicit future refactoring opportunities, not claims that the features already exist.

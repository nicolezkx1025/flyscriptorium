[English](README.md) | [简体中文](README.zh-CN.md)

# 乘风书阁 · 微光成书

> 一间飞翔的缮写室。 / A flying scriptorium.

![AI-driven development](assets/ai-driven.svg)

**An AI-driven neural dynamics and mechanical narrative project. Run a small experiment, then change something concrete.**

![Existing mechanical renderer with synthetic input](assets/demo/typewriter.gif)

This uses the existing typewriter renderer with newly created synthetic text, not the unpublished novel. It is an accelerated sampled preview; neural events come from the toy simulation, not biological recordings.

## Run the starter

```bash
git clone https://github.com/nicolezkx1025/flyscriptorium.git
cd flyscriptorium
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -e ".[dev,render]"
python -m examples.quickstart --render
python -m pytest -q
```

NumPy/Pillow only: no biological data download, novel, weights or FFmpeg required. The toy has 4,096 units and 16,384 random background edges. It invokes the existing fly.decide engine, adding its 33,408 designed edges. This is not a replacement for validating the original large model.

Seed 7 produced counts `[737, 0, 0]`, winner a, in the recorded environment. The approximately 230Hz winner rate illustrates an uncalibrated engineering toy, not biological fidelity. Repeatability is environment-dependent; cross-version bitwise identity is not promised. The [run manifest](assets/demo/summary.json) discloses the base revision, dirty state and actual source-file hashes.

![Actual toy simulation spikes](assets/demo/spikes.png)

## Inspect and change

| Output / entry point | Meaning | First edit |
| --- | --- | --- |
| out/demo/summary.json | Counts, winner, rates, seed, source hashes | Candidate labels / toy parameters in examples/quickstart.py |
| out/demo/events.jsonl | Decisions become typing events | Event time mapping in fly/book.py |
| out/demo/spikes.npz and spikes.png | Spikes from this simulation | Axes and colors in examples/visualize.py |
| out/demo/typewriter.gif | Existing mechanical visualization | Fonts, mechanisms and HUD in render/typewriter.py |

Try `python -m examples.quickstart --seed 11 --out out/seed11 --render`. A different vote is not evidence of language understanding.

## Three bounded contributions

1. **Portable fonts:** add a user-supplied font path around render/typewriter.py:pick_font. Accept when Linux/macOS render without Windows fonts and missing-font errors explain recovery; bundle no font files.
2. **Candidate permutation check:** add all six permutations of three candidates, map winners back to a/b/c and export every vote/seed to JSON. Accept when schedules and inverse identities are checked; do not call one run proof of no bias.
3. **Readable spike groups:** extend examples/visualize.py to label S/R/D/H, neuron index and milliseconds. Accept when legend/units are correct, empty spikes work and synthetic labeling stays visible.

Propose a small approach in Issues, then open a PR. These are task descriptions, not fabricated live issues. See [15 drafts](docs/GOOD_FIRST_ISSUES.md), [Contributing](CONTRIBUTING.md) and [all docs](docs/INDEX.md).

## AI contribution, scope and rights

The initiator defines this as AI-driven development. ChatGPT/Codex materially contributes engineering and documentation; this starter's synthetic inputs and visuals were AI-assisted and checked. Human maintainers direct, curate, accept and decide publication. Earlier archives have not been exhaustively attributed; do not assume every old sentence was either human- or AI-authored. See [AI attribution](AI_ATTRIBUTION.md).

Core starter code and the mechanical renderer are included. The original novel, third-party biological datasets, large film/audio and full-artwork resources remain excluded. Legacy fly.cli requires those resources and points to quickstart when absent. LIF simulation is not a measured connectome or a live-animal experiment.

The existing code [MIT file](LICENSE) is preserved; see [license scope](LICENSE_SCOPE.md). No new commercial license is imposed on unpublished fiction, third-party data or all historical docs. Public files may be cloned/forked; later privatization cannot recall copies already obtained. Data and results may be wrong: use reproducible checks and review rather than AI authorship as evidence of correctness.

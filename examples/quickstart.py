"""Run the real decision engine on a toy network without external data."""
from pathlib import Path
import argparse, json, platform, subprocess, time, hashlib
import numpy as np
from fly.network import Network, POP
from fly.decide import Candidate, DecisionEngine
from fly.story import Walk
from fly.book import build_events, save_spikes

def toy_network(seed):
    # Project-designed toy sizes; these are NOT measured insect populations.
    rng = np.random.default_rng(seed)
    n = 4096
    pop = np.full(n, POP["background"], dtype=np.uint8)
    pop[:384] = POP["sensory"]
    pop[384:1664] = POP["local"]  # 3 relay pools + shared inhibitory pool
    pop[1664:1760] = POP["dn"]
    pre = rng.integers(0, n, 16384, dtype=np.int32)
    post = rng.integers(0, n, 16384, dtype=np.int32)
    weight = rng.uniform(0.1, 0.8, len(pre)).astype(np.float32)
    weight[pop[pre] == POP["local"]] *= -1
    return Network(n, pre, post, weight, pop, np.zeros(n, np.uint8),
                   {"n": n, "seed": seed, "not_a_real_connectome": True,
                    "synthetic_demo": True})

def run(seed=7, out=Path("out/demo"), render=False):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    net = toy_network(seed); net.validate()
    engine = DecisionEngine(net, seed=seed)
    # New synthetic labels, not quotations from the unpublished artwork.
    candidates = [Candidate("a", "Follow the light."),
                  Candidate("b", "Listen to the wind."),
                  Candidate("c", "Wait for a signal.")]
    decision = engine.decide(candidates, node="synthetic-demo")
    result = Walk(chapters=[{"number": 1, "title": "SYNTHETIC DEMO",
                             "text": "A BOOK FROM GLIMMERS\n" + candidates[decision.winner].text}],
                  decisions=[decision])
    events = build_events(result, result.chapters, seed=seed)
    events.write(str(out / "events.jsonl")); save_spikes(result, str(out / "spikes.npz"))
    try:
        revision = subprocess.check_output(["git", "rev-parse", "HEAD"], stderr=subprocess.DEVNULL, text=True).strip()
    except (OSError, subprocess.CalledProcessError): revision = "unknown"
    dirty = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True).stdout.strip()
    hashes = {str(f): hashlib.sha256(f.read_bytes()).hexdigest() for folder in ["fly", "examples", "render"] for f in sorted(Path(folder).glob("*.py"))}
    summary = dict(source_dirty=bool(dirty), source_files_sha256=hashes, synthetic_demo=True, not_a_real_connectome=True, seed=seed,
                   neurons=net.n, background_edges=len(net.pre),
                   structured_edges=engine.net.meta["structured_edges"],
                   counts=decision.counts, winner=candidates[decision.winner].key,
                   rates_hz=decision.rates, python=platform.python_version(),
                   numpy=np.__version__, source_revision=revision,
                   elapsed_seconds=round(time.perf_counter()-started, 3))
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    if render:
        from .visualize import draw
        draw(decision, events.lines, out, seed)
    print(json.dumps(summary, indent=2)); return summary

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--out", type=Path, default=Path("out/demo"))
    parser.add_argument("--render", action="store_true")
    args = parser.parse_args(); run(args.seed, args.out, args.render)

if __name__ == "__main__": main()

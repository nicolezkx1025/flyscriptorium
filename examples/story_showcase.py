"""Select prewritten passages with an actual LIF decision run; never generate prose."""
from pathlib import Path
import argparse,json,hashlib,subprocess
from fly.network import Network
from fly.decide import Candidate,DecisionEngine
from .quickstart import toy_network

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--network",type=Path,help="Optional local generated NPZ and its .json sidecar; never downloaded")
    ap.add_argument("--seed",type=int,default=20261126)
    ap.add_argument("--out",type=Path,default=Path("out/story"))
    args=ap.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    source=Path(__file__).resolve().parents[1]/"assets/story/candidates.json"
    data=json.loads(source.read_text(encoding="utf-8"))
    net=Network.load(str(args.network)) if args.network else toy_network(args.seed)
    net.validate();engine=DecisionEngine(net,seed=args.seed)
    rows=[]
    for i,stage in enumerate(data["stages"]):
        d=engine.decide([Candidate(c["key"],c["text"]) for c in stage],node=f"threshold-chapter:{i}")
        rows.append(dict(stage=i,winner=stage[d.winner]["key"],counts=d.counts,rates_hz=d.rates,mood=d.mood_state,spikes=len(d.spikes)))
        print(json.dumps(rows[-1]),flush=True)
        import numpy as np
        np.savez_compressed(args.out/f"spikes-{i}.npz",t=d.spikes.t,idx=d.spikes.idx)
    sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
    record=dict(disclosure=data["disclosure"],seed=args.seed,neurons=net.n,background_edges=len(net.pre),structured_edges=engine.net.meta["structured_edges"],not_a_real_connectome=True,network_meta=net.meta,network_sha256=sha(args.network) if args.network else None,candidates_sha256=sha(source),network_source="local generated statistical surrogate" if args.network else "synthetic toy",rows=rows)
    record["source_revision"]=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    record["source_dirty"]=bool(subprocess.check_output(["git","status","--porcelain"],text=True).strip())
    (args.out/"selection.json").write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding="utf-8")

if __name__=="__main__":main()

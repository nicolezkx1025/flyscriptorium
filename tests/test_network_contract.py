import numpy as np
import pytest

from fly.network import Network
from fly.sim import LifSim, SimConfig


def tiny_network():
    return Network(
        n=4,
        pre=np.array([0, 1, 2], dtype=np.int32),
        post=np.array([1, 2, 3], dtype=np.int32),
        weight=np.array([0.5, -0.25, 0.75], dtype=np.float32),
        pop=np.zeros(4, dtype=np.uint8),
        module=np.zeros(4, dtype=np.uint8),
        meta={"seed": 7, "n": 4, "not_a_real_connectome": True},
    )


def test_network_contract_accepts_valid_network():
    tiny_network().validate()


@pytest.mark.parametrize("bad", [
    "mismatched", "out_of_range", "non_finite", "missing_surrogate_flag",
])
def test_network_contract_rejects_invalid_network(bad):
    net = tiny_network()
    if bad == "mismatched":
        net.weight = net.weight[:-1]
    elif bad == "out_of_range":
        net.post[0] = 4
    elif bad == "non_finite":
        net.weight[0] = np.nan
    else:
        net.meta["not_a_real_connectome"] = False
    with pytest.raises(ValueError):
        net.validate()


def test_network_round_trip(tmp_path):
    net = tiny_network()
    path = tmp_path / "tiny.npz"
    net.save(str(path))
    loaded = Network.load(str(path))
    loaded.validate()
    np.testing.assert_array_equal(loaded.pre, net.pre)
    np.testing.assert_array_equal(loaded.post, net.post)
    np.testing.assert_array_equal(loaded.weight, net.weight)


def test_lif_simulation_is_reproducible_for_same_seed():
    net = tiny_network()
    cfg = SimConfig(seed=123, noise=0.0, tonic=20.0, gain=1.0)
    sim_a = LifSim(net, cfg)
    sim_b = LifSim(net, SimConfig(seed=123, noise=0.0, tonic=20.0, gain=1.0))
    spikes_a = sim_a.run(8)
    spikes_b = sim_b.run(8)
    np.testing.assert_array_equal(spikes_a.t, spikes_b.t)
    np.testing.assert_array_equal(spikes_a.idx, spikes_b.idx)

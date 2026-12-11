import shutil

import pandas as pd
import pytest

from signed_roles import Batch, SignedNetwork, Task, run_batch
from signed_roles.paths import DATA_PROCESSED, ROOT

pytestmark = pytest.mark.skipif(shutil.which("julia") is None, reason="julia not on PATH")

BATCH_ID = "_pytest-pipeline"


@pytest.fixture
def toy_network():
    edges = pd.DataFrame({"u": [0, 0, 1], "v": [1, 2, 2], "sign": [1, -1, -1], "t": [0, 0, 1]})
    meta = {"network_id": "pytest-toy", "domain": "_pytest", "source": "test", "builder": "test"}
    directory = DATA_PROCESSED / "_pytest"
    path = SignedNetwork.from_edges(edges, ["a", "b", "c", "d"], meta).write(directory)
    batch = Batch(BATCH_ID, [Task("t0", path.relative_to(ROOT).as_posix(), "summary")])
    yield batch
    shutil.rmtree(directory, ignore_errors=True)
    shutil.rmtree(batch.directory, ignore_errors=True)


def test_python_to_julia_roundtrip(toy_network):
    results = run_batch(toy_network, threads="1")
    pooled = results[results["t"] == -1].set_index("metric")["value"]
    assert pooled["n_nodes"] == 4
    assert pooled["n_edges"] == 3
    assert pooled["frac_negative"] == pytest.approx(2 / 3)
    assert set(results["network_id"]) == {"pytest-toy"}

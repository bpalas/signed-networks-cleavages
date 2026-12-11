# Data contract between Python and Julia

Both sides read and write Apache Arrow IPC files. Nothing else crosses the
boundary.

## Network

`data/processed/<domain>/<network_id>.edges.arrow`

| Column | Type | Rule |
|---|---|---|
| `u` | Int64 | node index, `0 <= u < n` |
| `v` | Int64 | node index, `u < v` |
| `sign` | Int8 | `+1` or `-1` |
| `weight` | Float64 | `> 0`; `1.0` when the source is unweighted |
| `t` | Int64 | period index; `0` for static networks |

Undirected, no self-loops, at most one edge per `(u, v, t)`. Directed sources
are symmetrized by the builder, which records how in the network metadata.

`data/processed/<domain>/<network_id>.nodes.arrow`

| Column | Type | Rule |
|---|---|---|
| `node` | Int64 | `0..n-1`, every index present once |
| `label` | String | identifier from the source |

Arrow schema metadata on the edges file: `network_id`, `domain`, `source`,
`builder`, `n_nodes`.

## Batch manifest

`results/<batch_id>/manifest.json`

```json
{
  "batch_id": "2026-12-11-smoke",
  "output": "results/2026-12-11-smoke/results.arrow",
  "tasks": [
    {"task_id": "t0", "network": "data/processed/synthetic/sbm-01.edges.arrow",
     "op": "summary", "params": {}}
  ]
}
```

Paths are relative to the repository root. `op` must be registered in
`SignedRoles.OPS`.

## Results

One long-format table per batch.

| Column | Type | Rule |
|---|---|---|
| `task_id` | String | from the manifest |
| `network_id` | String | from the network metadata |
| `op` | String | operation name |
| `t` | Int64 | period, `-1` when the value pools all periods |
| `node` | Int64 | node index, `-1` for network-level values |
| `metric` | String | metric name |
| `value` | Float64 | |

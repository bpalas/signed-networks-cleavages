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

### Optional companions (DF4 clauses)

`data/processed/<domain>/<network_id>.groups.arrow`: external node groups for
the anchoring clause (Cl4). Written by `scripts/build_annotations.py`.

| Column | Type | Rule |
|---|---|---|
| `node` | Int64 | node index of the network |
| `t` | Int64 | period, or `-1` when the group holds for every period |
| `group` | String | group name; at most one per `(node, t)` |

`data/processed/<domain>/<network_id>.topics.arrow`: interactions labelled by
topic or layer for the alignment clause (Cl2). The pooled network of all
topics is what Cl2 partitions, leaving one topic out at a time.

| Column | Type | Rule |
|---|---|---|
| `u`, `v` | Int64 | node indices, `u < v` |
| `t` | Int64 | period |
| `sign` | Int8 | `+1` or `-1` |
| `weight` | Float64 | `> 0`, number of interactions |
| `topic` | String | at most one row per `(u, v, t, topic)` |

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

## Ops

| Op | Params | Network-level metrics | Node-level metrics |
|---|---|---|---|
| `summary` | none | `n_nodes`, `n_active_nodes`, `n_edges`, `frac_negative` | none |
| `axis_roles` | `weighted` (bool, default false), `min_deg` (int, default 5) | `n_active_nodes`, `lambda_1`, `lambda_2`, `kappa` | `u`, `side`, `degree`; eligible nodes also `p_obs`, `g`, `p_norm`, `role` |
| `pcd_roles` | `weighted`, `min_deg`, `alpha` (1.0), `beta` (0.01), `n_restarts` (5), `max_iter` (50), `seed` (42), `init_axis` (bool, false) | `n_active_nodes`, `pcd_objective`, `n_block_pos`, `n_block_neg`, `n_neutral` | `block` (-1, 0, +1), `degree`; eligible nodes also `p_obs`, `g`, `p_norm`, `role` |

Both role ops accept `null_reps` (int, default 0: off), `null_alpha` (0.05)
and `null_lambda_reps` (0). With `null_reps > 0` they also emit network-level
`null_fit_error` and, per eligible node, `purity_pvalue` and `role_null` (same
codes as `role`; log-degree split times purity test against the fixed-topology
max-entropy signed null). With `null_lambda_reps > 1` they emit
`lambda_1_null_mean` and `lambda_1_null_z`.

`beta` is not scale-invariant: the entry threshold of a block grows with its
size (thesis D14), so large networks need `beta` of order `1/n`
(see `docs/validation-roles.md`).

`axis_roles` runs per period on the active nodes (degree > 0). The axis is the
leading eigenvector of the signed adjacency (largest algebraic eigenvalue),
sides are `sgn(u)`, and `p_norm` uses the unweighted sign matrix whatever
`weighted` is. `role` codes: 1 organizer, 2 disputed, 3 loyal_periphery,
4 marginal (median thresholds on degree and `p_norm` among eligible nodes, as
in the thesis). Parity with the thesis code is tested in
`julia/SignedRoles/test/parity.jl`.

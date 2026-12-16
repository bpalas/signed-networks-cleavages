using SignedRoles
using SparseArrays, Statistics, Random, Printf

length(ARGS) >= 2 || error("usage: julia --project=julia/SignedRoles julia/axis_count.jl <out.csv> <network.edges.arrow>...")

const M = parse(Int, get(ENV, "AXES_MAX", "8"))
const REPS = parse(Int, get(ENV, "AXES_REPS", "50"))
# Calibrated in docs/power-and-axes.md: with no planted axis the ratio
# lambda_obs / median(lambda_null) never exceeded 1.041 in 487 synthetic networks.
const EFFECT = parse(Float64, get(ENV, "AXES_EFFECT", "1.05"))

# Number of axes: leading positions k where the observed k-th eigenvalue exceeds
# the 95th percentile of the null k-th eigenvalue and its median by EFFECT.
function count_axes(A)
    obs, samples, null = null_samples(B -> top_eigenvalues(B, M), A, REPS; rng = Random.Xoshiro(42))
    sims = reduce(hcat, [s[1:length(obs)] for s in samples])
    q95 = [quantile(sims[k, :], 0.95) for k in eachindex(obs)]
    med = [median(sims[k, :]) for k in eachindex(obs)]
    passes = [obs[k] > q95[k] && obs[k] >= EFFECT * med[k] for k in eachindex(obs)]
    axes = something(findfirst(!, passes), length(obs) + 1) - 1
    raw_axes = something(findfirst(k -> obs[k] <= q95[k], eachindex(obs)), length(obs) + 1) - 1
    return obs, q95, med, axes, raw_axes, free_fraction(null)
end

open(ARGS[1], "w") do io
    println(io, "network_id,t,n,null_free_edges,axes,groups,axes_no_effect,lambda_obs,lambda_null_q95,lambda_null_median")
    each_period(ARGS[2:end]) do net, period, A
        obs, q95, med, axes, raw_axes, free = count_axes(A)
        @printf(io, "%s,%d,%d,%.4f,%d,%d,%d,%s,%s,%s\n", net.network_id, period, size(A, 1), free, axes,
                axes + 1, raw_axes, join(round.(obs; digits = 3), ";"), join(round.(q95; digits = 3), ";"),
                join(round.(med; digits = 3), ";"))
    end
end

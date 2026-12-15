using SignedRoles
using SparseArrays, Statistics, Random, LinearAlgebra, KrylovKit, Printf

length(ARGS) >= 2 || error("usage: julia --project=julia/SignedRoles julia/axis_count.jl <out.csv> <network.edges.arrow>...")

const M = parse(Int, get(ENV, "AXES_MAX", "8"))
const REPS = parse(Int, get(ENV, "AXES_REPS", "50"))
# Calibrated in docs/power-and-axes.md: with no planted axis the ratio
# lambda_obs / median(lambda_null) never exceeded 1.041 in 487 synthetic networks.
const EFFECT = parse(Float64, get(ENV, "AXES_EFFECT", "1.05"))

function top_eigenvalues(A, m)
    n = size(A, 1)
    m = min(m, n - 1)
    n <= 2000 && return reverse(eigvals(Symmetric(Matrix(A))))[1:m]
    vals, _, info = eigsolve(A, randn(Random.Xoshiro(0), n), m, :LR;
        issymmetric = true, tol = 1e-8, krylovdim = max(4m, 40), maxiter = 500)
    info.converged >= m || error("eigsolve converged $(info.converged) of $m")
    return sort(real.(vals[1:m]); rev = true)
end

# Number of axes: leading positions k where the observed k-th eigenvalue exceeds
# the 95th percentile of the null k-th eigenvalue and its median by EFFECT.
function count_axes(A, rng)
    obs = top_eigenvalues(A, M)
    null = fit_signed_null(A)
    sims = reduce(hcat, [top_eigenvalues(sample_signs(null, rng), length(obs)) for _ in 1:REPS])
    q95 = [quantile(sims[k, :], 0.95) for k in eachindex(obs)]
    med = [median(sims[k, :]) for k in eachindex(obs)]
    passes = [obs[k] > q95[k] && obs[k] >= EFFECT * med[k] for k in eachindex(obs)]
    axes = something(findfirst(!, passes), length(obs) + 1) - 1
    raw_axes = something(findfirst(k -> obs[k] <= q95[k], eachindex(obs)), length(obs) + 1) - 1
    return obs, q95, med, axes, raw_axes, mean(0.001 .< nonzeros(null.q) .< 0.999)
end

open(ARGS[1], "w") do io
    println(io, "network_id,t,n,null_free_edges,axes,groups,axes_no_effect,lambda_obs,lambda_null_q95,lambda_null_median")
    for path in ARGS[2:end]
        net = load_network(path)
        for period in periods(net)
            A = active_graph(SignedRoles.slice(net, period)).signs
            obs, q95, med, axes, raw_axes, free = count_axes(A, Random.Xoshiro(42))
            @printf(io, "%s,%d,%d,%.4f,%d,%d,%d,%s,%s,%s\n", net.network_id, period, size(A, 1), free, axes,
                    axes + 1, raw_axes, join(round.(obs; digits = 3), ";"), join(round.(q95; digits = 3), ";"),
                    join(round.(med; digits = 3), ";"))
        end
        println("done ", path); flush(stdout)
    end
end

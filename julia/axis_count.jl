using SignedRoles
using SparseArrays, Statistics, Random, LinearAlgebra, KrylovKit, Printf

length(ARGS) >= 2 || error("usage: julia --project=julia/SignedRoles julia/axis_count.jl <out.csv> <network.edges.arrow>...")

const M = parse(Int, get(ENV, "AXES_MAX", "8"))
const REPS = parse(Int, get(ENV, "AXES_REPS", "50"))

function top_eigenvalues(A, m)
    n = size(A, 1)
    m = min(m, n - 1)
    n <= 2000 && return reverse(eigvals(Symmetric(Matrix(A))))[1:m]
    vals, _, info = eigsolve(A, randn(Random.Xoshiro(0), n), m, :LR;
        issymmetric = true, tol = 1e-8, krylovdim = max(4m, 40), maxiter = 500)
    info.converged >= m || error("eigsolve converged $(info.converged) of $m")
    return sort(real.(vals[1:m]); rev = true)
end

# Number of significant axes: leading positions k where the observed k-th
# eigenvalue exceeds the 95th percentile of the null k-th eigenvalue.
function count_axes(A, rng)
    obs = top_eigenvalues(A, M)
    null = fit_signed_null(A)
    sims = reduce(hcat, [top_eigenvalues(sample_signs(null, rng), length(obs)) for _ in 1:REPS])
    q95 = [quantile(sims[k, :], 0.95) for k in eachindex(obs)]
    axes = something(findfirst(k -> obs[k] <= q95[k], eachindex(obs)), length(obs) + 1) - 1
    return obs, q95, axes, mean(0.001 .< nonzeros(null.q) .< 0.999)
end

open(ARGS[1], "w") do io
    println(io, "network_id,t,n,null_free_edges,axes,groups,lambda_obs,lambda_null_q95")
    for path in ARGS[2:end]
        net = load_network(path)
        for period in periods(net)
            A = active_graph(SignedRoles.slice(net, period)).signs
            obs, q95, axes, free = count_axes(A, Random.Xoshiro(42))
            @printf(io, "%s,%d,%d,%.4f,%d,%d,%s,%s\n", net.network_id, period, size(A, 1), free, axes, axes + 1,
                    join(round.(obs; digits = 3), ";"), join(round.(q95; digits = 3), ";"))
        end
        println("done ", path); flush(stdout)
    end
end

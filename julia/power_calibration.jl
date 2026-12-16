using SignedRoles
using SparseArrays, Statistics, Random, LinearAlgebra, Printf

length(ARGS) == 1 || error("usage: julia -t auto --project=julia/SignedRoles julia/power_calibration.jl <out.csv>")

const N = parse(Int, get(ENV, "CAL_N", "400"))
const REPS = parse(Int, get(ENV, "CAL_REPS", "10"))
const NULL_REPS = parse(Int, get(ENV, "CAL_NULL_REPS", "50"))
const DEGREES = (4, 8, 16, 32)
const NOISE_NEG = (0.03, 0.1, 0.25, 0.5)
const STRENGTHS = (0.0, 0.3, 0.5, 0.7)
const SHARES = (0.5, 0.85)

function measure(A, rng)
    lambda_1, samples, null = null_samples(B -> leading_eigen(B)[1], A, NULL_REPS; rng)
    mu, sd = mean(samples), std(samples)
    return (n = size(A, 1), l = nnz(A) ÷ 2, neg = mean(nonzeros(A) .< 0),
            free = free_fraction(null), pinned = pinned_fraction(null),
            ratio = lambda_1 / mu, z = sd > 0 ? (lambda_1 - mu) / sd : NaN,
            p = (1 + count(>=(lambda_1), samples)) / (1 + NULL_REPS), err = null.max_error)
end

BLAS.set_num_threads(1)
cells = vec(collect(Iterators.product(DEGREES, NOISE_NEG, STRENGTHS, SHARES, 1:REPS)))
rows = Vector{String}(undef, length(cells))
Threads.@threads for k in eachindex(cells)
    d, noise, beta, share, rep = cells[k]
    rng = Random.Xoshiro(hash((d, noise, beta, share, rep)))
    m = measure(first(planted_signed(rng, N, d, noise, beta, share)), rng)
    rows[k] = join((d, noise, beta, share, rep, m.n, m.l, m.neg, m.free, m.pinned, m.ratio, m.z, m.p, m.err), ",")
end
open(ARGS[1], "w") do io
    println(io, "mean_degree,noise_neg,beta,share,rep,n,l,fraction_negative,null_free_edges,null_pinned_nodes,lambda_ratio,lambda_z,lambda_p,null_fit_error")
    foreach(r -> println(io, r), rows)
end
println("wrote ", ARGS[1], " (", length(rows), " networks)")

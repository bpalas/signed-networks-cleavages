using SignedRoles
using SparseArrays, Statistics, Random, LinearAlgebra, Printf

length(ARGS) == 1 || error("usage: julia -t auto --project=julia/SignedRoles julia/power_calibration.jl <out.csv>")

const N = parse(Int, get(ENV, "CAL_N", "400"))
const REPS = parse(Int, get(ENV, "CAL_REPS", "10"))
const NULL_REPS = parse(Int, get(ENV, "CAL_NULL_REPS", "50"))
const DEGREES = (3, 6, 12, 24)
const NOISE_NEG = (0.03, 0.1, 0.25, 0.5)
const STRENGTHS = (0.0, 0.15, 0.3, 0.5)
const SHARES = (0.5, 0.85)

# Chung-Lu topology with heavy-tailed expected degrees; each edge carries the
# planted sign s_i s_j with probability beta, otherwise a random sign that is
# negative with probability noise_neg.
function planted(rng, n, mean_degree, noise_neg, beta, share)
    w = (1 .- rand(rng, n)) .^ (-1 / 2.5)
    w .*= mean_degree / mean(w)
    total = sum(w)
    side = [rand(rng) < share ? 1.0 : -1.0 for _ in 1:n]
    I, J, V = Int[], Int[], Float64[]
    for i in 1:n, j in i+1:n
        rand(rng) < min(1.0, w[i] * w[j] / total) || continue
        s = rand(rng) < beta ? side[i] * side[j] : (rand(rng) < noise_neg ? -1.0 : 1.0)
        push!(I, i, j); push!(J, j, i); push!(V, s, s)
    end
    A = sparse(I, J, V, n, n)
    keep = findall(>(0), vec(sum(abs.(A); dims = 2)))
    return A[keep, keep]
end

function measure(A, rng)
    null = fit_signed_null(A)
    q = nonzeros(null.q)
    lambda_1 = leading_eigen(A)[1]
    samples = [leading_eigen(sample_signs(null, rng))[1] for _ in 1:NULL_REPS]
    mu, sd = mean(samples), std(samples)
    return (n = size(A, 1), l = nnz(A) ÷ 2, neg = mean(nonzeros(A) .< 0),
            free = mean(0.001 .< q .< 0.999), pinned = mean(isinf.(null.x) .| iszero.(null.x)),
            ratio = lambda_1 / mu, z = sd > 0 ? (lambda_1 - mu) / sd : NaN,
            p = (1 + count(>=(lambda_1), samples)) / (1 + NULL_REPS), err = null.max_error)
end

BLAS.set_num_threads(1)
cells = vec(collect(Iterators.product(DEGREES, NOISE_NEG, STRENGTHS, SHARES, 1:REPS)))
rows = Vector{String}(undef, length(cells))
Threads.@threads for k in eachindex(cells)
    d, noise, beta, share, rep = cells[k]
    rng = Random.Xoshiro(hash((d, noise, beta, share, rep)))
    m = measure(planted(rng, N, d, noise, beta, share), rng)
    rows[k] = join((d, noise, beta, share, rep, m.n, m.l, m.neg, m.free, m.pinned, m.ratio, m.z, m.p, m.err), ",")
end
open(ARGS[1], "w") do io
    println(io, "mean_degree,noise_neg,beta,share,rep,n,l,fraction_negative,null_free_edges,null_pinned_nodes,lambda_ratio,lambda_z,lambda_p,null_fit_error")
    foreach(r -> println(io, r), rows)
end
println("wrote ", ARGS[1], " (", length(rows), " networks)")

using SignedRoles
using SparseArrays, Statistics, Random, LinearAlgebra, KrylovKit, Printf

length(ARGS) >= 2 || error("usage: julia --project=julia/SignedRoles julia/cleavage_profile.jl <out.csv> <network.edges.arrow>...")

const REPS = parse(Int, get(ENV, "PROFILE_REPS", "20"))
const REPS_LARGE = parse(Int, get(ENV, "PROFILE_REPS_LARGE", "5"))
const LARGE = 20_000

function top2(A)
    n = size(A, 1)
    if n <= 2000
        F = eigen(Symmetric(Matrix(A)))
        return F.values[end], F.values[end-1], F.vectors[:, end], F.vectors[:, end-1]
    end
    vals, vecs, info = eigsolve(A, randn(Random.Xoshiro(0), n), 2, :LR;
        issymmetric = true, tol = 1e-8, krylovdim = 60, maxiter = 500)
    info.converged >= 2 || error("eigsolve converged $(info.converged) of 2")
    return real(vals[1]), real(vals[2]), real.(vecs[1]), real.(vecs[2])
end

function bimodality(x)
    n = length(x)
    n < 4 && return NaN
    z = (x .- mean(x)) ./ std(x)
    g = mean(z .^ 3)
    k = mean(z .^ 4) - 3
    return (g^2 + 1) / (k + 3 * (n - 1)^2 / ((n - 2) * (n - 3)))
end

function ranks(x)
    r = zeros(length(x))
    r[sortperm(x)] .= 1:length(x)
    return r
end

spearman(x, y) = cor(ranks(x), ranks(y))

two_way(mass_a, mass_b) = (t = mass_a + mass_b; t <= 0 ? NaN : 2 * min(mass_a, mass_b) / t)

function profile(A)
    n = size(A, 1)
    l1, l2, u1, u2 = top2(A)
    u1 ./= norm(u1)
    u2 ./= norm(u2)
    side = u1 .>= 0
    plus_mass = sum(abs2, u1[side])
    rows, vals = rowvals(A), nonzeros(A)
    neg_within = neg_across = pos_within = pos_across = 0
    degree = zeros(n)
    for j in 1:n, idx in nzrange(A, j)
        i = rows[idx]
        degree[j] += 1
        i < j || continue
        across = side[i] != side[j]
        if vals[idx] < 0
            across ? (neg_across += 1) : (neg_within += 1)
        else
            across ? (pos_across += 1) : (pos_within += 1)
        end
    end
    m = neg_within + neg_across + pos_within + pos_across
    neg = neg_within + neg_across
    pos = pos_within + pos_across
    w2 = abs2.(u2)
    split_plus = two_way(sum(w2[side .& (u2 .>= 0)]), sum(w2[side .& (u2 .< 0)]))
    split_minus = two_way(sum(w2[.!side .& (u2 .>= 0)]), sum(w2[.!side .& (u2 .< 0)]))
    return (
        lambda1 = l1,
        lambda2 = l2,
        balance = 2 * min(plus_mass, 1 - plus_mass),
        coverage = 1 / sum(u1 .^ 4) / n,
        bimodality = bimodality(u1),
        neg_across = neg == 0 ? NaN : neg_across / neg,
        pos_within = pos == 0 ? NaN : pos_within / pos,
        cross_edges = (neg_across + pos_across) / m,
        frustration = (neg_within + pos_across) / m,
        hub_corr = spearman(abs.(u1), degree),
        u2_spread = two_way(sum(w2[side]), sum(w2[.!side])),
        u2_split = (sum(w2[side]) * split_plus + sum(w2[.!side]) * split_minus) / sum(w2),
    )
end

const FIELDS = (:lambda1, :lambda2, :balance, :coverage, :bimodality, :neg_across, :pos_within,
    :cross_edges, :frustration, :hub_corr, :u2_spread, :u2_split)

fmt(x) = isnan(x) ? "NaN" : @sprintf("%.4f", x)

open(ARGS[1], "w") do io
    header = ["network_id", "t", "n", "m", "neg_share", "reps"]
    for f in FIELDS
        push!(header, "$(f)_obs", "$(f)_null_mean", "$(f)_null_sd")
    end
    println(io, join(header, ","))
    for path in ARGS[2:end]
        net = load_network(path)
        for period in periods(net)
            A = active_graph(SignedRoles.slice(net, period)).signs
            n = size(A, 1)
            n < 4 && continue
            obs = profile(A)
            null = fit_signed_null(A)
            rng = Random.Xoshiro(7)
            reps = n > LARGE ? REPS_LARGE : REPS
            sims = [profile(sample_signs(null, rng)) for _ in 1:reps]
            neg_share = count(<(0), nonzeros(A)) / nnz(A)
            row = [net.network_id, string(period), string(n), string(nnz(A) ÷ 2), fmt(neg_share), string(reps)]
            for f in FIELDS
                s = [getfield(x, f) for x in sims]
                s = s[.!isnan.(s)]
                push!(row, fmt(getfield(obs, f)), isempty(s) ? "NaN" : fmt(mean(s)), length(s) < 2 ? "NaN" : fmt(std(s)))
            end
            println(io, join(row, ","))
            flush(io)
        end
        println("done ", path); flush(stdout)
    end
end

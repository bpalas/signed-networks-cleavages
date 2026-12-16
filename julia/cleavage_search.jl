using SignedRoles
using SparseArrays, Statistics, Random, LinearAlgebra, KrylovKit, Printf

length(ARGS) >= 2 || error("usage: julia --project=julia/SignedRoles julia/cleavage_search.jl <out.csv> <network.edges.arrow>...")

const OPERATOR = get(ENV, "SEARCH_OPERATOR", "regularized")
const REPS_SMALL = parse(Int, get(ENV, "SEARCH_REPS_SMALL", "50"))
const REPS_MID = parse(Int, get(ENV, "SEARCH_REPS_MID", "20"))
const REPS_LARGE = parse(Int, get(ENV, "SEARCH_REPS_LARGE", "5"))
const DENSE_MAX = 2000
const LARGE = 20_000

# Degree-regularized normalization (tau = mean degree) keeps the leading
# eigenvector from localizing on hubs in sparse heterogeneous graphs.
# The extent clause reads the degree-corrected loading s .* u, which is flat
# across a planted bipartition even when degrees are heterogeneous.
function operator(A::SparseMatrixCSC{Float64,Int})
    n = size(A, 1)
    OPERATOR == "adjacency" && return A, ones(n)
    d = vec(sum(abs, A; dims = 2))
    s = 1 ./ sqrt.(d .+ mean(d))
    return Diagonal(s) * A * Diagonal(s), s
end

function krylov_leading(M, n)
    vals, vecs, info = eigsolve(M, randn(Random.Xoshiro(0), n), 1, :LR;
        issymmetric = true, tol = 1e-8, krylovdim = min(60, n), maxiter = 500)
    info.converged >= 1 || error("eigsolve did not converge")
    return real(vals[1]), real.(vecs[1])
end

function leading(M, n)
    n > DENSE_MAX && return krylov_leading(M, n)
    try
        F = eigen(Symmetric(Matrix(M)))
        return F.values[end], F.vectors[:, end]
    catch err
        err isa LinearAlgebra.LAPACKException || rethrow()
        return krylov_leading(M, n)
    end
end

function clauses(A::SparseMatrixCSC{Float64,Int})
    n = size(A, 1)
    M, scale = operator(A)
    l1, u = leading(M, n)
    u ./= norm(u)
    loading = scale .* u
    loading ./= norm(loading)
    side = u .>= 0
    plus_mass = sum(abs2, u[side])
    rows, vals = rowvals(A), nonzeros(A)
    frustrated = m = 0
    for j in 1:n, idx in nzrange(A, j)
        i = rows[idx]
        i < j || continue
        m += 1
        frustrated += (vals[idx] < 0) == (side[i] == side[j])
    end
    return (
        lambda1 = l1,
        balance = 2 * min(plus_mass, 1 - plus_mass),
        coverage = 1 / sum(loading .^ 4) / n,
        frustration = frustrated / m,
    )
end

const FIELDS = (:lambda1, :balance, :coverage, :frustration)

fmt(x) = isnan(x) ? "NaN" : @sprintf("%.5f", x)

open(ARGS[1], "w") do io
    header = ["network_id", "t", "n", "m", "neg_share", "null_free_edges", "operator", "reps"]
    for f in FIELDS
        push!(header, "$(f)_obs", "$(f)_null_mean", "$(f)_null_sd", "$(f)_null_min", "$(f)_null_max")
    end
    println(io, join(header, ","))
    for path in ARGS[2:end]
        net = load_network(path)
        for period in periods(net)
            A = active_graph(SignedRoles.slice(net, period)).signs
            n = size(A, 1)
            n < 4 && continue
            obs = clauses(A)
            null = fit_signed_null(A)
            free = mean(0.001 .< nonzeros(null.q) .< 0.999)
            reps = n > LARGE ? REPS_LARGE : n > DENSE_MAX ? REPS_MID : REPS_SMALL
            rng = Random.Xoshiro(7)
            sims = [clauses(sample_signs(null, rng)) for _ in 1:reps]
            neg_share = count(<(0), nonzeros(A)) / nnz(A)
            row = [net.network_id, string(period), string(n), string(nnz(A) ÷ 2), fmt(neg_share), fmt(free),
                   OPERATOR, string(reps)]
            for f in FIELDS
                s = [getfield(x, f) for x in sims]
                push!(row, fmt(getfield(obs, f)), fmt(mean(s)), fmt(std(s)), fmt(minimum(s)), fmt(maximum(s)))
            end
            println(io, join(row, ","))
            flush(io)
        end
        println("done ", path); flush(stdout)
    end
end

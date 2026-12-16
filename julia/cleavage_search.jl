using SignedRoles
using SparseArrays, Statistics, Printf

length(ARGS) >= 2 || error("usage: julia --project=julia/SignedRoles julia/cleavage_search.jl <out.csv> <network.edges.arrow>...")

const KIND = Symbol(get(ENV, "SEARCH_OPERATOR", "regularized"))
const REPS_SMALL = parse(Int, get(ENV, "SEARCH_REPS_SMALL", "50"))
const REPS_MID = parse(Int, get(ENV, "SEARCH_REPS_MID", "20"))
const REPS_LARGE = parse(Int, get(ENV, "SEARCH_REPS_LARGE", "5"))
const FIELDS = (:lambda1, :balance, :coverage, :frustration)

reps_for(n) = n > 20_000 ? REPS_LARGE : n > 2000 ? REPS_MID : REPS_SMALL
fmt(x) = isnan(x) ? "NaN" : @sprintf("%.5f", x)

open(ARGS[1], "w") do io
    header = ["network_id", "t", "n", "m", "neg_share", "null_free_edges", "operator", "reps"]
    for f in FIELDS
        push!(header, "$(f)_obs", "$(f)_null_mean", "$(f)_null_sd", "$(f)_null_min", "$(f)_null_max")
    end
    println(io, join(header, ","))
    each_period(ARGS[2:end]) do net, period, A
        n = size(A, 1)
        n < 4 && return
        reps = reps_for(n)
        obs, sims, null = null_samples(B -> cleavage_clauses(B; kind = KIND), A, reps)
        row = [net.network_id, string(period), string(n), string(nnz(A) ÷ 2),
               fmt(count(<(0), nonzeros(A)) / nnz(A)), fmt(free_fraction(null)), string(KIND), string(reps)]
        for f in FIELDS
            s = [getfield(x, f) for x in sims]
            push!(row, fmt(getfield(obs, f)), fmt(mean(s)), fmt(std(s)), fmt(minimum(s)), fmt(maximum(s)))
        end
        println(io, join(row, ","))
        flush(io)
    end
end

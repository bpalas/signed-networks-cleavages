using SignedRoles
using SparseArrays, Statistics, Printf

length(ARGS) >= 2 || error("usage: julia --project=julia/SignedRoles julia/cleavage_profile.jl <out.csv> <network.edges.arrow>...")

const REPS = parse(Int, get(ENV, "PROFILE_REPS", "20"))
const REPS_LARGE = parse(Int, get(ENV, "PROFILE_REPS_LARGE", "5"))
const FIELDS = (:lambda1, :lambda2, :balance, :coverage, :bimodality, :neg_across, :pos_within,
    :cross_edges, :frustration, :hub_corr, :u2_spread, :u2_split)

fmt(x) = isnan(x) ? "NaN" : @sprintf("%.4f", x)

open(ARGS[1], "w") do io
    header = ["network_id", "t", "n", "m", "neg_share", "reps"]
    for f in FIELDS
        push!(header, "$(f)_obs", "$(f)_null_mean", "$(f)_null_sd")
    end
    println(io, join(header, ","))
    each_period(ARGS[2:end]) do net, period, A
        n = size(A, 1)
        n < 4 && return
        reps = n > 20_000 ? REPS_LARGE : REPS
        obs, sims, _ = null_samples(cleavage_profile, A, reps)
        row = [net.network_id, string(period), string(n), string(nnz(A) ÷ 2),
               fmt(count(<(0), nonzeros(A)) / nnz(A)), string(reps)]
        for f in FIELDS
            s = filter(!isnan, [getfield(x, f) for x in sims])
            push!(row, fmt(getfield(obs, f)), isempty(s) ? "NaN" : fmt(mean(s)), length(s) < 2 ? "NaN" : fmt(std(s)))
        end
        println(io, join(row, ","))
        flush(io)
    end
end

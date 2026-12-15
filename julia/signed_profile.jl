using SignedRoles
using SparseArrays, Statistics, Random, Printf

const USAGE = "usage: julia --project=julia/SignedRoles julia/signed_profile.jl <out.csv> <network.edges.arrow>..."
length(ARGS) >= 2 || error(USAGE)

const REPS = parse(Int, get(ENV, "PROFILE_REPS", "1000"))
const LAMBDA_REPS = parse(Int, get(ENV, "PROFILE_LAMBDA_REPS", "200"))

function lambda_null(null, rng)
    samples = [leading_eigen(sample_signs(null, rng))[1] for _ in 1:LAMBDA_REPS]
    return mean(samples), std(samples)
end

function profile(net, period)
    graph = active_graph(SignedRoles.slice(net, period))
    A = graph.signs
    vals = nonzeros(A)
    lambda_1, lambda_2, _ = leading_eigen(A)
    row = Dict{String,Any}(
        "network_id" => net.network_id, "t" => period, "n" => size(A, 1),
        "l" => nnz(A) ÷ 2, "l_pos" => count(>(0), vals) ÷ 2, "l_neg" => count(<(0), vals) ÷ 2,
        "kappa" => kappa(lambda_1, lambda_2), "lambda_1" => lambda_1,
    )
    for (name, null) in (("srgm_ft", global_sign_null(A)), ("scm_ft", fit_signed_null(A)))
        if name == "scm_ft"
            q = nonzeros(null.q)
            row["null_fit_error"] = null.max_error
            row["null_free_edges"] = mean(0.001 .< q .< 0.999)
            row["null_pinned_nodes"] = mean(isinf.(null.x) .| iszero.(null.x))
        end
        tri = triangle_zscores(null; reps = REPS, seed = 1)
        for (k, z) in pairs(tri.z)
            row["z_$(k)_$(name)"] = z
        end
        mu, sd = lambda_null(null, Random.Xoshiro(42))
        row["lambda_ratio_$(name)"] = lambda_1 / mu
        row["lambda_z_$(name)"] = (lambda_1 - mu) / sd
    end
    row["triangles"] = sum(triangle_counts(A))
    return row
end

rows = Dict{String,Any}[]
for path in ARGS[2:end]
    net = load_network(path)
    for period in periods(net)
        push!(rows, profile(net, period))
        @printf("%s t=%d done\n", net.network_id, period)
    end
end
columns = sort!(collect(union(keys.(rows)...)))
open(ARGS[1], "w") do io
    println(io, join(columns, ","))
    for row in rows
        println(io, join((string(get(row, c, "")) for c in columns), ","))
    end
end
println("wrote ", ARGS[1])

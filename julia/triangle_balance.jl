using SignedRoles
using SparseArrays, Statistics, Printf

length(ARGS) >= 2 || error("usage: julia --project=julia/SignedRoles julia/triangle_balance.jl <out.csv> <network.edges.arrow>...")

# Triangles listed once each by orienting every edge toward the endpoint of
# higher degree rank (forward algorithm, O(m^1.5)). For each triangle it sums
# the observed sign product and its expectation under the SCM null, where an
# edge's mean sign is 2q - 1 and edges are independent.
function triangle_stats(A::SparseMatrixCSC, M::SparseMatrixCSC)
    n = size(A, 1)
    deg = [length(nzrange(A, j)) for j in 1:n]
    rank = invperm(sortperm(collect(zip(deg, 1:n))))
    rows = rowvals(A)
    avals, mvals = nonzeros(A), nonzeros(M)
    out_nodes = [Int[] for _ in 1:n]
    out_sign = [Float64[] for _ in 1:n]
    out_mean = [Float64[] for _ in 1:n]
    for j in 1:n, idx in nzrange(A, j)
        i = rows[idx]
        if rank[i] < rank[j]
            push!(out_nodes[i], rank[j]); push!(out_sign[i], avals[idx]); push!(out_mean[i], mvals[idx])
        end
    end
    by_rank = invperm(rank)
    for i in 1:n
        p = sortperm(out_nodes[i])
        out_nodes[i] = out_nodes[i][p]; out_sign[i] = out_sign[i][p]; out_mean[i] = out_mean[i][p]
    end
    count, obs, expected = 0, 0.0, 0.0
    for u in 1:n
        nu, su, mu = out_nodes[u], out_sign[u], out_mean[u]
        for a in eachindex(nu)
            v = by_rank[nu[a]]
            nv, sv, mv = out_nodes[v], out_sign[v], out_mean[v]
            x, y = a + 1, 1
            while x <= length(nu) && y <= length(nv)
                if nu[x] == nv[y]
                    count += 1
                    obs += su[a] * su[x] * sv[y]
                    expected += mu[a] * mu[x] * mv[y]
                    x += 1; y += 1
                elseif nu[x] < nv[y]
                    x += 1
                else
                    y += 1
                end
            end
        end
    end
    return count, obs, expected
end

open(ARGS[1], "w") do io
    println(io, "network_id,t,n,l,triangles,triangle_sign_mean,triangle_sign_null,balanced_obs,balanced_null")
    for path in ARGS[2:end]
        net = load_network(path)
        for period in periods(net)
            A = active_graph(SignedRoles.slice(net, period)).signs
            null = fit_signed_null(A)
            M = copy(null.q)
            nonzeros(M) .= 2 .* nonzeros(M) .- 1
            c, o, e = triangle_stats(A, M)
            om, em = c > 0 ? (o / c, e / c) : (NaN, NaN)
            @printf(io, "%s,%d,%d,%d,%d,%.5f,%.5f,%.5f,%.5f\n", net.network_id, period, size(A, 1), nnz(A) ÷ 2,
                    c, om, em, (1 + om) / 2, (1 + em) / 2)
        end
        println("done ", path)
        flush(stdout)
    end
end

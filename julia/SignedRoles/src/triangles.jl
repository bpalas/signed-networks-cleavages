"""Mean triangle sign product of A and its expectation under the SCM-FT null,
where an edge's mean sign is 2q - 1 and edges are independent.

Triangles are listed once each by orienting every edge toward the endpoint of
higher degree rank (forward algorithm, O(m^1.5))."""
function triangle_balance(A::SparseMatrixCSC{Float64,Int}, null::SignedNull)
    M = copy(null.q)
    nonzeros(M) .= 2 .* nonzeros(M) .- 1
    count, obs, expected = _forward_triangles(A, M)
    return (triangles = count, sign_mean = count > 0 ? obs / count : NaN,
            sign_null = count > 0 ? expected / count : NaN)
end

function _forward_triangles(A::SparseMatrixCSC, M::SparseMatrixCSC)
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

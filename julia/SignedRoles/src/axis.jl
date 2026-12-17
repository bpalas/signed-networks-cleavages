const DENSE_LIMIT = 2000
const ROLE_CODES = Dict("organizer" => 1, "disputed" => 2, "loyal_periphery" => 3, "marginal" => 4)

struct ActiveGraph
    nodes::Vector{Int}
    signs::SparseMatrixCSC{Float64,Int}
    weighted::SparseMatrixCSC{Float64,Int}
end

function active_graph(net::SignedNetwork)
    nodes = sort!(unique!(vcat(net.u, net.v)))
    local_index = Dict(node => i for (i, node) in enumerate(nodes))
    iu = [local_index[x] for x in net.u]
    iv = [local_index[x] for x in net.v]
    n = length(nodes)
    s = Float64.(net.sign)
    signs = sparse(vcat(iu, iv), vcat(iv, iu), vcat(s, s), n, n)
    weighted = sparse(vcat(iu, iv), vcat(iv, iu), vcat(s .* net.weight, s .* net.weight), n, n)
    return ActiveGraph(nodes, signs, weighted)
end

const LEADING_DENSE_LIMIT = 100

function _dense_leading(A)
    n = size(A, 1)
    F = eigen(Symmetric(Matrix(A)))
    return F.values[end], n > 1 ? F.values[end-1] : NaN, F.vectors[:, end]
end

"""Krylov for the two leading pairs, a full decomposition only when it does
not converge (near-degenerate spectra of some permuted graphs)."""
function _krylov_leading(A)
    n = size(A, 1)
    vals, vecs, info = eigsolve(A, fill(1 / sqrt(n), n), 2, :LR;
        issymmetric = true, tol = 1e-10, krylovdim = 60, maxiter = 500)
    if info.converged < 2
        n <= DENSE_LIMIT || error("eigsolve did not converge ($(info.converged) of 2)")
        return _dense_leading(A)
    end
    return real(vals[1]), real(vals[2]), real.(vecs[1])
end

"""Two largest algebraic eigenvalues and the leading eigenvector.

The largest algebraic eigenvalue (not largest magnitude) is the one whose
eigenvector maximizes x'Ax, i.e. the conflict axis; |lambda_min| can exceed
lambda_1 in heterophilic graphs.
"""
function leading_eigen(A::AbstractMatrix{Float64})
    n = size(A, 1)
    lambda_1, lambda_2, u = n <= LEADING_DENSE_LIMIT ? _dense_leading(A) : _krylov_leading(A)
    u ./= norm(u)
    # Fix the arbitrary global sign so outputs are reproducible.
    u[argmax(abs.(u))] < 0 && (u .*= -1)
    return lambda_1, lambda_2, u
end

kappa(lambda_1, lambda_2) = lambda_1 <= 1e-12 ? NaN : 1 - max(lambda_2, 0.0) / lambda_1

sides(u) = Int8[x >= 0 ? 1 : -1 for x in u]

"""Alignment purity p_norm(i) = p(i)/g(i) with p(i) = x_i (A x)_i on the sign
matrix and g(i) the number of edges of i toward non-neutral nodes (thesis D4)."""
function plane_roles(signs::SparseMatrixCSC{Float64,Int}, x::AbstractVector{<:Integer}; min_deg::Int = 5)
    xf = Float64.(x)
    p = xf .* (signs * xf)
    nonzero = dropzeros(signs)
    nonzero.nzval .= 1.0
    degree = vec(sum(nonzero; dims = 2))
    g = nonzero * Float64.(x .!= 0)
    eligible = (x .!= 0) .& (g .>= 1) .& (degree .>= min_deg)
    p_norm = fill(NaN, length(x))
    p_norm[eligible] = p[eligible] ./ g[eligible]
    roles = fill("", length(x))
    if any(eligible)
        hi_deg = degree .>= median(degree[eligible])
        hi_pur = p_norm .>= median(p_norm[eligible])
        for i in findall(eligible)
            roles[i] = hi_deg[i] ? (hi_pur[i] ? "organizer" : "disputed") :
                       (hi_pur[i] ? "loyal_periphery" : "marginal")
        end
    end
    return (; p, g, degree, p_norm, roles, eligible)
end

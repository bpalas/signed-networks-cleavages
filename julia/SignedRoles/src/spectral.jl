"""Largest m algebraic eigenvalues, in decreasing order."""
function top_eigenvalues(A::AbstractMatrix{Float64}, m::Int)
    n = size(A, 1)
    m = min(m, n - 1)
    n <= DENSE_LIMIT && return reverse(eigvals(Symmetric(Matrix(A))))[1:m]
    vals, _, info = eigsolve(A, randn(Random.Xoshiro(0), n), m, :LR;
        issymmetric = true, tol = 1e-8, krylovdim = max(4m, 40), maxiter = 500)
    info.converged >= m || error("eigsolve converged $(info.converged) of $m")
    return sort(real.(vals[1:m]); rev = true)
end

function _krylov_top(M, n, k)
    vals, vecs, info = eigsolve(M, randn(Random.Xoshiro(0), n), k, :LR;
        issymmetric = true, tol = 1e-8, krylovdim = min(60, n), maxiter = 500)
    info.converged >= k || error("eigsolve converged $(info.converged) of $k")
    return real.(vals[1:k]), [real.(vecs[i]) for i in 1:k]
end

"""Top k algebraic eigenpairs. The dense path falls back to Krylov when LAPACK
fails to converge, which happens on some sampled null graphs."""
function top_eigenpairs(M::AbstractMatrix{Float64}, k::Int)
    n = size(M, 1)
    n > DENSE_LIMIT && return _krylov_top(M, n, k)
    try
        F = eigen(Symmetric(Matrix(M)))
        return [F.values[end-i+1] for i in 1:k], [F.vectors[:, end-i+1] for i in 1:k]
    catch err
        err isa LinearAlgebra.LAPACKException || rethrow()
        return _krylov_top(M, n, k)
    end
end

"""Degree-regularized normalized signed adjacency (tau = mean degree) and the
row scale s, so that s .* u is the degree-corrected loading of an eigenvector u.
Regularization keeps the leading eigenvector from localizing on hubs in sparse
heterogeneous graphs."""
function regularized_operator(A::SparseMatrixCSC{Float64,Int})
    d = vec(sum(abs, A; dims = 2))
    s = 1 ./ sqrt.(d .+ mean(d))
    return Diagonal(s) * A * Diagonal(s), s
end

operator(A::SparseMatrixCSC{Float64,Int}, kind::Symbol) =
    kind === :adjacency ? (A, ones(size(A, 1))) :
    kind === :regularized ? regularized_operator(A) :
    error("operator must be :adjacency or :regularized")

"""Twice the eigenvector mass on the smaller side: 1 for two equal camps, 0
for one group against nothing."""
side_balance(u, side) = (m = sum(abs2, u[side]) / sum(abs2, u); 2 * min(m, 1 - m))

participation(u) = 1 / sum((u ./ norm(u)) .^ 4) / length(u)

"""Counts of positive and negative edges within and across a bipartition,
each undirected edge once."""
function edge_split(A::SparseMatrixCSC{Float64,Int}, side::AbstractVector{Bool})
    rows, vals = rowvals(A), nonzeros(A)
    neg_within = neg_across = pos_within = pos_across = 0
    for j in 1:size(A, 1), idx in nzrange(A, j)
        i = rows[idx]
        i < j || continue
        across = side[i] != side[j]
        if vals[idx] < 0
            across ? (neg_across += 1) : (neg_within += 1)
        else
            across ? (pos_across += 1) : (pos_within += 1)
        end
    end
    return (; neg_within, neg_across, pos_within, pos_across)
end

frustration(c) = (c.neg_within + c.pos_across) / (c.neg_within + c.neg_across + c.pos_within + c.pos_across)

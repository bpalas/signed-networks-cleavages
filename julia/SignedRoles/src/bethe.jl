# Signed Bethe Hessian H(r) = (r^2 - 1) I - r A + D (Saade, Krzakala and
# Zdeborova 2014; signed form as in the censored block model), with D the
# unsigned degrees and r = sqrt(<d^2>/<d> - 1). Its eigenvectors do not
# localize on hubs the way those of A do; negative eigenvalues flag
# detectable block structure.

function bethe_radius(A::SparseMatrixCSC)
    d = vec(sum(abs.(A); dims = 2))
    return sqrt(max(mean(d .^ 2) / mean(d) - 1, 1e-9))
end

function bethe_hessian(A::SparseMatrixCSC{Float64,Int}; r = bethe_radius(A))
    d = vec(sum(abs.(A); dims = 2))
    return spdiagm(0 => d .+ (r^2 - 1)) - r * A
end

"""The `k` smallest eigenpairs of the signed Bethe Hessian (ascending)."""
function bethe_smallest(A::SparseMatrixCSC{Float64,Int}; k = 1, r = bethe_radius(A))
    H = bethe_hessian(A; r)
    n = size(H, 1)
    if n <= 2000
        F = eigen(Symmetric(Matrix(H)))
        return F.values[1:k], F.vectors[:, 1:k]
    end
    vals, vecs, info = eigsolve(H, rand(Xoshiro(0), n), k, :SR;
        issymmetric = true, tol = 1e-8, krylovdim = max(60, 3k))
    info.converged >= k || @warn "Bethe Hessian: $(info.converged) of $k eigenpairs converged"
    order = sortperm(vals[1:k])
    return vals[1:k][order], reduce(hcat, vecs[1:k][order])
end

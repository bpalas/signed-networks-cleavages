"""Statistics behind the four cleavage clauses (docs/cleavage-search.md): the
leading eigenvalue of the chosen operator, the symmetry and extent of its
eigenvector, and the frustration of the sign partition it induces."""
function cleavage_clauses(A::SparseMatrixCSC{Float64,Int}; kind::Symbol = :regularized)
    M, scale = operator(A, kind)
    vals, vecs = top_eigenpairs(M, 1)
    u = vecs[1] ./ norm(vecs[1])
    side = u .>= 0
    return (
        lambda1 = vals[1],
        balance = side_balance(u, side),
        coverage = participation(scale .* u),
        frustration = frustration(edge_split(A, side)),
    )
end

function bimodality(x)
    n = length(x)
    n < 4 && return NaN
    z = (x .- mean(x)) ./ std(x)
    g = mean(z .^ 3)
    k = mean(z .^ 4) - 3
    return (g^2 + 1) / (k + 3 * (n - 1)^2 / ((n - 2) * (n - 3)))
end

function _ranks(x)
    r = zeros(length(x))
    r[sortperm(x)] .= 1:length(x)
    return r
end

spearman(x, y) = cor(_ranks(x), _ranks(y))

_two_way(a, b) = (t = a + b; t <= 0 ? NaN : 2 * min(a, b) / t)

"""Shape descriptors of the leading axis of A (docs/cleavage-profile.md)."""
function cleavage_profile(A::SparseMatrixCSC{Float64,Int})
    vals, vecs = top_eigenpairs(A, 2)
    u1, u2 = vecs[1] ./ norm(vecs[1]), vecs[2] ./ norm(vecs[2])
    side = u1 .>= 0
    c = edge_split(A, side)
    m = c.neg_within + c.neg_across + c.pos_within + c.pos_across
    neg, pos = c.neg_within + c.neg_across, c.pos_within + c.pos_across
    degree = [length(nzrange(A, j)) for j in 1:size(A, 1)]
    w2 = abs2.(u2)
    split_plus = _two_way(sum(w2[side .& (u2 .>= 0)]), sum(w2[side .& (u2 .< 0)]))
    split_minus = _two_way(sum(w2[.!side .& (u2 .>= 0)]), sum(w2[.!side .& (u2 .< 0)]))
    return (
        lambda1 = vals[1],
        lambda2 = vals[2],
        balance = side_balance(u1, side),
        coverage = participation(u1),
        bimodality = bimodality(u1),
        neg_across = neg == 0 ? NaN : c.neg_across / neg,
        pos_within = pos == 0 ? NaN : c.pos_within / pos,
        cross_edges = (c.neg_across + c.pos_across) / m,
        frustration = frustration(c),
        hub_corr = spearman(abs.(u1), degree),
        u2_spread = _two_way(sum(w2[side]), sum(w2[.!side])),
        u2_split = (sum(w2[side]) * split_plus + sum(w2[.!side]) * split_minus) / sum(w2),
    )
end

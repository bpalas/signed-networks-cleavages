# Maximum-entropy signed null with fixed topology: every observed edge keeps its
# place and independently draws sign + with probability
#   q_ij = x_i x_j / (1 + x_i x_j),
# with x chosen so that each node keeps its observed positive degree in
# expectation (sum_j q_ij = k_i^+). This is the fixed-topology signed
# configuration model of the maximum-entropy family used by Gallo et al. (2024)
# and the STP model of Hao et al. (2024) to test structural balance.

struct SignedNull
    signs::SparseMatrixCSC{Float64,Int}
    q::SparseMatrixCSC{Float64,Int}
    x::Vector{Float64}
    twin::Vector{Int}
    max_error::Float64
    iterations::Int
end

"""For each stored entry (i, j), the storage index of its mirror (j, i)."""
function mirror_index(A::SparseMatrixCSC)
    rows = rowvals(A)
    twin = zeros(Int, nnz(A))
    for j in 1:size(A, 2), idx in nzrange(A, j)
        i = rows[idx]
        r = nzrange(A, i)
        k = searchsortedfirst(view(rows, r), j)
        twin[idx] = first(r) + k - 1
    end
    return twin
end

function _edge_prob(xi, xj)
    # A node with all edges positive forces 1 even if its neighbour has no
    # positive edges left to place elsewhere.
    (isinf(xi) || isinf(xj)) && return 1.0
    (xi == 0 || xj == 0) && return 0.0
    return xi * xj / (1 + xi * xj)
end

function _expected_positive!(expected, signs, x)
    rows = rowvals(signs)
    fill!(expected, 0.0)
    for j in 1:size(signs, 2), idx in nzrange(signs, j)
        expected[j] += _edge_prob(x[rows[idx]], x[j])
    end
    return expected
end

"""Conjugate gradient for the SPD Newton system; a direct factorization fills
in on large random graphs."""
function _cg(H, b; tol = 1e-10, max_iter = 100)
    x = zeros(length(b))
    r = copy(b)
    p = copy(r)
    rs = dot(r, r)
    for _ in 1:max_iter
        sqrt(rs) < tol && break
        Hp = H * p
        a = rs / dot(p, Hp)
        x .+= a .* p
        r .-= a .* Hp
        rs_new = dot(r, r)
        p .= r .+ (rs_new / rs) .* p
        rs = rs_new
    end
    return x
end

"""Newton steps on a = log x for the free nodes (pinned nodes stay fixed)."""
function _newton!(x, signs, k_pos, free; tol, max_steps = 30)
    n = size(signs, 1)
    rows = rowvals(signs)
    pos_in_free = zeros(Int, n)
    pos_in_free[free] = 1:length(free)
    expected = zeros(n)
    err(xv) = maximum(abs.(_expected_positive!(expected, signs, xv)[free] .- k_pos[free]); init = 0.0)
    current = err(x)
    for _ in 1:max_steps
        current < tol && break
        r = expected[free] .- k_pos[free]
        I, J, V = Int[], Int[], Float64[]
        diag = zeros(length(free))
        for (a, i) in enumerate(free), idx in nzrange(signs, i)
            j = rows[idx]
            q = _edge_prob(x[i], x[j])
            w = q * (1 - q)
            diag[a] += w
            b = pos_in_free[j]
            b > 0 && (push!(I, a); push!(J, b); push!(V, w))
        end
        H = sparse(I, J, V, length(free), length(free)) + spdiagm(0 => diag .+ 1e-12)
        delta = -_cg(H, r)
        step = 1.0
        improved = false
        for _ in 1:30
            trial = copy(x)
            trial[free] .= x[free] .* exp.(clamp.(step .* delta, -20, 20))
            e = err(trial)
            if e < current
                x .= trial
                current = e
                improved = true
                break
            end
            step /= 2
        end
        improved || break
    end
    return current
end

function fit_signed_null(signs::SparseMatrixCSC{Float64,Int}; tol = 1e-8, max_iter = 500)
    n = size(signs, 1)
    rows, vals = rowvals(signs), nonzeros(signs)
    k_pos = zeros(n)
    degree = zeros(n)
    for j in 1:n, idx in nzrange(signs, j)
        degree[j] += 1
        vals[idx] > 0 && (k_pos[j] += 1)
    end
    # Nodes whose edges are all negative (all positive) pin their edges to
    # probability 0 (1); the rest are solved by the standard fixed point.
    x = [k_pos[i] == 0 ? 0.0 : k_pos[i] == degree[i] ? Inf : k_pos[i] / sqrt(max(degree[i], 1)) for i in 1:n]
    free = findall(i -> 0 < k_pos[i] < degree[i], 1:n)
    max_error, iterations = Inf, 0
    expected = zeros(n)
    for it in 1:max_iter
        iterations = it
        x_new = copy(x)
        for i in free
            denom = 0.0
            pinned_pos = 0.0
            for idx in nzrange(signs, i)
                xj = x[rows[idx]]
                if isinf(xj)
                    pinned_pos += 1
                elseif xj > 0
                    denom += xj / (1 + x[i] * xj)
                end
            end
            target = k_pos[i] - pinned_pos
            x_new[i] = denom > 0 ? max(target, 0.0) / denom : 0.0
        end
        x = x_new
        _expected_positive!(expected, signs, x)
        max_error = maximum(abs.(expected .- k_pos); init = 0.0)
        max_error < tol && break
    end
    if max_error >= tol && !isempty(free)
        _newton!(x, signs, k_pos, free; tol)
        _expected_positive!(expected, signs, x)
        max_error = maximum(abs.(expected .- k_pos); init = 0.0)
    end
    q = copy(signs)
    for j in 1:n, idx in nzrange(q, j)
        q.nzval[idx] = _edge_prob(x[rows[idx]], x[j])
    end
    return SignedNull(signs, q, x, mirror_index(signs), max_error, iterations)
end

"""One null sample: same topology, independent signs with P(+) = q_ij on each
undirected edge, returned as a symmetric sign matrix."""
function sample_signs(null::SignedNull, rng::AbstractRNG)
    A = copy(null.signs)
    rows = rowvals(A)
    for j in 1:size(A, 2), idx in nzrange(A, j)
        rows[idx] < j || continue
        s = rand(rng) < null.q.nzval[idx] ? 1.0 : -1.0
        A.nzval[idx] = s
        A.nzval[null.twin[idx]] = s
    end
    return A
end

"""Per-node one-sided p-values of p(i) = x_i (A x)_i against the null, sides fixed."""
function purity_pvalues(null::SignedNull, x::AbstractVector{<:Integer}; reps = 500, seed = 1)
    xf = Float64.(x)
    observed = xf .* (null.signs * xf)
    exceed = zeros(length(x))
    rng = Random.Xoshiro(seed)
    for _ in 1:reps
        A = sample_signs(null, rng)
        exceed .+= (xf .* (A * xf)) .>= observed
    end
    return (exceed .+ 1) ./ (reps + 1)
end

"""Split log-degree in two groups maximizing between-group variance (Otsu)."""
function log_degree_split(degree::AbstractVector{<:Real})
    z = log.(degree)
    grid = sort!(unique(z))
    length(grid) < 2 && return falses(length(z))
    best, cut = -Inf, grid[2]
    for c in grid[2:end]
        lo, hi = z[z .< c], z[z .>= c]
        w = length(lo) * length(hi) * (mean(lo) - mean(hi))^2
        w > best && ((best, cut) = (w, c))
    end
    return z .>= cut
end

"""Fixed-topology null with one global sign probability, P(+) = L+/L (SRGM-FT of
Gallo et al. 2024)."""
function global_sign_null(signs::SparseMatrixCSC{Float64,Int})
    p = count(>(0), nonzeros(signs)) / nnz(signs)
    q = copy(signs)
    fill!(nonzeros(q), p)
    return SignedNull(signs, q, fill(NaN, size(signs, 1)), mirror_index(signs), 0.0, 0)
end

"""Triangle counts by sign pattern: (+++, ++-, +--, ---)."""
function triangle_counts(signs::SparseMatrixCSC{Float64,Int})
    P = dropzeros(max.(signs, 0.0))
    N = dropzeros(max.(-signs, 0.0))
    PP, NN = P * P, N * N
    ppp = sum(PP .* P) / 6
    ppn = sum(PP .* N) / 2
    pnn = sum(NN .* P) / 2
    nnn = sum(NN .* N) / 6
    return (ppp = ppp, ppn = ppn, pnn = pnn, nnn = nnn)
end

"""z-scores of triangle counts and of the strong and weak degrees of
frustration against `null`, by sampling."""
function triangle_zscores(null::SignedNull; reps = 200, seed = 1)
    stat(t) = (t.ppp, t.ppn, t.pnn, t.nnn,
        (t.nnn + t.ppn) / (t.ppp + t.pnn + t.nnn + t.ppn),
        t.ppn / (t.ppp + t.pnn + t.nnn + t.ppn))
    observed = collect(stat(triangle_counts(null.signs)))
    rng = Random.Xoshiro(seed)
    samples = reduce(hcat, [collect(stat(triangle_counts(sample_signs(null, rng)))) for _ in 1:reps])
    mu = vec(mean(samples; dims = 2))
    sd = vec(std(samples; dims = 2))
    names = (:ppp, :ppn, :pnn, :nnn, :sdof, :wdof)
    return (observed = NamedTuple{names}(Tuple(observed)), z = NamedTuple{names}(Tuple((observed .- mu) ./ sd)))
end

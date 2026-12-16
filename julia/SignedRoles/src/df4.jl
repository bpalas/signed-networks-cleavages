# The four clauses of the thesis definition of cleavage (DF4, thesis
# Chapters 03_Modelo.tex and 04_Metodologia.tex): antagonistic (Cl1), aligned
# across topics (Cl2), persistent (Cl3) and anchored in external groups (Cl4),
# each against its own null.

"""Thesis D14: the entry threshold of a PCD block grows with beta times its
size, so beta must shrink as 1/n for the same detector to work across sizes."""
default_beta(n) = 1 / n

function pcd_bipartition(A::SparseMatrixCSC{Float64,Int}; beta = default_beta(size(A, 1)), alpha = 1.0,
                         restarts = 5, seed = 42)
    init = sides(leading_eigen(A)[3])
    x, _ = run_pcd(A, PCDParams(; alpha, beta); n_restarts = restarts, seed, init_sides = init)
    return x
end

function _counts(A::SparseMatrixCSC{Float64,Int}, x)
    rows, vals = rowvals(A), nonzeros(A)
    ip = in_ = ep = en = 0
    for j in axes(A, 2), k in nzrange(A, j)
        i = rows[k]
        (i < j && x[i] != 0 && x[j] != 0) || continue
        if x[i] == x[j]
            vals[k] > 0 ? (ip += 1) : (in_ += 1)
        else
            vals[k] < 0 ? (en += 1) : (ep += 1)
        end
    end
    return ip, in_, ep, en
end

_ratio(a, b) = b == 0 ? NaN : a / b

"""POL_e, cohesion CC+ and antagonism CC- of a bipartition x in {-1,0,+1},
counted on the edges between assigned nodes."""
function antagonism_stats(A::SparseMatrixCSC{Float64,Int}, x)
    ip, in_, ep, en = _counts(A, x)
    total = ip + in_ + ep + en
    return (pol_e = _ratio(ip + en - in_ - ep, total), cc_pos = _ratio(ip, ip + in_),
            cc_neg = _ratio(en, ep + en), assigned = count(!=(0), x), edges = total)
end

"""Same topology, signs shuffled among the edges."""
function permute_signs(A::SparseMatrixCSC{Float64,Int}, rng)
    I, J, V = findnz(triu(A, 1))
    V = V[randperm(rng, length(V))]
    return sparse(vcat(I, J), vcat(J, I), vcat(V, V), size(A)...)
end

"""Cl1: the bipartition PCD finds against the one it finds on the same graph
with permuted signs (procedural null)."""
function antagonism(A::SparseMatrixCSC{Float64,Int}, reps::Int; rng = Random.Xoshiro(11), pcd = pcd_bipartition)
    x = pcd(A)
    obs = antagonism_stats(A, x)
    sims = [(B = permute_signs(A, rng); antagonism_stats(B, pcd(B))) for _ in 1:reps]
    return x, obs, sims
end

"""Cl4: agreement between sides and external groups, assigning each group to
the side most of its members are on, with both sides used. With two groups
this is the best-orientation concordance of the thesis."""
function concordance(side::AbstractVector{<:Integer}, group::AbstractVector{<:Integer})
    k = maximum(group)
    pos = zeros(Int, k); neg = zeros(Int, k)
    for (s, g) in zip(side, group)
        s > 0 ? (pos[g] += 1) : (neg[g] += 1)
    end
    hits = sum(max.(pos, neg))
    majority = pos .>= neg
    if all(majority) || !any(majority)
        hits -= minimum(abs.(pos .- neg))
    end
    return hits / length(side)
end

function anchoring(side, group, reps::Int; rng = Random.Xoshiro(13))
    obs = concordance(side, group)
    sims = [concordance(side, shuffle(rng, group)) for _ in 1:reps]
    return obs, sims
end

"""Cl3: |corr| of the leading eigenvectors of consecutive periods on the
common nodes, and the share of the most involved common nodes that keep
their side, as in the thesis (tesis.metrics.temporal.side_agreement): nodes
with |u1||u2| at or above its median, invariant to the global sign."""
function axis_stability(u1::AbstractVector, u2::AbstractVector)
    length(u1) < 5 && return (r = NaN, agreement = NaN)
    r = std(u1) < 1e-10 || std(u2) < 1e-10 ? NaN : abs(cor(u1, u2))
    w = abs.(u1) .* abs.(u2)
    keep = w .>= median(w)
    same = mean(sign.(u1[keep]) .== sign.(u2[keep]))
    return (r = r, agreement = max(same, 1 - same))
end

"""Leading eigenvectors of every period, indexed by global node."""
function period_axes(graphs)
    return [Dict(zip(g.nodes, leading_eigen(g.signs)[3])) for g in graphs]
end

function _transitions(axes)
    out = Tuple{Int,typeof((r = 0.0, agreement = 0.0)),Int}[]
    for t in 1:length(axes)-1
        common = sort!(collect(intersect(keys(axes[t]), keys(axes[t+1]))))
        length(common) < 5 && continue
        push!(out, (t, axis_stability([axes[t][i] for i in common], [axes[t+1][i] for i in common]), length(common)))
    end
    return out
end

"""Observed transitions and, per null replicate, the same transitions with the
signs of every period permuted."""
function persistence(graphs, reps::Int; rng = Random.Xoshiro(17))
    obs = _transitions(period_axes(graphs))
    sims = map(1:reps) do _
        permuted = [ActiveGraph(g.nodes, permute_signs(g.signs, rng), g.weighted) for g in graphs]
        Dict(t => s for (t, s, _) in _transitions(period_axes(permuted)))
    end
    return obs, sims
end

"""Align_T: share of the topic's edges between assigned nodes that respect the
bipartition (positive within, negative across)."""
function align(AT::SparseMatrixCSC{Float64,Int}, x)
    ip, in_, ep, en = _counts(AT, x)
    return _ratio(ip + en, ip + in_ + ep + en)
end

"""Cl2 for one topic: Align_T with the bipartition estimated without the
topic. The null permutes signs within the topic, as in the thesis; when the
topic has a single sign that null is degenerate, and the sides of the
assigned nodes are permuted instead."""
function alignment(AT::SparseMatrixCSC{Float64,Int}, x_without, reps::Int; rng = Random.Xoshiro(19))
    obs = align(AT, x_without)
    signs = nonzeros(AT)
    if any(>(0), signs) && any(<(0), signs)
        return obs, [align(permute_signs(AT, rng), x_without) for _ in 1:reps], :sign_permutation
    end
    assigned = findall(!=(0), x_without)
    sims = map(1:reps) do _
        y = copy(x_without)
        y[assigned] = shuffle(rng, x_without[assigned])
        align(AT, y)
    end
    return obs, sims, :side_permutation
end

"""Pooled signed adjacency over n nodes: sign of the summed signed weight of
each pair, pairs that cancel out dropped."""
function pooled_adjacency(u, v, s, w, n)
    total = Dict{Tuple{Int,Int},Float64}()
    for k in eachindex(u)
        key = (u[k], v[k])
        total[key] = get(total, key, 0.0) + s[k] * w[k]
    end
    I, J, V = Int[], Int[], Float64[]
    for ((a, b), val) in total
        val == 0 && continue
        push!(I, a, b); push!(J, b, a); push!(V, sign(val), sign(val))
    end
    return sparse(I, J, V, n, n)
end

empirical_p(obs, sims; greater = true) =
    isnan(obs) ? NaN : (1 + count(s -> !isnan(s) && (greater ? s >= obs : s <= obs), sims)) / (1 + length(sims))

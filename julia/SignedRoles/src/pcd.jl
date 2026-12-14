# Polarized Community Discovery (Aronsson & Chehreghani, NeurIPS 2025) with the
# exact-gain local search of the thesis (maths/derivaciones.md, D14):
#   f = (N_intra+ - N_intra-) + alpha (N_inter- - N_inter+) - beta sum_m |S_m|^2
# counting each undirected edge once and only edges between assigned nodes.
# Block labels: 0 neutral, 1..k blocks.

struct PCDParams
    k::Int
    alpha::Float64
    beta::Float64
    max_iter::Int
end

PCDParams(; k = 2, alpha = 1.0, beta = 0.01, max_iter = 50) = PCDParams(k, alpha, beta, max_iter)

function pcd_objective(A::SparseMatrixCSC{Float64,Int}, x::AbstractVector{<:Integer}, p::PCDParams)
    rows, vals = rowvals(A), nonzeros(A)
    n_ip = n_in = n_ep = n_en = 0.0
    for j in 1:size(A, 2), idx in nzrange(A, j)
        i = rows[idx]
        (i < j && x[i] != 0 && x[j] != 0) || continue
        v = vals[idx]
        if x[i] == x[j]
            v > 0 ? (n_ip += v) : (n_in += abs(v))
        else
            v > 0 ? (n_ep += v) : (n_en += abs(v))
        end
    end
    reg = p.beta * sum(count(==(m), x)^2 for m in 1:p.k)
    return (n_ip - n_in) + p.alpha * (n_en - n_ep) - reg
end

"""Best-response local search. `next_order(sweep)` returns the visiting order
of each sweep (1-based node indices), so a recorded search can be replayed."""
function pcd_local_search(A::SparseMatrixCSC{Float64,Int}, x0::AbstractVector{<:Integer},
        p::PCDParams, next_order)
    n, k = size(A, 1), p.k
    x = Int.(x0)
    M = zeros(n, k)
    rows, vals = rowvals(A), nonzeros(A)
    for j in 1:n
        x[j] == 0 && continue
        for idx in nzrange(A, j)
            M[rows[idx], x[j]] += vals[idx]
        end
    end
    sizes = [Float64(count(==(m), x)) for m in 1:k]
    gains = zeros(k + 1)
    sweeps = 0
    for it in 1:p.max_iter
        sweeps = it
        changed = false
        for i in next_order(it)
            orig = x[i]
            eta = sum(@view M[i, :])
            gains[1] = 0.0
            for c in 1:k
                s_c = sizes[c] - (orig == c ? 1 : 0)
                gains[c+1] = (1 + p.alpha) * M[i, c] - p.alpha * eta - p.beta * (2 * s_c + 1)
            end
            best = argmax(gains) - 1
            if best != orig && gains[best+1] > gains[orig+1] + 1e-12
                # A is symmetric: column i holds the neighbours of i.
                for idx in nzrange(A, i)
                    orig > 0 && (M[rows[idx], orig] -= vals[idx])
                    best > 0 && (M[rows[idx], best] += vals[idx])
                end
                orig > 0 && (sizes[orig] -= 1)
                best > 0 && (sizes[best] += 1)
                x[i] = best
                changed = true
            end
        end
        changed || break
    end
    return x, pcd_objective(A, x, p), sweeps
end

"""PCD with random restarts plus, optionally, one restart seeded from an
initial {-1,0,+1} assignment (e.g. the spectral axis). Returns x in {-1,0,+1}."""
function run_pcd(A::SparseMatrixCSC{Float64,Int}, p::PCDParams; n_restarts = 5, seed = 42,
        init_sides::Union{Nothing,AbstractVector{<:Integer}} = nothing)
    n = size(A, 1)
    candidates = Vector{Tuple{Vector{Int},Float64}}()
    for r in 1:n_restarts
        rng = Random.Xoshiro(hash((seed, r)))
        x0 = rand(rng, 0:p.k, n)
        x, f, _ = pcd_local_search(A, x0, p, _ -> randperm(rng, n))
        push!(candidates, (x, f))
    end
    if init_sides !== nothing
        p.k == 2 || error("init_sides requires k = 2")
        rng = Random.Xoshiro(hash((seed, :init)))
        x0 = [s == 1 ? 1 : s == -1 ? 2 : 0 for s in init_sides]
        x, f, _ = pcd_local_search(A, x0, p, _ -> randperm(rng, n))
        push!(candidates, (x, f))
    end
    best = argmax(last.(candidates))
    x, f = candidates[best]
    return [b == 1 ? 1 : b == 2 ? -1 : 0 for b in x], f
end

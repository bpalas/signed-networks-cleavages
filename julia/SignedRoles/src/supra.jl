"""Normalized signed Laplacian I - D^-1/2 W D^-1/2 with D the absolute degree;
its spectrum lies in [0, 2] whatever the density, so periods of very
different size weigh the same in the supra-Laplacian."""
function signed_normalized_laplacian(W::SparseMatrixCSC{Float64,Int})
    d = vec(sum(abs.(W); dims = 2))
    s = [x > 0 ? 1 / sqrt(x) : 0.0 for x in d]
    return spdiagm(0 => Float64.(d .> 0)) - spdiagm(0 => s) * W * spdiagm(0 => s)
end

"""Signed supra-Laplacian: one normalized signed Laplacian block per layer and
an unsigned coupling of weight omega between the copies of a node in
consecutive layers where it is active. It is singular only when every layer
is balanced and the coupled copies keep their side."""
function supra_laplacian(graphs::Vector{ActiveGraph}, omega::Real)
    return supra_laplacian(reshape(graphs, 1, :), omega, 0)
end

"""Rows are topics, columns are ordered periods. Match active actors by ID
across adjacent periods within a topic and all topics within a period.
Offsets follow Julia column order (topic varies fastest)."""
function supra_laplacian(grid::AbstractMatrix{ActiveGraph}, temporal::Real, thematic::Real)
    all(w -> isfinite(w) && w >= 0, (temporal, thematic)) ||
        throw(ArgumentError("couplings must be finite and nonnegative"))
    isempty(grid) && throw(ArgumentError("empty panel"))
    graphs = vec(grid)
    offsets = cumsum([0; [length(g.nodes) for g in graphs]])[1:end-1]
    I, J, V = Int[], Int[], Float64[]
    function couple(l, r, omega)
        iszero(omega) && return
        next = Dict(node => i for (i, node) in enumerate(graphs[r].nodes))
        for (i, node) in enumerate(graphs[l].nodes)
            j = get(next, node, 0)
            j == 0 && continue
            a, b = offsets[l] + i, offsets[r] + j
            append!(I, (a, b, a, b)); append!(J, (a, b, b, a))
            append!(V, (omega, omega, -omega, -omega))
        end
    end
    m = size(grid, 1)
    for l in eachindex(graphs)
        l + m <= length(graphs) && couple(l, l + m, temporal)
        for r in (l+1):(m * cld(l, m))
            couple(l, r, thematic)
        end
    end
    blocks = blockdiag((signed_normalized_laplacian(g.weighted) for g in graphs)...)
    return blocks + sparse(I, J, V, size(blocks)...), offsets
end

"""Two smallest eigenvalues and the bottom eigenvector of a symmetric positive
semidefinite matrix, through the largest pairs of c*I - L with c a Gershgorin
bound."""
function smallest_eigen(L::SparseMatrixCSC{Float64,Int}; seed = 23)
    n = size(L, 1)
    c = maximum(vec(sum(abs.(L); dims = 2)))
    M = spdiagm(0 => fill(c, n)) - L
    x0 = randn(Random.Xoshiro(seed), n)
    vals, vecs, info = eigsolve(M, x0, 2, :LR; issymmetric = true, tol = 1e-9, krylovdim = 120, maxiter = 2000)
    info.converged >= 2 || error("eigsolve did not converge ($(info.converged) of 2)")
    v = real.(vecs[1])
    v ./= norm(v)
    v[argmax(abs.(v))] < 0 && (v .*= -1)
    return c - real(vals[1]), c - real(vals[2]), v
end

"""Bottom eigenvector of the supra-Laplacian split by layer, with the two
smallest eigenvalues."""
function supra_axis(graphs::Vector{ActiveGraph}, omega::Real)
    L, offsets = supra_laplacian(graphs, omega)
    lambda_1, lambda_2, v = smallest_eigen(L)
    copies = [v[offsets[l] .+ (1:length(g.nodes))] for (l, g) in enumerate(graphs)]
    return (; lambda_1, lambda_2, copies)
end

"""The k smallest eigenvalues of the supra-Laplacian and the share of each
eigenvector's mass on each layer. A bottom eigenvector concentrated on a
stretch of layers marks a regime with its own axis."""
function supra_modes(graphs::Vector{ActiveGraph}, omega::Real, k::Int; seed = 29)
    L, offsets = supra_laplacian(graphs, omega)
    n = size(L, 1)
    c = maximum(vec(sum(abs.(L); dims = 2)))
    M = spdiagm(0 => fill(c, n)) - L
    vals, vecs, info = eigsolve(M, randn(Random.Xoshiro(seed), n), k, :LR;
        issymmetric = true, tol = 1e-9, krylovdim = max(120, 3k), maxiter = 2000)
    m = min(k, info.converged)
    mass = [sum(abs2, real.(vecs[j])[offsets[l] .+ (1:length(g.nodes))]) / sum(abs2, vecs[j])
            for j in 1:m, (l, g) in enumerate(graphs)]
    return c .- real.(vals[1:m]), mass
end

"""Bottom eigenvector of one layer's own normalized signed Laplacian: the
per-period axis the supra-Laplacian is compared with."""
layer_axis(g::ActiveGraph) = smallest_eigen(signed_normalized_laplacian(g.weighted))[3]

"""Share of the common nodes of two layers that change side, and the same share
among the most involved half (|x1||x2| at or above its median)."""
function side_flips(nodes_1, x_1, nodes_2, x_2)
    pos = Dict(node => i for (i, node) in enumerate(nodes_2))
    pairs = [(x_1[i], x_2[pos[node]]) for (i, node) in enumerate(nodes_1) if haskey(pos, node)]
    isempty(pairs) && return (common = 0, flip = NaN, flip_involved = NaN)
    flips = [sign(a) != sign(b) for (a, b) in pairs]
    w = [abs(a) * abs(b) for (a, b) in pairs]
    keep = w .>= median(w)
    return (common = length(pairs), flip = mean(flips), flip_involved = mean(flips[keep]))
end

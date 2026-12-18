"""Columns are topic positions on the same ordered actor panel.
A tied top eigenvalue leaves the consensus direction unidentified."""
function topic_dimensions(positions::AbstractMatrix{<:Real})
    n, layers = size(positions)
    n >= 2 && layers >= 2 || throw(ArgumentError("need at least two actors and topics"))
    U = Float64.(positions)
    for axis in eachcol(U)
        scale = norm(axis)
        axis .-= mean(axis)
        len = norm(axis)
        isfinite(len) && len > sqrt(eps()) * scale || throw(ArgumentError("invalid topic axis"))
        axis ./= len
    end
    F = eigen(Symmetric(U' * U / layers))
    alignment = F.values[end]
    dimension = inv(sum(abs2, F.values))
    gap = alignment - F.values[end-1]
    consensus = gap > sqrt(eps()) ? normalize(U * F.vectors[:, end]) : nothing
    return (; dimension, alignment, gap, consensus)
end

"""Squared sine of the angle between consensus axes on identical panel rows."""
function axis_rotation(a, b)
    (isnothing(a.consensus) || isnothing(b.consensus)) && return NaN
    return clamp(1 - dot(a.consensus, b.consensus)^2, 0.0, 1.0)
end

"""Estimate normalized positions on each full layer before restricting to the panel."""
function topic_trajectory(topics; min_degree = 1, regularized = false)
    min_degree >= 1 || throw(ArgumentError("min_degree must be positive"))
    times = sort(unique(topics.t))
    labels = sort(unique(topics.topic))
    n = max(maximum(topics.u), maximum(topics.v))
    positions = zeros(n, length(labels), length(times))
    panel = trues(n)
    gaps = fill(Inf, length(times))
    for (j, t) in enumerate(times), (k, label) in enumerate(labels)
        mask = (topics.t .== t) .& (topics.topic .== label)
        any(mask) || throw(ArgumentError("missing layer $label at $t"))
        upper = sparse(topics.u[mask], topics.v[mask], topics.sign[mask], n, n)
        A = upper + upper'
        degrees = vec(sum(abs, A; dims = 2))
        panel .&= degrees .>= min_degree
        active = findall(>(0), degrees)
        layer = A[active, active]
        if regularized
            normalized, scale = regularized_operator(layer)
            L = sparse(I - normalized)
        else
            L = signed_normalized_laplacian(layer)
            scale = 1 ./ sqrt.(degrees[active])
        end
        first, second, v = smallest_eigen(L)
        gaps[j] = min(gaps[j], second - first)
        positions[active, k, j] = v .* scale
    end
    count(panel) >= 3 || throw(ArgumentError("fewer than three actors on the common panel"))
    previous = nothing
    rows = NamedTuple[]
    for (j, t) in enumerate(times)
        gaps[j] > sqrt(eps()) || throw(ArgumentError("unidentified layer axis at $t"))
        state = topic_dimensions(positions[panel, :, j])
        rotation = isnothing(previous) ? NaN : axis_rotation(previous, state)
        push!(rows, (; t, actors = count(panel), state.dimension, state.alignment,
                     state.gap, layer_gap = gaps[j], rotation))
        previous = state
    end
    return rows
end

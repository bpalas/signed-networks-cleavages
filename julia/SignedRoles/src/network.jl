struct SignedNetwork
    network_id::String
    n_nodes::Int
    u::Vector{Int}
    v::Vector{Int}
    sign::Vector{Int8}
    weight::Vector{Float64}
    t::Vector{Int}
end

function load_network(path::AbstractString)
    # Read into memory: a memory-mapped Arrow file stays locked on Windows.
    table = Arrow.Table(read(path))
    meta = Arrow.getmetadata(table)
    meta === nothing && error("missing schema metadata in $path")
    # Python writes 0-based node indices; Julia works 1-based internally.
    net = SignedNetwork(
        meta["network_id"],
        parse(Int, meta["n_nodes"]),
        Int.(table.u) .+ 1,
        Int.(table.v) .+ 1,
        Int8.(table.sign),
        Float64.(table.weight),
        Int.(table.t),
    )
    validate(net)
    return net
end

function validate(net::SignedNetwork)
    m = length(net.u)
    all(length(x) == m for x in (net.v, net.sign, net.weight, net.t)) ||
        error("$(net.network_id): edge columns differ in length")
    all(1 .<= net.u .< net.v .<= net.n_nodes) ||
        error("$(net.network_id): node index out of range or unordered pair")
    all(s -> s == 1 || s == -1, net.sign) || error("$(net.network_id): sign must be ±1")
    all(>(0), net.weight) || error("$(net.network_id): weight must be positive")
    return nothing
end

periods(net::SignedNetwork) = sort!(unique(net.t))

function slice(net::SignedNetwork, period::Int)
    keep = net.t .== period
    return SignedNetwork(
        net.network_id, net.n_nodes,
        net.u[keep], net.v[keep], net.sign[keep], net.weight[keep], net.t[keep],
    )
end

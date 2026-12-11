function summary_values(net::SignedNetwork)
    m = length(net.u)
    active = length(union(Set(net.u), Set(net.v)))
    return [
        "n_nodes" => Float64(net.n_nodes),
        "n_active_nodes" => Float64(active),
        "n_edges" => Float64(m),
        "frac_negative" => m == 0 ? NaN : count(==(-1), net.sign) / m,
    ]
end

function op_summary(net::SignedNetwork, params, emit)
    for (metric, value) in summary_values(net)
        emit(POOLED, NETWORK_LEVEL, metric, value)
    end
    ps = periods(net)
    length(ps) > 1 || return nothing
    for p in ps
        for (metric, value) in summary_values(slice(net, p))
            emit(p, NETWORK_LEVEL, metric, value)
        end
    end
    return nothing
end

const OPS = Dict{String,Function}(
    "summary" => op_summary,
)

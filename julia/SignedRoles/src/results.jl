const POOLED = -1
const NETWORK_LEVEL = -1

struct ResultRow
    task_id::String
    network_id::String
    op::String
    t::Int
    node::Int
    metric::String
    value::Float64
end

function write_results(path::AbstractString, rows::Vector{ResultRow})
    mkpath(dirname(path))
    Arrow.write(path, (
        task_id = [r.task_id for r in rows],
        network_id = [r.network_id for r in rows],
        op = [r.op for r in rows],
        t = [r.t for r in rows],
        node = [r.node == NETWORK_LEVEL ? NETWORK_LEVEL : r.node - 1 for r in rows],
        metric = [r.metric for r in rows],
        value = [r.value for r in rows],
    ))
    return path
end

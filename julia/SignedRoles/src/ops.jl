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

param(params, key::Symbol, default) = haskey(params, key) ? params[key] : default

"""Null-based roles: high degree from a log-degree split, high purity from a
one-sided test of p(i) against the fixed-topology signed null (sides fixed).
Optionally compares lambda_1 against null samples (z-score)."""
function emit_null_roles(graph, A, x, plane, params, period, emit)
    reps = Int(param(params, :null_reps, 0))
    reps > 0 || return nothing
    null = fit_signed_null(graph.signs)
    emit(period, NETWORK_LEVEL, "null_fit_error", null.max_error)
    seed = Int(param(params, :seed, 42))
    pv = purity_pvalues(null, x; reps, seed)
    e = findall(plane.eligible)
    hi_deg = falses(length(x))
    hi_deg[e] = log_degree_split(plane.degree[e])
    hi_pur = pv .< Float64(param(params, :null_alpha, 0.05))
    for i in e
        role = hi_deg[i] ? (hi_pur[i] ? "organizer" : "disputed") :
                           (hi_pur[i] ? "loyal_periphery" : "marginal")
        emit(period, graph.nodes[i], "purity_pvalue", pv[i])
        emit(period, graph.nodes[i], "role_null", Float64(ROLE_CODES[role]))
    end
    lambda_reps = Int(param(params, :null_lambda_reps, 0))
    if lambda_reps > 1
        rng = Random.Xoshiro(seed)
        samples = [leading_eigen(sample_signs(null, rng))[1] for _ in 1:lambda_reps]
        lambda_1 = leading_eigen(graph.signs)[1]
        emit(period, NETWORK_LEVEL, "lambda_1_null_mean", mean(samples))
        emit(period, NETWORK_LEVEL, "lambda_1_null_z", (lambda_1 - mean(samples)) / std(samples))
    end
    return nothing
end

function axis_roles(net::SignedNetwork, period::Int, params, emit)
    graph = active_graph(net)
    A = param(params, :weighted, false) ? graph.weighted : graph.signs
    lambda_1, lambda_2, u = leading_eigen(A)
    x = sides(u)
    plane = plane_roles(graph.signs, x; min_deg = Int(param(params, :min_deg, 5)))
    emit(period, NETWORK_LEVEL, "n_active_nodes", Float64(length(graph.nodes)))
    emit(period, NETWORK_LEVEL, "lambda_1", lambda_1)
    emit(period, NETWORK_LEVEL, "lambda_2", lambda_2)
    emit(period, NETWORK_LEVEL, "kappa", kappa(lambda_1, lambda_2))
    for (i, node) in enumerate(graph.nodes)
        emit(period, node, "u", u[i])
        emit(period, node, "side", Float64(x[i]))
        emit(period, node, "degree", plane.degree[i])
        plane.eligible[i] || continue
        emit(period, node, "p_obs", plane.p[i])
        emit(period, node, "g", plane.g[i])
        emit(period, node, "p_norm", plane.p_norm[i])
        emit(period, node, "role", Float64(ROLE_CODES[plane.roles[i]]))
    end
    emit_null_roles(graph, A, x, plane, params, period, emit)
    return nothing
end

function op_axis_roles(net::SignedNetwork, params, emit)
    for p in periods(net)
        axis_roles(slice(net, p), p, params, emit)
    end
    return nothing
end

function pcd_roles(net::SignedNetwork, period::Int, params, emit)
    graph = active_graph(net)
    A = param(params, :weighted, false) ? graph.weighted : graph.signs
    pcd = PCDParams(; beta = Float64(param(params, :beta, 0.01)),
        alpha = Float64(param(params, :alpha, 1.0)), max_iter = Int(param(params, :max_iter, 50)))
    init = param(params, :init_axis, false) ? sides(leading_eigen(A)[3]) : nothing
    x, f = run_pcd(A, pcd; n_restarts = Int(param(params, :n_restarts, 5)),
        seed = Int(param(params, :seed, 42)), init_sides = init)
    plane = plane_roles(graph.signs, x; min_deg = Int(param(params, :min_deg, 5)))
    emit(period, NETWORK_LEVEL, "n_active_nodes", Float64(length(graph.nodes)))
    emit(period, NETWORK_LEVEL, "pcd_objective", f)
    emit(period, NETWORK_LEVEL, "n_block_pos", Float64(count(==(1), x)))
    emit(period, NETWORK_LEVEL, "n_block_neg", Float64(count(==(-1), x)))
    emit(period, NETWORK_LEVEL, "n_neutral", Float64(count(==(0), x)))
    for (i, node) in enumerate(graph.nodes)
        emit(period, node, "block", Float64(x[i]))
        emit(period, node, "degree", plane.degree[i])
        plane.eligible[i] || continue
        emit(period, node, "p_obs", plane.p[i])
        emit(period, node, "g", plane.g[i])
        emit(period, node, "p_norm", plane.p_norm[i])
        emit(period, node, "role", Float64(ROLE_CODES[plane.roles[i]]))
    end
    emit_null_roles(graph, A, x, plane, params, period, emit)
    return nothing
end

function op_pcd_roles(net::SignedNetwork, params, emit)
    for p in periods(net)
        pcd_roles(slice(net, p), p, params, emit)
    end
    return nothing
end

const OPS = Dict{String,Function}(
    "summary" => op_summary,
    "axis_roles" => op_axis_roles,
    "pcd_roles" => op_pcd_roles,
)

using SignedRoles
using LinearAlgebra, Printf

length(ARGS) == 2 || error("usage: julia --project=julia/SignedRoles julia/axis_sides.jl <out.csv> <network.edges.arrow>")

# The eigenvector sign is arbitrary per period, so each period is flipped to agree
# with the running sum of the periods already aligned.
function aligned_axes(net)
    rows = Tuple{Int,Int,Float64,Float64}[]
    reference = zeros(net.n_nodes)
    for period in periods(net)
        g = active_graph(SignedRoles.slice(net, period))
        lambda_1, lambda_2, u = leading_eigen(g.signs)
        full = zeros(net.n_nodes)
        full[g.nodes] .= u
        dot(full, reference) < 0 && (full .*= -1)
        reference .+= full
        for node in g.nodes
            push!(rows, (period, node, full[node], kappa(lambda_1, lambda_2)))
        end
    end
    return rows
end

net = load_network(ARGS[2])
open(ARGS[1], "w") do io
    println(io, "network_id,t,node,u,side,kappa")
    for (t, node, u, k) in aligned_axes(net)
        @printf(io, "%s,%d,%d,%.6f,%d,%.4f\n", net.network_id, t, node - 1, u, u >= 0 ? 1 : -1, k)
    end
end
println("wrote ", ARGS[1])

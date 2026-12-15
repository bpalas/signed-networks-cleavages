using SignedRoles
using SparseArrays, Statistics, Printf

length(ARGS) >= 2 || error("usage: julia --project=julia/SignedRoles julia/null_freedom.jl <out.csv> <network.edges.arrow>...")

open(ARGS[1], "w") do io
    println(io, "network_id,t,n,l,fraction_negative,null_fit_error,null_free_edges,null_pinned_nodes")
    for path in ARGS[2:end]
        net = load_network(path)
        for period in periods(net)
            A = active_graph(SignedRoles.slice(net, period)).signs
            vals = nonzeros(A)
            null = fit_signed_null(A)
            q = nonzeros(null.q)
            @printf(io, "%s,%d,%d,%d,%.4f,%.3g,%.4f,%.4f\n", net.network_id, period, size(A, 1),
                    nnz(A) ÷ 2, mean(vals .< 0), null.max_error,
                    mean(0.001 .< q .< 0.999), mean(isinf.(null.x) .| iszero.(null.x)))
        end
        println("done ", path)
    end
end

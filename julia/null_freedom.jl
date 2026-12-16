using SignedRoles
using SparseArrays, Statistics, Printf

length(ARGS) >= 2 || error("usage: julia --project=julia/SignedRoles julia/null_freedom.jl <out.csv> <network.edges.arrow>...")

open(ARGS[1], "w") do io
    println(io, "network_id,t,n,l,fraction_negative,null_fit_error,null_free_edges,null_pinned_nodes")
    each_period(ARGS[2:end]) do net, period, A
        null = fit_signed_null(A)
        @printf(io, "%s,%d,%d,%d,%.4f,%.3g,%.4f,%.4f\n", net.network_id, period, size(A, 1), nnz(A) ÷ 2,
                mean(nonzeros(A) .< 0), null.max_error, free_fraction(null), pinned_fraction(null))
    end
end

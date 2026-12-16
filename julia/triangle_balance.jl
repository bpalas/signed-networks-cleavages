using SignedRoles
using SparseArrays, Printf

length(ARGS) >= 2 || error("usage: julia --project=julia/SignedRoles julia/triangle_balance.jl <out.csv> <network.edges.arrow>...")

open(ARGS[1], "w") do io
    println(io, "network_id,t,n,l,triangles,triangle_sign_mean,triangle_sign_null,balanced_obs,balanced_null")
    each_period(ARGS[2:end]) do net, period, A
        tb = triangle_balance(A, fit_signed_null(A))
        @printf(io, "%s,%d,%d,%d,%d,%.5f,%.5f,%.5f,%.5f\n", net.network_id, period, size(A, 1), nnz(A) ÷ 2,
                tb.triangles, tb.sign_mean, tb.sign_null, (1 + tb.sign_mean) / 2, (1 + tb.sign_null) / 2)
    end
end

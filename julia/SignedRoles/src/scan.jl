"""Call f(net, period, A) for every period of every network file, A being the
signed adjacency of the active nodes."""
function each_period(f, paths)
    for path in paths
        net = load_network(path)
        for period in periods(net)
            f(net, period, active_graph(slice(net, period)).signs)
        end
        println("done ", path)
        flush(stdout)
    end
end

"""Fraction of edges whose null sign probability is not pinned at 0 or 1: the
power of the SCM-FT null (docs/null-power.md)."""
free_fraction(null::SignedNull) = mean(0.001 .< nonzeros(null.q) .< 0.999)

pinned_fraction(null::SignedNull) = mean(isinf.(null.x) .| iszero.(null.x))

"""A statistic on A and on reps sign samples of its SCM-FT null."""
function null_samples(stat, A::SparseMatrixCSC{Float64,Int}, reps::Int; rng = Random.Xoshiro(7),
                      null = fit_signed_null(A))
    return stat(A), [stat(sample_signs(null, rng)) for _ in 1:reps], null
end

"""Chung-Lu topology with power-law expected degrees; each edge carries the
planted sign s_i s_j with probability beta, otherwise a random sign that is
negative with probability noise_neg. Isolated nodes are dropped."""
function planted_signed(rng, n, mean_degree, noise_neg, beta, share; exponent = 2.5)
    w = (1 .- rand(rng, n)) .^ (-1 / exponent)
    w .*= mean_degree / mean(w)
    total = sum(w)
    side = [rand(rng) < share ? 1.0 : -1.0 for _ in 1:n]
    I, J, V = Int[], Int[], Float64[]
    for i in 1:n, j in i+1:n
        rand(rng) < min(1.0, w[i] * w[j] / total) || continue
        s = rand(rng) < beta ? side[i] * side[j] : (rand(rng) < noise_neg ? -1.0 : 1.0)
        push!(I, i, j); push!(J, j, i); push!(V, s, s)
    end
    A = sparse(I, J, V, n, n)
    keep = findall(>(0), vec(sum(abs.(A); dims = 2)))
    return A[keep, keep], side[keep]
end

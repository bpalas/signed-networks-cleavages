function two_camps(n)
    I, J, V = Int[], Int[], Float64[]
    for i in 1:n, j in i+1:n
        s = (i <= n ÷ 2) == (j <= n ÷ 2) ? 1.0 : -1.0
        push!(I, i, j); push!(J, j, i); push!(V, s, s)
    end
    return sparse(I, J, V, n, n)
end

@testset "edge_split and frustration on a balanced graph" begin
    A = two_camps(6)
    c = edge_split(A, [true, true, true, false, false, false])
    @test c == (neg_within = 0, neg_across = 9, pos_within = 6, pos_across = 0)
    @test frustration(c) == 0
end

@testset "cleavage_clauses on a perfect bipartition" begin
    for kind in (:adjacency, :regularized)
        s = cleavage_clauses(two_camps(10); kind)
        @test s.balance ≈ 1 atol = 1e-8
        @test s.coverage ≈ 1 atol = 1e-8
        @test s.frustration == 0
    end
end

@testset "planted cleavage beats its null, a random graph does not" begin
    rng = Xoshiro(3)
    A, _ = planted_signed(rng, 300, 12, 0.3, 0.8, 0.5)
    obs, sims, null = null_samples(cleavage_clauses, A, 20; rng)
    @test obs.frustration < minimum(s.frustration for s in sims)
    @test obs.balance > 0.5
    @test free_fraction(null) > 0.8
    B, _ = planted_signed(rng, 300, 12, 0.3, 0.0, 0.5)
    obs, sims, _ = null_samples(cleavage_clauses, B, 20; rng)
    @test abs(obs.frustration - mean(s.frustration for s in sims)) < 4 * std([s.frustration for s in sims])
end

@testset "triangle_balance" begin
    A = two_camps(8)
    tb = triangle_balance(A, fit_signed_null(A))
    @test tb.triangles == binomial(8, 3)
    @test tb.sign_mean == 1
end

@testset "top_eigenpairs Krylov matches dense" begin
    rng = MersenneTwister(2)
    n = 2500
    B = sprand(rng, n, n, 4 / n)
    B.nzval .= ifelse.(rand(rng, length(B.nzval)) .< 0.5, -1.0, 1.0)
    A = triu(B, 1) + triu(B, 1)'
    vals, vecs = top_eigenpairs(A, 2)
    F = eigen(Symmetric(Matrix(A)))
    @test vals ≈ [F.values[end], F.values[end-1]] rtol = 1e-8
    @test abs(dot(vecs[1], F.vectors[:, end])) ≈ 1 atol = 1e-6
    @test top_eigenvalues(A, 2) ≈ vals rtol = 1e-8
end

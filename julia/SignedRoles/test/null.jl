function random_topology(rng, n, avg_deg)
    B = sprand(rng, n, n, avg_deg / n)
    U = triu(B, 1)
    U.nzval .= 1.0
    return U + U'
end

positive_degree(A) = vec(sum(A .> 0; dims = 2))

@testset "signed null: fitted q reproduces positive degrees" begin
    for net_id in parity_ids()
        A = active_graph(load_network(joinpath(PARITY_DIR, "graphs", "$net_id.edges.arrow"))).signs
        null = fit_signed_null(A)
        @test null.max_error < 1e-6
        @test vec(sum(null.q; dims = 2)) ≈ positive_degree(A) atol = 1e-6
        @test null.q == null.q'
        @test all(0 .<= nonzeros(null.q) .<= 1)
    end
end

@testset "signed null: recovers planted node propensities" begin
    rng = MersenneTwister(3)
    n = 400
    T = random_topology(rng, n, 30)
    x_true = exp.(randn(rng, n))
    A = copy(T)
    rows = rowvals(A)
    for j in 1:n, idx in nzrange(A, j)
        i = rows[idx]
        i < j || continue
        s = rand(rng) < x_true[i] * x_true[j] / (1 + x_true[i] * x_true[j]) ? 1.0 : -1.0
        A[i, j] = s
        A[j, i] = s
    end
    null = fit_signed_null(A)
    free = isfinite.(null.x) .& (null.x .> 0)
    @test cor(log.(null.x[free]), log.(x_true[free])) > 0.8
end

@testset "signed null: samples keep topology and match k+ on average" begin
    A = active_graph(load_network(joinpath(PARITY_DIR, "graphs", "planted-200.edges.arrow"))).signs
    null = fit_signed_null(A)
    rng = Xoshiro(5)
    acc = zeros(size(A, 1))
    reps = 2000
    for _ in 1:reps
        S = sample_signs(null, rng)
        @test S == S'
        acc .+= positive_degree(S)
    end
    @test maximum(abs.(acc ./ reps .- positive_degree(A))) < 0.35
    @test sparse(abs.(sample_signs(null, rng))) == sparse(abs.(A))
end

@testset "purity p-values: pure nodes significant, mixed nodes much less" begin
    rng = MersenneTwister(1)
    n = 300
    T = random_topology(rng, n, 20)
    side = [i <= n ÷ 2 ? 1 : -1 for i in 1:n]
    purity = [isodd(i) ? 0.95 : 0.5 for i in 1:n]
    A = copy(T)
    rows = rowvals(A)
    for j in 1:n, idx in nzrange(A, j)
        i = rows[idx]
        i < j || continue
        coherent = side[i] == side[j] ? 1.0 : -1.0
        s = rand(rng) < (purity[i] + purity[j]) / 2 ? coherent : -coherent
        A[i, j] = s
        A[j, i] = s
    end
    pv = purity_pvalues(fit_signed_null(A), side; reps = 300)
    pure = isodd.(1:n)
    @test mean(pv[pure] .< 0.05) > 0.8
    # Mixed nodes still lean coherent through their pure neighbours.
    @test mean(pv[.!pure] .< 0.05) < 0.3
end

@testset "log-degree split" begin
    d = vcat(fill(5.0, 90), fill(80.0, 10))
    hi = log_degree_split(d)
    @test count(hi) == 10
    @test all(hi[91:end])
end

@testset "axis_roles with null roles" begin
    net = load_network(joinpath(PARITY_DIR, "graphs", "planted-200.edges.arrow"))
    rows = Tuple{Int,String,Float64}[]
    emit = (period, node, metric, value) -> push!(rows, (node, metric, value))
    p = only(periods(net))
    SignedRoles.axis_roles(net, p, Dict(:null_reps => 200, :null_lambda_reps => 20), emit)
    metric(m) = [(n, v) for (n, mm, v) in rows if mm == m]
    roles = metric("role")
    null_roles = metric("role_null")
    @test first.(null_roles) == first.(roles)
    @test all(in((1.0, 2.0, 3.0, 4.0)), last.(null_roles))
    @test all(0 .< last.(metric("purity_pvalue")) .<= 1)
    @test only(last.(metric("null_fit_error"))) < 1e-6
    # planted-200 has a clear axis, far above what degree-matched signs produce.
    @test only(last.(metric("lambda_1_null_z"))) > 3
end

@testset "signed Bethe Hessian recovers planted factions" begin
    A = active_graph(load_network(joinpath(PARITY_DIR, "graphs", "planted-200.edges.arrow"))).signs
    vals, vecs = bethe_smallest(A; k = 2)
    @test vals[1] < 0
    @test issorted(vals)
    x_bh = sides(vecs[:, 1])
    x_axis = sides(leading_eigen(A)[3])
    @test max(mean(x_bh .== x_axis), mean(x_bh .== -x_axis)) > 0.9
    big = random_topology(MersenneTwister(2), 2500, 8)
    vals_k, _ = bethe_smallest(big; k = 3)
    vals_d = eigvals(Symmetric(Matrix(bethe_hessian(big))))[1:3]
    @test vals_k ≈ vals_d atol = 1e-6
end

@testset "triangle counts by sign pattern" begin
    rng = MersenneTwister(4)
    T = random_topology(rng, 60, 12)
    A = copy(T)
    rows = rowvals(A)
    for j in 1:60, idx in nzrange(A, j)
        i = rows[idx]
        i < j || continue
        s = rand(rng) < 0.6 ? 1.0 : -1.0
        A[i, j] = s
        A[j, i] = s
    end
    brute = Dict(3 => 0, 1 => 0, -1 => 0, -3 => 0)
    M = Matrix(A)
    for i in 1:60, j in i+1:60, k in j+1:60
        if M[i, j] != 0 && M[j, k] != 0 && M[i, k] != 0
            brute[Int(M[i, j] + M[j, k] + M[i, k])] += 1
        end
    end
    t = triangle_counts(A)
    @test (t.ppp, t.ppn, t.pnn, t.nnn) == (brute[3], brute[1], brute[-1], brute[-3])
    g = global_sign_null(A)
    @test all(nonzeros(g.q) .≈ count(>(0), nonzeros(A)) / nnz(A))
end

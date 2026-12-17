@testset "antagonism_stats and permute_signs" begin
    A = two_camps(8)
    x = [1, 1, 1, 1, -1, -1, -1, 0]
    s = antagonism_stats(A, x)
    @test s.pol_e == 1 && s.cc_pos == 1 && s.cc_neg == 1
    @test s.assigned == 7 && s.edges == binomial(7, 2)
    B = permute_signs(A, Xoshiro(1))
    @test B == B' && (B .!= 0) == (A .!= 0)
    @test count(<(0), nonzeros(B)) == count(<(0), nonzeros(A))
end

@testset "Cl1: planted cleavage beats the procedural null, noise does not" begin
    rng = Xoshiro(5)
    A, _ = planted_signed(rng, 120, 10, 0.3, 0.8, 0.5)
    _, obs, sims = antagonism(A, 30; rng)
    @test empirical_p(obs.pol_e, [s.pol_e for s in sims]) < 0.05
    B, _ = planted_signed(rng, 120, 10, 0.3, 0.0, 0.5)
    _, obs, sims = antagonism(B, 30; rng)
    @test empirical_p(obs.pol_e, [s.pol_e for s in sims]) > 0.05
end

@testset "Cl4 concordance" begin
    @test concordance([1, 1, -1, -1], [1, 1, 2, 2]) == 1
    @test concordance([1, 1, -1, -1], [2, 2, 1, 1]) == 1
    @test concordance([1, -1, 1, -1], [1, 1, 2, 2]) == 0.5
    @test concordance([1, 1, 1, 1, 1, -1], [1, 1, 1, 2, 2, 2]) == 4 / 6
    obs, sims = anchoring(vcat(ones(Int, 20), -ones(Int, 20)), vcat(fill(1, 20), fill(2, 20)), 200; rng = Xoshiro(2))
    @test obs == 1 && empirical_p(obs, sims) < 0.01
end

@testset "Cl3 persistence" begin
    rng = Xoshiro(9)
    A, _ = planted_signed(rng, 150, 12, 0.3, 0.8, 0.5)
    n = size(A, 1)
    g = SignedRoles.ActiveGraph(collect(1:n), A, A)
    s = axis_stability([1.0, 2, -1, -2, 3, -3], [2.0, 4, -2, -4, 6, -6])
    @test s.r ≈ 1 && s.agreement == 1
    @test axis_stability([0.9, 0.1, 0.1, -0.1, -0.1, -0.9], [0.9, -0.1, -0.1, 0.1, 0.1, -0.9]).agreement ≈ 2 / 3
    @test isnan(axis_stability([1.0, -1], [1.0, -1]).agreement)
    obs, sims = persistence([g, g], 50; rng)
    t, st, m = only(obs)
    @test m == n && st.r ≈ 1
    @test empirical_p(st.r, [d[1].r for d in sims]) < 0.05
end

@testset "groups and topics companions" begin
    mktempdir() do dir
        path = write_network(dir; u = [0, 1], v = [1, 2], sign = [1, -1], t = [0, 0], n_nodes = 3)
        @test load_groups(path) === nothing && load_topics(path) === nothing
        Arrow.write(joinpath(dir, "toy.groups.arrow"), (node = [0, 1, 2, 0], t = [-1, -1, -1, 0], group = ["a", "a", "b", "c"]))
        Arrow.write(joinpath(dir, "toy.topics.arrow"),
                    (u = [0, 1], v = [1, 2], t = [0, 0], sign = Int8[1, -1], weight = [1.0, 2.0], topic = ["x", "y"]))
        g = load_groups(path)
        @test SignedRoles.groups_at(g, 0)[1] == "c" && SignedRoles.groups_at(g, 3)[3] == "b"
        tp = load_topics(path)
        @test tp.u == [1, 2] && tp.topic == ["x", "y"] && tp.sign == [1.0, -1.0]
    end
end

@testset "Cl2 alignment and pooled_adjacency" begin
    P = pooled_adjacency([1, 1, 2], [2, 2, 3], [1.0, -1.0, -1.0], [1.0, 1.0, 2.0], 3)
    @test nnz(P) == 2 && P[2, 3] == -1
    A = two_camps(12)
    x = vcat(ones(Int, 6), -ones(Int, 6))
    obs, sims, kind = alignment(A, x, 200; rng = Xoshiro(4))
    @test obs == 1 && kind == :sign_permutation && empirical_p(obs, sims) < 0.01
    N = sparse([1, 7, 2, 8], [7, 1, 8, 2], -ones(4), 12, 12)
    obs, sims, kind = alignment(N, x, 200; rng = Xoshiro(4))
    @test obs == 1 && kind == :side_permutation
end

@testset "null draws: per-replicate streams and early stop" begin
    a = SignedRoles.null_draws(r -> rand(r), Xoshiro(1), 120)
    b = SignedRoles.null_draws(r -> rand(r), Xoshiro(1), 120; batch = 7)
    @test length(a) == 120 && a == b
    stopped = SignedRoles.null_draws(r -> rand(r), Xoshiro(1), 1000; stop = SignedRoles.exceeded(0.5, 10))
    @test length(stopped) == 50 && stopped == a[1:50]
    @test length(SignedRoles.null_draws(r -> rand(r), Xoshiro(1), 1000; stop = SignedRoles.exceeded(2.0, 10))) == 1000
    A = two_camps(12)
    x = vcat(ones(Int, 6), -ones(Int, 6))
    @test length(alignment(A, x, 1000; rng = Xoshiro(4), h = 10)[2]) == 1000
    @test length(anchoring(x, vcat(fill(1, 3), fill(2, 3), fill(1, 3), fill(2, 3)), 1000; h = 10)[2]) < 1000
end

@testset "leading_eigen: Krylov matches the full decomposition" begin
    A = permute_signs(two_camps(300), Xoshiro(2))
    l1, l2, u = leading_eigen(A)
    F = eigen(Symmetric(Matrix(A)))
    v = F.vectors[:, end]
    v[argmax(abs.(v))] < 0 && (v .*= -1)
    @test l1 ≈ F.values[end] && l2 ≈ F.values[end-1] && u ≈ v
end

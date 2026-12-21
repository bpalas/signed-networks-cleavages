using Test
using Arrow
using LinearAlgebra
using Random
using SparseArrays
using Statistics
using SignedRoles

function write_network(dir; u, v, sign, t, n_nodes)
    path = joinpath(dir, "toy.edges.arrow")
    Arrow.write(path, (u = u, v = v, sign = Int8.(sign), weight = ones(length(u)), t = t);
        metadata = Dict("network_id" => "toy", "domain" => "test", "source" => "test",
            "builder" => "test", "n_nodes" => string(n_nodes)))
    return path
end

@testset "load_network" begin
    mktempdir() do dir
        path = write_network(dir; u = [0, 0, 1], v = [1, 2, 2], sign = [1, -1, -1],
            t = [0, 0, 1], n_nodes = 4)
        net = load_network(path)
        @test net.n_nodes == 4
        @test net.u == [1, 1, 2]
        @test periods(net) == [0, 1]
    end
end

@testset "load_network rejects bad edges" begin
    mktempdir() do dir
        path = write_network(dir; u = [1], v = [0], sign = [1], t = [0], n_nodes = 2)
        @test_throws ErrorException load_network(path)
    end
end

@testset "summary op" begin
    mktempdir() do dir
        write_network(dir; u = [0, 0, 1], v = [1, 2, 2], sign = [1, -1, -1],
            t = [0, 0, 1], n_nodes = 4)
        manifest = joinpath(dir, "manifest.json")
        write(manifest, """{"batch_id": "b", "output": "out.arrow",
            "tasks": [{"task_id": "t0", "network": "toy.edges.arrow", "op": "summary", "params": {}}]}""")
        out = Arrow.Table(run_manifest(manifest; root = dir))
        pooled = Dict(m => v for (m, v, t) in zip(out.metric, out.value, out.t) if t == -1)
        @test pooled["n_edges"] == 3
        @test pooled["n_active_nodes"] == 3
        @test pooled["frac_negative"] ≈ 2 / 3
        @test count(==(1), out.t) == 4
        @test all(==(-1), out.node)
    end
end

@testset "Krylov path matches dense eigen" begin
    rng = MersenneTwister(1)
    n = 2500
    B = sprand(rng, n, n, 4 / n)
    B.nzval .= ifelse.(rand(rng, length(B.nzval)) .< 0.5, -1.0, 1.0)
    A = triu(B, 1) + triu(B, 1)'
    l1, l2, u = leading_eigen(A)
    F = eigen(Symmetric(Matrix(A)))
    @test l1 ≈ F.values[end] rtol = 1e-8
    @test l2 ≈ F.values[end-1] rtol = 1e-8
    @test abs(dot(u, F.vectors[:, end])) ≈ 1 atol = 1e-6
end

@testset "axis_roles op on a two-faction graph" begin
    mktempdir() do dir
        u = Int[]; v = Int[]; s = Int[]
        for i in 0:9, j in i+1:9
            push!(u, i); push!(v, j); push!(s, (i < 5) == (j < 5) ? 1 : -1)
        end
        write_network(dir; u, v, sign = s, t = zeros(Int, length(u)), n_nodes = 10)
        manifest = joinpath(dir, "manifest.json")
        write(manifest, """{"batch_id": "b", "output": "out.arrow",
            "tasks": [{"task_id": "t0", "network": "toy.edges.arrow", "op": "axis_roles", "params": {}}]}""")
        out = Arrow.Table(run_manifest(manifest; root = dir))
        get_metric(m) = [(n, val) for (n, met, val) in zip(out.node, out.metric, out.value) if met == m]
        net_level = Dict(m => val for (n, m, val) in zip(out.node, out.metric, out.value) if n == -1)
        @test net_level["kappa"] ≈ 1.0
        side = Dict(get_metric("side"))
        @test length(unique(side[n] for n in 0:4)) == 1
        @test side[0] == -side[5]
        @test all(val ≈ 1.0 for (_, val) in get_metric("p_norm"))
    end
end

include("parity.jl")

include("null.jl")

include("cleavage.jl")

include("df4.jl")

include("supra.jl")

@testset "Topic dimensionality and rotation" begin
    a = [1, 1, -1, -1]
    b = [1, -1, 1, -1]
    aligned = topic_dimensions(hcat(a, -a, 3a .+ 1))
    crossed = topic_dimensions(hcat(a, b, a))
    rotated = topic_dimensions(hcat(b, b, b))
    @test aligned.dimension ≈ 1
    @test crossed.dimension ≈ 1.8
    @test crossed.alignment ≈ 2/3
    @test axis_rotation(aligned, crossed) < 1e-12
    @test axis_rotation(aligned, rotated) ≈ 1
    @test isnan(axis_rotation(aligned, topic_dimensions(hcat(a, b))))
    @test_throws ArgumentError topic_dimensions(hcat(a, ones(4)))

    # Actor 5 only appears in the first period. All comparisons use the other four.
    edges = [(i, j, t, topic) for t in 0:1 for topic in ["A", "B", "C"]
             for i in 1:4 for j in (i+1):(5-t)]
    blocks = [a; 1]
    topics = (u = first.(edges), v = getindex.(edges, 2), t = getindex.(edges, 3),
              topic = last.(edges), sign = [Float64(blocks[i]*blocks[j]) for (i,j,_,_) in edges])
    rows = topic_trajectory(topics)
    @test all(row -> row.actors == 4 && row.dimension ≈ 1, rows)
    @test isnan(rows[1].rotation) && rows[2].rotation < 1e-12
    @test all(row -> row.dimension ≈ 1, topic_trajectory(topics; regularized = true))
    @test_throws ArgumentError topic_trajectory(topics; min_degree = 4)
end

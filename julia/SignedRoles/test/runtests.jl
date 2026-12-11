using Test
using Arrow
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

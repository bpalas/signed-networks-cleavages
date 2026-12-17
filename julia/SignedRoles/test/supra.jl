function two_camp_layer(nodes, camp)
    u, v, s = Int[], Int[], Float64[]
    for (a, i) in enumerate(nodes), j in nodes[a+1:end]
        push!(u, i); push!(v, j); push!(s, camp[i] == camp[j] ? 1.0 : -1.0)
    end
    n = length(nodes)
    index = Dict(x => k for (k, x) in enumerate(nodes))
    iu, iv = [index[x] for x in u], [index[x] for x in v]
    A = sparse(vcat(iu, iv), vcat(iv, iu), vcat(s, s), n, n)
    return ActiveGraph(nodes, A, A)
end

@testset "supra-Laplacian of balanced layers is singular with consistent sides" begin
    camp = Dict(i => i <= 6 ? 1 : -1 for i in 1:12)
    graphs = [two_camp_layer(collect(1:12), camp), two_camp_layer(collect(3:12), camp)]
    L, offsets = supra_laplacian(graphs, 1.0)
    @test L ≈ L'
    @test offsets == [0, 12]
    res = supra_axis(graphs, 1.0)
    @test res.lambda_1 ≈ 0 atol = 1e-8
    x = vcat(res.copies...)
    nodes = vcat(graphs[1].nodes, graphs[2].nodes)
    @test length(unique(sign(x[k]) * camp[nodes[k]] for k in eachindex(x))) == 1
    f = side_flips(graphs[1].nodes, res.copies[1], graphs[2].nodes, res.copies[2])
    @test f.common == 10 && f.flip == 0
end

@testset "coupling resolves the global sign that separate layers leave free" begin
    camp = Dict(i => i <= 6 ? 1 : -1 for i in 1:12)
    flipped = Dict(i => -c for (i, c) in camp)
    graphs = [two_camp_layer(collect(1:12), camp), two_camp_layer(collect(1:12), flipped)]
    res = supra_axis(graphs, 0.5)
    @test res.lambda_1 ≈ 0 atol = 1e-8
    @test side_flips(graphs[1].nodes, res.copies[1], graphs[2].nodes, res.copies[2]).flip == 0
end

@testset "a node that switches camp is the flip the coupling pays for" begin
    camp = Dict(i => i <= 6 ? 1 : -1 for i in 1:12)
    moved = merge(camp, Dict(1 => -1))
    graphs = [two_camp_layer(collect(1:12), camp), two_camp_layer(collect(1:12), moved)]
    res = supra_axis(graphs, 0.05)
    @test res.lambda_1 > 0
    f = side_flips(graphs[1].nodes, res.copies[1], graphs[2].nodes, res.copies[2])
    @test f.flip ≈ 1 / 12
    lambdas, mass = supra_modes(graphs, 0.05, 3)
    @test issorted(lambdas) && all(sum(mass; dims = 2) .≈ 1)
end

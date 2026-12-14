const PARITY_DIR = normpath(joinpath(@__DIR__, "..", "..", "..", "tests", "parity"))
const THESIS_ROLES = Dict(
    "nucleo_organizador" => "organizer",
    "disputado" => "disputed",
    "periferia_leal" => "loyal_periphery",
    "marginal" => "marginal",
)

function reference_table(net_id)
    table = Arrow.Table(read(joinpath(PARITY_DIR, "reference", "$net_id.axis_roles.arrow")))
    meta = Arrow.getmetadata(table)
    order = sortperm(collect(table.node))
    col(name) = collect(getproperty(table, name))[order]
    return (; side = Int.(col(:side)), p_norm = col(:p_norm), role = col(:rol_plano),
        lambda_1 = parse(Float64, meta["lambda_1"]), kappa = parse(Float64, meta["kappa"]),
        min_deg = parse(Int, meta["min_deg"]))
end

parity_ids() = sort!([replace(f, ".edges.arrow" => "")
    for f in readdir(joinpath(PARITY_DIR, "graphs")) if endswith(f, ".edges.arrow")])

@testset "parity with thesis: axis and p_norm" begin
    ids = parity_ids()
    @test !isempty(ids)
    for net_id in ids
        @testset "$net_id" begin
            ref = reference_table(net_id)
            graph = active_graph(load_network(joinpath(PARITY_DIR, "graphs", "$net_id.edges.arrow")))
            @test length(graph.nodes) == length(ref.side)
            lambda_1, lambda_2, u = leading_eigen(graph.signs)
            @test lambda_1 ≈ ref.lambda_1 rtol = 1e-8
            # The thesis kappa uses eigsh with tol=1e-3, so it is only approximate.
            @test kappa(lambda_1, lambda_2) ≈ ref.kappa atol = 5e-3

            x = sides(u)
            flip = sum(x .== ref.side) >= sum(x .== -ref.side) ? 1 : -1
            x .*= flip
            settled = abs.(u) .> 1e-8
            @test all(x[settled] .== ref.side[settled])

            plane = plane_roles(graph.signs, ref.side; min_deg = ref.min_deg)
            ref_eligible = .!ismissing.(ref.p_norm) .& .!isnan.(coalesce.(ref.p_norm, NaN))
            @test plane.eligible == ref_eligible
            e = findall(ref_eligible)
            @test plane.p_norm[e] ≈ Float64.(ref.p_norm[e]) atol = 1e-12
            @test plane.roles[e] == [THESIS_ROLES[r] for r in ref.role[e]]
        end
    end
end

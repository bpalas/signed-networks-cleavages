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

function pcd_trace(net_id)
    table = Arrow.Table(read(joinpath(PARITY_DIR, "reference", "$net_id.pcd_trace.arrow")))
    meta = Arrow.getmetadata(table)
    order = sortperm(collect(table.node))
    sweeps = parse(Int, meta["sweeps"])
    orders = [collect(getproperty(table, Symbol("order_$(s)"))) .+ 1 for s in 0:sweeps-1]
    params = PCDParams(; k = parse(Int, meta["k"]), alpha = parse(Float64, meta["alpha"]),
        beta = parse(Float64, meta["beta"]), max_iter = parse(Int, meta["max_iter"]))
    return (; x0 = Int.(collect(table.x0)[order]), x = Int.(collect(table.x)[order]), orders, sweeps, params,
        objective = parse(Float64, meta["objective"]))
end

function pcd_run(net_id)
    table = Arrow.Table(read(joinpath(PARITY_DIR, "reference", "$net_id.pcd_run.arrow")))
    order = sortperm(collect(table.node))
    return (; x = Int.(collect(table.x)[order]),
        objective = parse(Float64, Arrow.getmetadata(table)["objective"]))
end

@testset "parity with thesis: PCD" begin
    for net_id in parity_ids()
        @testset "$net_id" begin
            graph = active_graph(load_network(joinpath(PARITY_DIR, "graphs", "$net_id.edges.arrow")))
            ref = pcd_trace(net_id)
            x, f, sweeps = pcd_local_search(graph.signs, ref.x0, ref.params, s -> ref.orders[s])
            @test x == ref.x
            @test f ≈ ref.objective atol = 1e-9
            @test sweeps == ref.sweeps
            @test pcd_objective(graph.signs, ref.x, ref.params) ≈ ref.objective atol = 1e-9

            # Restart streams differ from numpy's, and single restarts vary widely
            # on graphs without a clear axis, so the full run is checked on the
            # quality of the optimum: with enough restarts Julia must reach at
            # least the thesis optimum (5 restarts).
            run = pcd_run(net_id)
            @test pcd_objective(graph.signs, [v == 1 ? 1 : v == -1 ? 2 : 0 for v in run.x],
                ref.params) ≈ run.objective atol = 1e-9
            _, fj = run_pcd(graph.signs, ref.params; n_restarts = 50,
                init_sides = sides(leading_eigen(graph.signs)[3]))
            @test fj >= run.objective - 1e-9
        end
    end
end

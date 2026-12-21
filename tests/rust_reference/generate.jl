# Run from the repository root. Write only into a fresh destination.
using Arrow, JSON3, LinearAlgebra, Random, SignedRoles, SparseArrays
BLAS.set_num_threads(1)
length(ARGS) == 1 || error("usage: generate.jl <new-directory>")
out = mkdir(only(ARGS))
id = "cl1-small"
path = joinpath(out, "$id.edges.arrow")

# Node 3 is isolated. The pair (0,1) changes sign in the excluded period.
nodes = setdiff(0:10, [3])
edges = [(nodes[i], nodes[j], t, Int8((i <= 5) == (j <= 5) ? 1 : -1) *
          Int8(t == 1 && i == 1 && j == 2 ? -1 : 1))
         for t in 0:1 for i in 1:(10-t) for j in (i+1):(10-t)]
Arrow.write(path, (u=first.(edges), v=getindex.(edges, 2), sign=last.(edges),
                   weight=Float64.(eachindex(edges)), t=getindex.(edges, 3)),
            file=true, metadata=["network_id"=>id, "n_nodes"=>"11", "domain"=>"synthetic",
                                 "source"=>"planted", "builder"=>"rust-reference-v1"])
net = load_network(path)
graphs = [active_graph(slice(net, t)) for t in periods(net)]
@assert length.(getfield.(graphs, :nodes)) == [10, 9]
A = graphs[1].signs
n = size(A, 1)
x, obs, draws = antagonism(A, 51; h=10)
@assert length(draws) == 51
@assert draws == antagonism(A, 51; h=0)[3]

# Record every permutation as indices in upper triangle CSC order, zero based.
i, j, signs = findnz(triu(A, 1))
seeds = rand(Xoshiro(11), UInt64, 51)
trace = map(eachindex(seeds)) do r
    order = randperm(Xoshiro(seeds[r]), length(i))
    B = permute_signs(A, Xoshiro(seeds[r]))
    @assert findnz(triu(B, 1))[3] == signs[order]
    side = pcd_bipartition(B)
    @assert isequal(antagonism_stats(B, side), draws[r])
    (; permutation=order .- 1, side, stats=draws[r])
end

# Replay one local search independently of the implementation's RNG.
rng = Xoshiro(7)
initial = rand(rng, 0:2, n)
orders = Vector{Int}[]
labels, objective, _ = pcd_local_search(A, initial, PCDParams(beta=1/n),
                                       _ -> push!(orders, randperm(rng, n))[end])
neutral = copy(x)
neutral[1] = 0
# First block already has ten exceedances in this synthetic stopping test.
stop = SignedRoles.exceeded(0.5, 10)
early = SignedRoles.null_draws(_ -> 0.5, Xoshiro(11), 51; stop)
@assert length(early) == 50
data = (; format=1, julia=string(VERSION), reference="12d5b96cc15d4105b7093b2e2a1f2d29fd7341f7",
        active=[g.nodes .- 1 for g in graphs], side=x, stats=obs, trace,
        neutral=(; side=neutral, stats=antagonism_stats(A, neutral)),
        pcd=(; initial, orders=[o .- 1 for o in orders], labels, objective),
        stopping=(; budget=51, h=10, early=length(early), partial=length(draws)))
JSON3.write(joinpath(out, "reference.json"), data)

# Validation only. Cl4 receives either Julia sides or Rust sides on identical nodes.
using SignedRoles, Arrow, JSON3, Random, Statistics, Printf, LinearAlgebra
BLAS.set_num_threads(1)
const CL1_REPS = parse(Int, ARGS[2])
const REPS_PERM = parse(Int, ARGS[3])
const MIN_GROUP = 5
include("df4_rows.jl")

function compare_run(run, networks, baseline)
    folder = String(run.folder)
    table = Arrow.Table(read(joinpath(folder, "sides.arrow")))
    sides = Dict{Tuple{String,Int,Int},Int}()
    for (id,t,node,x) in zip(table.network_id,table.t,table.node,table.side)
        key = (String(id),Int(t),Int(node)+1)
        haskey(sides,key) && error("duplicate Rust side $key")
        x in -1:1 || error("invalid Rust side")
        sides[key] = x
    end
    open(joinpath(folder,"paired.csv"),"w") do io
        println(io,"network_id,unit,n,agreement,neutral_disagreement,julia_cl1_seconds")
        open(joinpath(folder,"julia.csv"),"w") do ref
            open(joinpath(folder,"rust_cl4.csv"),"w") do hybrid
                for stream in (ref,hybrid)
                    println(stream,"network_id,clause,unit,statistic,obs,null_mean,null_sd,p,null,reps,n")
                end
                for net in networks, t in periods(net)
                    g = active_graph(slice(net,t))
                    n = length(g.nodes)
                    n >= 10 || continue
                    id = net.network_id
                    rx = [pop!(sides,(id,t,node)) for node in g.nodes]
                    pcd(A) = pcd_bipartition(A; seed=Int(run.pcd_seed))
                    elapsed = @elapsed x, obs, sims = antagonism(g.signs, CL1_REPS;
                        rng=Xoshiro(Int(run.null_seed)), pcd, h=Int(run.h))
                    key = (id, t, run.pcd_seed)
                    if run.h == 0
                        baseline[key] = (x, rx)
                    else
                        baseline[key] == (x, rx) || error("stopping changed sides for $key")
                    end
                    for f in (:pol_e,:cc_pos,:cc_neg)
                        emit(ref,id,"cl1",t,string(f),getfield(obs,f),[getfield(s,f) for s in sims],"sign_permutation_pcd",n)
                    end
                    emit(ref,id,"cl1",t,"assigned_share",obs.assigned/n,[s.assigned/n for s in sims],"sign_permutation_pcd",n)
                    groups = Dict(t=>Dict(i=>(i<=net.n_nodes÷2 ? "A" : "B") for i in g.nodes))
                    anchoring_rows(ref,id,t,g,x,groups,Int(run.h))
                    anchoring_rows(hybrid,id,t,g,rx,groups,Int(run.h))
                    agreement = max(count(x .== rx),count(x .== .-rx))/n
                    neutral = count((x .== 0) .!= (rx .== 0))/n
                    println(io,join((id,t,n,agreement,neutral,elapsed),","))
                end
            end
        end
    end
    isempty(sides) || error("unexpected Rust sides")
end

networks = load_network.(ARGS[4:end])
baseline = Dict()
for run in JSON3.read(read(ARGS[1],String))
    compare_run(run,networks,baseline)
end

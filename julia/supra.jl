using SignedRoles
using SparseArrays, Statistics, Printf, LinearAlgebra

length(ARGS) == 2 || error("usage: julia --project=julia/SignedRoles julia/supra.jl <out.csv> <network.edges.arrow>")

const OMEGAS = parse.(Float64, split(get(ENV, "SUPRA_OMEGAS", "0.01,0.03,0.1,0.3,1,3"), ","))
const MIN_GROUP = 5
const MODES = parse(Int, get(ENV, "SUPRA_MODES", "8"))

fmt(x) = isnan(x) ? "NaN" : @sprintf("%.5f", x)

function layer_concordance(g, x, groups, t)
    groups === nothing && return NaN
    gt = SignedRoles.groups_at(groups, t)
    idx = [i for i in eachindex(g.nodes) if haskey(gt, g.nodes[i])]
    names = [gt[g.nodes[i]] for i in idx]
    keep = [k for k in unique(names) if count(==(k), names) >= MIN_GROUP]
    length(keep) >= 2 || return NaN
    code = Dict(k => c for (c, k) in enumerate(sort(keep)))
    sel = [j for j in eachindex(idx) if haskey(code, names[j])]
    side = [x[idx[j]] >= 0 ? 1 : -1 for j in sel]
    return concordance(side, [code[names[j]] for j in sel])
end

frustration_of(g, x) = frustration(edge_split(g.signs, x .>= 0))

agreement(x, y) = (s = mean(sign.(x) .== sign.(y)); max(s, 1 - s))

function main(out, path)
    net = load_network(path)
    id = net.network_id
    groups = load_groups(path)
    ts = [t for t in periods(net) if length(unique(vcat(slice(net, t).u, slice(net, t).v))) >= 10]
    graphs = [active_graph(slice(net, t)) for t in ts]
    own = [layer_axis(g) for g in graphs]

    stem = replace(out, r"\.csv$" => "")
    cio = open("$stem-copies.csv", "w")
    println(cio, "omega,t,node,supra,layer")
    mio = open("$stem-modes.csv", "w")
    println(mio, "omega,mode,lambda,t,mass")
    open(out, "w") do io
        println(io, "network_id,omega,t,n,mass,frustration,frustration_layer,concordance,concordance_layer,agreement_layer")
        open("$stem-transitions.csv", "w") do tio
            println(tio, "network_id,omega,t,common,flip,flip_involved,flip_layer")
            open("$stem-spectrum.csv", "w") do sio
                println(sio, "network_id,omega,lambda_1,lambda_2,layers,copies")
                for omega in OMEGAS
                    t0 = time()
                    res = supra_axis(graphs, omega)
                    println(sio, join([id, fmt(omega), fmt(res.lambda_1), fmt(res.lambda_2),
                                       string(length(graphs)), string(sum(length, res.copies))], ","))
                    for (l, g) in enumerate(graphs)
                        x = res.copies[l]
                        println(io, join([id, fmt(omega), string(ts[l]), string(length(g.nodes)),
                            fmt(sum(abs2, x)), fmt(frustration_of(g, x)), fmt(frustration_of(g, own[l])),
                            fmt(layer_concordance(g, x, groups, ts[l])),
                            fmt(layer_concordance(g, own[l], groups, ts[l])), fmt(agreement(x, own[l]))], ","))
                    end
                    for (l, g) in enumerate(graphs), (i, node) in enumerate(g.nodes)
                        println(cio, join([fmt(omega), string(ts[l]), string(node - 1), fmt(res.copies[l][i]), fmt(own[l][i])], ","))
                    end
                    for l in 1:length(graphs)-1
                        s = side_flips(graphs[l].nodes, res.copies[l], graphs[l+1].nodes, res.copies[l+1])
                        o = side_flips(graphs[l].nodes, own[l], graphs[l+1].nodes, own[l+1])
                        flip_layer = isnan(o.flip) ? NaN : min(o.flip, 1 - o.flip)
                        println(tio, join([id, fmt(omega), string(ts[l]), string(s.common),
                                           fmt(s.flip), fmt(s.flip_involved), fmt(flip_layer)], ","))
                    end
                    lambdas, mass = supra_modes(graphs, omega, MODES)
                    for j in eachindex(lambdas), l in eachindex(graphs)
                        println(mio, join([fmt(omega), string(j), fmt(lambdas[j]), string(ts[l]), fmt(mass[j, l])], ","))
                    end
                    @printf("%s omega=%.3f lambda_1=%.5f lambda_2=%.5f (%.1fs)\n", id, omega, res.lambda_1, res.lambda_2, time() - t0)
                end
            end
        end
    end
    close(cio)
    close(mio)
end

main(ARGS[1], ARGS[2])

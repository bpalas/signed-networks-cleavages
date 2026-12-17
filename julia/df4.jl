using SignedRoles
using SparseArrays, Statistics, Printf, LinearAlgebra

# Replicates run on Julia threads; BLAS threads on top oversubscribe the cores.
BLAS.set_num_threads(1)

length(ARGS) >= 2 || error("usage: julia --project=julia/SignedRoles julia/df4.jl <out.csv> <network.edges.arrow>...")

const REPS_PCD = parse(Int, get(ENV, "DF4_REPS_PCD", "200"))
const REPS_PERM = parse(Int, get(ENV, "DF4_REPS_PERM", "1000"))
const REPS_LARGE = parse(Int, get(ENV, "DF4_REPS_LARGE", "50"))
const LARGE = parse(Int, get(ENV, "DF4_LARGE", "1000"))
const MIN_GROUP = parse(Int, get(ENV, "DF4_MIN_GROUP", "5"))
const SEQ_H = parse(Int, get(ENV, "DF4_SEQ_H", "0"))
const MIN_NODES = 10

fmt(x) = isnan(x) ? "NaN" : @sprintf("%.5f", x)
reps(base, n) = n > LARGE ? min(base, REPS_LARGE) : base

function emit(io, id, clause, unit, stat, obs, sims, null, n)
    s = filter(!isnan, collect(Float64, sims))
    println(io, join([id, clause, string(unit), stat, fmt(obs),
                      isempty(s) ? "NaN" : fmt(mean(s)), length(s) < 2 ? "NaN" : fmt(std(s)),
                      fmt(empirical_p(obs, s)), null, string(length(s)), string(n)], ","))
end

function anchoring_rows(io, id, t, g, x, groups)
    gt = SignedRoles.groups_at(groups, t)
    idx = [i for i in eachindex(g.nodes) if x[i] != 0 && haskey(gt, g.nodes[i])]
    names = [gt[g.nodes[i]] for i in idx]
    sizes = Dict(k => count(==(k), names) for k in unique(names))
    keep = [k for (k, c) in sizes if c >= MIN_GROUP]
    length(keep) >= 2 || return
    code = Dict(k => c for (c, k) in enumerate(sort(keep)))
    sel = [j for j in eachindex(idx) if haskey(code, names[j])]
    obs, sims = anchoring(x[idx[sel]], [code[names[j]] for j in sel], REPS_PERM; h = SEQ_H)
    emit(io, id, "cl4", t, "concordance", obs, sims, "label_permutation", length(sel))
end

function alignment_rows(io, id, topics)
    nodes = sort!(unique(vcat(topics.u, topics.v)))
    local_index = Dict(v => i for (i, v) in enumerate(nodes))
    lu, lv, m = [local_index[a] for a in topics.u], [local_index[b] for b in topics.v], length(nodes)
    names = sort!(unique(topics.topic))
    length(names) >= 2 || return
    for T in names
        inT = topics.topic .== T
        AT = pooled_adjacency(lu[inT], lv[inT], topics.sign[inT], topics.weight[inT], m)
        nnz(AT) == 0 && continue
        out = .!inT
        Aw = pooled_adjacency(lu[out], lv[out], topics.sign[out], topics.weight[out], m)
        active = findall(>(0), vec(sum(abs.(Aw); dims = 2)))
        length(active) < MIN_NODES && continue
        # Without both signs in the rest of the network there is no antagonism
        # to estimate the axis from (a layer that holds all the negative edges).
        (any(>(0), nonzeros(Aw)) && any(<(0), nonzeros(Aw))) || continue
        x = zeros(Int, m)
        x[active] = pcd_bipartition(Aw[active, active])
        obs, sims, kind = alignment(AT, x, reps(REPS_PERM, length(active)); h = SEQ_H)
        emit(io, id, "cl2", T, "align", obs, sims, string(kind), nnz(AT) ÷ 2)
    end
end

open(ARGS[1], "w") do io
    println(io, "network_id,clause,unit,statistic,obs,null_mean,null_sd,p,null,reps,n")
    for path in ARGS[2:end]
        net = load_network(path)
        id = net.network_id
        groups, topics = load_groups(path), load_topics(path)
        graphs = [(t, active_graph(slice(net, t))) for t in periods(net)]
        filter!(((_, g),) -> length(g.nodes) >= MIN_NODES, graphs)
        for (t, g) in graphs
            n = length(g.nodes)
            x, obs, sims = antagonism(g.signs, reps(REPS_PCD, n); h = SEQ_H)
            for f in (:pol_e, :cc_pos, :cc_neg)
                emit(io, id, "cl1", t, string(f), getfield(obs, f), [getfield(s, f) for s in sims], "sign_permutation_pcd", n)
            end
            emit(io, id, "cl1", t, "assigned_share", obs.assigned / n, [s.assigned / n for s in sims], "sign_permutation_pcd", n)
            groups === nothing || anchoring_rows(io, id, t, g, x, groups)
            flush(io)
        end
        if length(graphs) >= 2
            ts = first.(graphs)
            obs, sims = persistence(last.(graphs), reps(REPS_PERM, maximum(length(g.nodes) for (_, g) in graphs)); h = SEQ_H)
            for (k, s, m) in obs
                unit = "$(ts[k])-$(ts[k+1])"
                emit(io, id, "cl3", unit, "r", s.r, [haskey(d, k) ? d[k].r : NaN for d in sims], "sign_permutation", m)
                emit(io, id, "cl3", unit, "agreement", s.agreement, [haskey(d, k) ? d[k].agreement : NaN for d in sims], "sign_permutation", m)
            end
        end
        topics === nothing || alignment_rows(io, id, topics)
        flush(io)
        println("done ", path)
        flush(stdout)
    end
end

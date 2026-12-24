# Shared by the production driver and the R4 comparison.
fmt(x) = isnan(x) ? "NaN" : @sprintf("%.5f", x)

function emit(io, id, clause, unit, stat, obs, sims, null, n)
    s = filter(!isnan, collect(Float64, sims))
    println(io, join([id, clause, string(unit), stat, fmt(obs),
                      isempty(s) ? "NaN" : fmt(mean(s)), length(s) < 2 ? "NaN" : fmt(std(s)),
                      fmt(empirical_p(obs, s)), null, string(length(s)), string(n)], ","))
end

function anchoring_rows(io, id, t, g, x, groups, h)
    gt = SignedRoles.groups_at(groups, t)
    idx = [i for i in eachindex(g.nodes) if x[i] != 0 && haskey(gt, g.nodes[i])]
    names = [gt[g.nodes[i]] for i in idx]
    sizes = Dict(k => count(==(k), names) for k in unique(names))
    keep = [k for (k, c) in sizes if c >= MIN_GROUP]
    length(keep) >= 2 || return
    code = Dict(k => c for (c, k) in enumerate(sort(keep)))
    sel = [j for j in eachindex(idx) if haskey(code, names[j])]
    obs, sims = anchoring(x[idx[sel]], [code[names[j]] for j in sel], REPS_PERM; h = h)
    emit(io, id, "cl4", t, "concordance", obs, sims, "label_permutation", length(sel))
end

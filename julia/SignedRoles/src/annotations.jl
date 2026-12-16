# Optional companions of <id>.edges.arrow (shared/schema.md): external node
# groups for Cl4 and topic-labelled interactions for Cl2.

companion(edges_path, kind) = replace(edges_path, r"\.edges\.arrow$" => ".$kind.arrow")

"""Group of each node, as Dict(t => Dict(node => group)); t = -1 holds the
groups fixed for every period. Nothing when the file is absent."""
function load_groups(edges_path::AbstractString)
    path = companion(edges_path, "groups")
    isfile(path) || return nothing
    table = Arrow.Table(read(path))
    out = Dict{Int,Dict{Int,String}}()
    for (node, t, group) in zip(table.node, table.t, table.group)
        get!(out, Int(t), Dict{Int,String}())[Int(node) + 1] = String(group)
    end
    return out
end

groups_at(groups, t) = haskey(groups, t) ? groups[t] : get(groups, -1, Dict{Int,String}())

"""Topic-labelled interactions as a named tuple of columns (1-based nodes).
Nothing when the file is absent."""
function load_topics(edges_path::AbstractString)
    path = companion(edges_path, "topics")
    isfile(path) || return nothing
    table = Arrow.Table(read(path))
    return (u = Int.(table.u) .+ 1, v = Int.(table.v) .+ 1, t = Int.(table.t),
            sign = Float64.(table.sign), weight = Float64.(table.weight), topic = String.(table.topic))
end

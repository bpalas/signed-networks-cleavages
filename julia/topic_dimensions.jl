using SignedRoles, LinearAlgebra
BLAS.set_num_threads(1)

length(ARGS) >= 2 || error("usage: topic_dimensions.jl <out.csv> <network.edges.arrow>...")
min_degree = parse(Int, get(ENV, "TOPIC_MIN_DEGREE", "1"))
regularized = parse(Bool, get(ENV, "TOPIC_REGULARIZED", "false"))
open(ARGS[1], "w") do io
    println(io, "network_id,t,actors,dimension,alignment,gap,layer_gap,rotation")
    for path in ARGS[2:end]
        topics = load_topics(path)
        isnothing(topics) && error("missing topics for $path")
        id = load_network(path).network_id
        for row in topic_trajectory(topics; min_degree, regularized)
            println(io, join((id, values(row)...), ","))
        end
    end
end

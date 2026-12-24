# Synthetic static fixtures only. Keep node identifiers in the Arrow convention.
using SignedRoles, LinearAlgebra
BLAS.set_num_threads(1)
open(ARGS[1], "w") do io
    println(io, "network_id,seed,node,side")
    for path in ARGS[2:end]
        net = load_network(path)
        only(periods(net)) == 0 || error("expected static fixture")
        g = active_graph(net)
        for seed in Iterators.flatten((42:46, 100:199))
            x = pcd_bipartition(g.signs; seed)
            for (node, side) in zip(g.nodes, x)
                println(io, join((net.network_id, seed, node-1, side), ","))
            end
        end
    end
end

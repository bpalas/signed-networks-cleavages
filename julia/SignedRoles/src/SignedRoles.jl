module SignedRoles

using Arrow
using JSON3
using KrylovKit
using LinearAlgebra
using Random
using SparseArrays
using Statistics
using Tables

include("network.jl")
include("results.jl")
include("axis.jl")
include("pcd.jl")
include("ops.jl")
include("batch.jl")

export SignedNetwork, load_network, periods, OPS, run_manifest
export active_graph, leading_eigen, kappa, sides, plane_roles, ROLE_CODES
export PCDParams, pcd_objective, pcd_local_search, run_pcd

end

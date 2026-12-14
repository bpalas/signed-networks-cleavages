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
include("null.jl")
include("bethe.jl")
include("ops.jl")
include("batch.jl")

export SignedNetwork, load_network, periods, OPS, run_manifest
export active_graph, leading_eigen, kappa, sides, plane_roles, ROLE_CODES
export PCDParams, pcd_objective, pcd_local_search, run_pcd
export SignedNull, fit_signed_null, sample_signs, purity_pvalues, log_degree_split
export bethe_radius, bethe_hessian, bethe_smallest
export global_sign_null, triangle_counts, triangle_zscores

end

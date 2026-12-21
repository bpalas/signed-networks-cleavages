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
include("spectral.jl")
include("cleavage.jl")
include("triangles.jl")
include("scan.jl")
include("df4.jl")
include("supra.jl")
include("dimensionality.jl")
include("annotations.jl")
include("ops.jl")
include("batch.jl")

export SignedNetwork, load_network, periods, OPS, run_manifest
export active_graph, leading_eigen, kappa, sides, plane_roles, ROLE_CODES
export PCDParams, pcd_objective, pcd_local_search, run_pcd
export SignedNull, fit_signed_null, sample_signs, purity_pvalues, log_degree_split
export bethe_radius, bethe_hessian, bethe_smallest
export global_sign_null, triangle_counts, triangle_zscores
export top_eigenvalues, top_eigenpairs, regularized_operator, side_balance, participation, edge_split, frustration
export cleavage_clauses, cleavage_profile, triangle_balance
export each_period, free_fraction, pinned_fraction, null_samples, planted_signed
export default_beta, pcd_bipartition, antagonism_stats, permute_signs, antagonism, concordance, anchoring
export axis_stability, period_axes, persistence, align, alignment, pooled_adjacency, empirical_p
export ActiveGraph, slice, load_groups, load_topics, groups_at
export topic_dimensions, axis_rotation, topic_trajectory
export signed_normalized_laplacian, supra_laplacian, smallest_eigen, supra_axis, supra_modes, layer_axis, side_flips

end

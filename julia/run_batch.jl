using SignedRoles

length(ARGS) == 1 || error("usage: julia --project=julia/SignedRoles julia/run_batch.jl <manifest.json>")
output = run_manifest(ARGS[1])
println("wrote ", output)

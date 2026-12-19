using SignedRoles, SparseArrays, LinearAlgebra, Random, Statistics

const N = 32
const MODES = [(0.,0.), (1.,0.), (0.,1.), (0.1,0.1), (1.,1.)]

function sample_panel(seed, scenario)
    rng = Xoshiro(seed)
    # Three balanced, mutually orthogonal label vectors.
    base = [isodd(i >> j) ? 1. : -1. for i in randperm(rng,N), j in 0:2]
    truth = [base[:,scenario == :crossed ? j : scenario == :breakpoint ? t : 1]
             for j in 1:3, t in 1:2]
    grid = map(truth) do z
        W = zeros(N,N)
        for a in 1:N, b in 1:a-1
            flip = rand(rng) < (scenario == :noise ? 0.5 : 0.35)
            W[a,b] = W[b,a] = z[a]*z[b]*(flip ? -1 : 1)
        end
        A = sparse(W)
        ActiveGraph(collect(1:N), A, A)
    end
    return grid, truth
end

function evaluate(grid, truth, wt, wm)
    # Solve each uncoupled component independently to avoid a localized global minimum.
    scores = Matrix{Vector{Float64}}(undef, size(grid))
    for rows in (wm == 0 ? [j:j for j in 1:3] : [1:3]),
        cols in (wt == 0 ? [t:t for t in 1:2] : [1:2])
        L, offsets = supra_laplacian(grid[rows,cols], wt, wm)
        F = eigen(Symmetric(Matrix(L)), 1:2)
        F.values[2]-F.values[1] > 1e-9 || error("unidentified minimum")
        for (i,idx) in enumerate(CartesianIndices((rows,cols)))
            scores[idx] = F.vectors[offsets[i] .+ (1:N),1]
        end
    end
    overlap = mean(abs(dot(sign.(scores[i]),truth[i]))/N for i in eachindex(scores))
    alignment = mean((3/topic_dimensions(hcat(col...)).dimension-1)/2 for col in eachcol(scores))
    persistence = mean(cor(row...)^2 for row in eachrow(scores))
    return [overlap,alignment,persistence]
end

function main(reps)
    reps >= 2 || error("need at least two replicates")
    println("scenario,temporal,thematic,reps,overlap,alignment,persistence,delta_overlap,se_delta_overlap,delta_alignment,se_delta_alignment,delta_persistence,se_delta_persistence")
    for scenario in (:stable,:crossed,:breakpoint,:noise)
        samples = [evaluate(grid, truth, wt, wm) for seed in 1:reps
                   for (grid,truth) in (sample_panel(5230+seed,scenario),)
                   for (wt,wm) in MODES]
        runs = reshape(samples, length(MODES), reps)
        for (i,(wt,wm)) in enumerate(MODES)
            metrics = mean(runs[i,:])
            diffs = runs[i,:] .- runs[1,:]
            stats = [f(getindex.(diffs,k)) for k in 1:3 for f in (mean, x -> std(x)/sqrt(reps))]
            println(join((scenario,wt,wm,reps,round.([metrics;stats];digits=6)...),","))
        end
    end
end
main(parse(Int, only(ARGS)))

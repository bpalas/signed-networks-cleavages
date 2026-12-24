#!/usr/bin/env julia
# Unseen signed dyads of one target block. Protocol in
# docs/research/experiments/01c-derstandard/protocol.md. Standard library only.
#
# Usage: julia --threads=8 derstandard_pairs.jl <job folder>
#
# Input: job.txt with key=value lines, universe.i32 (universe index per global actor id,
# -1 outside, 0-based) and panel.u8. Month folders hold one entry per comment in
# offset.i64, article.i32, author.i32, topic.i8, first.i16 and one per vote in voter.i32,
# sign.i8. Actor ids in Julia are universe index + 1.

using Random

function load(path, T)
    out = Vector{T}(undef, filesize(path) ÷ sizeof(T))
    open(io -> read!(io, out), path)
    return out
end

struct Month
    offset::Vector{Int64}
    voter::Vector{Int32}
    sign::Vector{Int8}
    author::Vector{Int32}
    article::Vector{Int32}
    topic::Vector{Int8}
    first::Vector{Int16}
end

function month(folder, m)
    d = joinpath(folder, lpad(m, 3, '0'))
    f(name, T) = load(joinpath(d, name), T)
    return Month(f("offset.i64", Int64), f("voter.i32", Int32), f("sign.i8", Int8),
        f("author.i32", Int32), f("article.i32", Int32), f("topic.i8", Int8),
        f("first.i16", Int16))
end

@inline setbit!(B, row, col) = @inbounds B[(row - 1) >> 6 + 1, col] |= UInt64(1) << ((row - 1) & 63)
@inline getbit(B, row, col) = @inbounds (B[(row - 1) >> 6 + 1, col] >> ((row - 1) & 63)) & 1 == 1

"Members of comment `c` inside the universe, with their vote."
@inline function members!(ids, signs, data::Month, c, universe)
    empty!(ids)
    empty!(signs)
    @inbounds for k in data.offset[c]+1:data.offset[c+1]
        u = universe[data.voter[k]+1]
        u < 0 && continue
        push!(ids, u + 1)
        push!(signs, data.sign[k])
    end
end

@inline function author_of(data::Month, c, universe)
    a = data.author[c]
    return a < 0 ? 0 : Int(universe[a+1]) + 1
end

"Call f(i, j, s) for every dyad observation of one comment. Co-votes have i < j."
@inline function dyads(f, data::Month, c, universe, ids, signs, directed)
    members!(ids, signs, data, c, universe)
    if directed
        a = author_of(data, c, universe)
        a == 0 && return
        @inbounds for x in eachindex(ids)
            ids[x] == a || f(ids[x], a, signs[x])
        end
    else
        @inbounds for x in 2:length(ids), y in 1:x-1
            i, j = minmax(ids[x], ids[y])
            i == j || f(i, j, signs[x] * signs[y])
        end
    end
end

"Every dyad observed before the target block, ties included."
function history(folder, months, universe, n, words, directed)
    chunks = [Int[] for _ in 1:min(Threads.nthreads(), 6)]
    for (k, m) in enumerate(months)
        push!(chunks[mod1(k, length(chunks))], m)
    end
    tasks = map(chunks) do chunk
        Threads.@spawn begin
            seen = zeros(UInt64, words, n)
            ids, signs = Int[], Int8[]
            for m in chunk
                data = month(folder, m)
                for c in 1:length(data.article)
                    dyads((i, j, _) -> setbit!(seen, j, i), data, c, universe, ids, signs, directed)
                end
            end
            seen
        end
    end
    out = zeros(UInt64, words, n)
    for t in tasks
        out .|= fetch(t)
    end
    return out
end

"Sum of `value(sign)` per dyad and an observed bit for the comments selected by `keep`."
function accumulate!(total, seen, folder, months, universe, directed, keep; value=identity)
    ids, signs = Int[], Int8[]
    for m in months
        data = month(folder, m)
        for c in 1:length(data.article)
            keep(data, c) || continue
            dyads(data, c, universe, ids, signs, directed) do i, j, s
                @inbounds total[j, i] += value(Int16(s))
                setbit!(seen, j, i)
            end
        end
    end
end

"Positive and negative neighbour bitsets of the symmetrised training graph."
function train_graph(total, seen, panel, n, words, directed)
    P, N = zeros(UInt64, words, n), zeros(UInt64, words, n)
    for i in 1:n, j in i+1:n
        panel[i] && panel[j] || continue
        s = 0
        getbit(seen, j, i) && (s += total[j, i])
        directed && getbit(seen, i, j) && (s += total[i, j])
        B = s > 0 ? P : s < 0 ? N : nothing
        B === nothing && continue
        setbit!(B, j, i)
        setbit!(B, i, j)
    end
    return P, N
end

"""Edges of the Beta(1, 2) rule of Fraxanet et al., E[p] > 0.6 or E[p] < 0.4, without their
variance filter. With n observations and balance s these are 5s - n > 8 and 5s + n < 2."""
function beta_graph(folder, months, universe, panel, n, words, directed, keep)
    total = zeros(Int16, n, n)
    graphs = map(((-1, 1), (1, -1))) do (shift, sense)
        fill!(total, 0)
        seen = zeros(UInt64, words, n)
        accumulate!(total, seen, folder, months, universe, directed, keep;
            value=s -> Int16(5) * s + Int16(shift))
        B = zeros(UInt64, words, n)
        for i in 1:n, j in i+1:n
            panel[i] && panel[j] || continue
            observed = false
            x = 0
            getbit(seen, j, i) && (x += total[j, i]; observed = true)
            directed && getbit(seen, i, j) && (x += total[i, j]; observed = true)
            observed && (sense == 1 ? x > 8 : x < 2) || continue
            setbit!(B, j, i)
            setbit!(B, i, j)
        end
        B
    end
    return graphs
end

function paths(P, N, i, j)
    same = differ = 0
    @inbounds @simd for w in axes(P, 1)
        same += count_ones(P[w, i] & P[w, j]) + count_ones(N[w, i] & N[w, j])
        differ += count_ones(P[w, i] & N[w, j]) + count_ones(N[w, i] & P[w, j])
    end
    return Int32(same - differ), Int32(same + differ)
end

function main(job)
    cfg = Dict(split(line, '='; limit=2) for line in eachline(joinpath(job, "job.txt")))
    int(k) = parse(Int, cfg[k])
    folder = String(cfg["data"])
    directed = int("directed") == 1
    start, stop, train_start = int("start"), int("stop"), int("train_start")
    train_topics, target_topics = int("train_topics"), int("target_topics")
    universe = load(joinpath(job, "universe.i32"), Int32)
    panel = load(joinpath(job, "panel.u8"), UInt8) .== 1
    n = length(panel)
    words = (n + 63) >> 6
    # Bit t of a mask selects topic code t. A mask of -1 keeps every comment.
    in_mask(mask, t) = mask == -1 || (t >= 0 && (mask >> t) & 1 == 1)

    total, seen = zeros(Int16, n, n), zeros(UInt64, words, n)
    accumulate!(total, seen, folder, train_start:start-1, universe, directed,
        (d, c) -> in_mask(train_topics, d.topic[c]))
    P, N = train_graph(total, seen, panel, n, words, directed)
    write(joinpath(job, "P.u64"), P)
    write(joinpath(job, "N.u64"), N)
    if int("beta") == 1
        total = zeros(Int16, 0, 0)
        GC.gc()
        BP, BN = beta_graph(folder, train_start:start-1, universe, panel, n, words, directed,
            (d, c) -> in_mask(train_topics, d.topic[c]))
        write(joinpath(job, "BP.u64"), BP)
        write(joinpath(job, "BN.u64"), BN)
        GC.gc()
        total = zeros(Int16, n, n)
    end

    past = history(folder, 0:start-1, universe, n, words, directed)
    fill!(total, 0)
    fill!(seen, 0)
    # Articles already commented before the block are excluded from the target.
    target(d, c) = in_mask(target_topics, d.topic[c]) && d.first[c] >= start
    accumulate!(total, seen, folder, start:stop-1, universe, directed, target)

    observed = recurrent = tied = fresh = eligible = 0
    for i in 1:n, j in (directed ? 1 : i+1):n
        getbit(seen, j, i) || continue
        observed += 1
        if getbit(past, j, i)
            recurrent += 1
        elseif total[j, i] == 0
            tied += 1
        else
            fresh += 1
            eligible += panel[i] && panel[j]
        end
    end
    rng = Xoshiro(int("seed"))
    keep = min(1.0, int("max_pairs") / max(eligible, 1))
    I, J, S = Int32[], Int32[], Int16[]
    for i in 1:n, j in (directed ? 1 : i+1):n
        getbit(seen, j, i) && !getbit(past, j, i) && total[j, i] != 0 || continue
        panel[i] && panel[j] || continue
        keep == 1 || rand(rng) < keep || continue
        push!(I, i - 1)
        push!(J, j - 1)
        push!(S, total[j, i])
    end
    path_sum, path_n = similar(I, Int32), similar(I, Int32)
    Threads.@threads for k in eachindex(I)
        path_sum[k], path_n[k] = paths(P, N, I[k] + 1, J[k] + 1)
    end

    # Article contributions of a uniform sample of pairs, for the two-way bootstrap.
    size = min(int("sample"), length(I))
    chosen = sort!(randperm(rng, length(I))[1:size])
    index = Dict{Int64,Int32}()
    for (row, k) in enumerate(chosen)
        index[Int64(I[k] + 1) * (n + 1) + J[k] + 1] = row - 1
    end
    who, article, vote = Int32[], Int32[], Int8[]
    ids, signs = Int[], Int8[]
    for m in start:stop-1
        data = month(folder, m)
        for c in 1:length(data.article)
            target(data, c) || continue
            dyads(data, c, universe, ids, signs, directed) do i, j, s
                row = get(index, Int64(i) * (n + 1) + j, Int32(-1))
                if row >= 0
                    push!(who, row)
                    push!(article, data.article[c])
                    push!(vote, s)
                end
            end
        end
    end

    for (name, x) in ("i.i32" => I, "j.i32" => J, "s.i16" => S, "path_sum.i32" => path_sum,
        "path_n.i32" => path_n, "sample.i64" => Int64.(chosen .- 1), "who.i32" => who,
        "article.i32" => article, "vote.i8" => vote)
        write(joinpath(job, name), x)
    end
    open(joinpath(job, "counts.txt"), "w") do io
        for (k, v) in ("observed" => observed, "recurrent" => recurrent, "new_tied" => tied,
            "new_signed" => fresh, "eligible" => eligible, "emitted" => length(I))
            println(io, "$k=$v")
        end
    end
end

main(ARGS[1])

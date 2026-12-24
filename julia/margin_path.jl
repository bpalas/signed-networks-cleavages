# Serial Monte Carlo test with fixed voter and comment totals and a fixed mask.
# Each step redistributes the opposite votes of a random voter pair, a reversible move.
# usage: julia --project=julia/SignedRoles --threads=4 julia/margin_path.jl <positions> <sweeps> <folder>...
# <folder>/votes.arrow: voter, comment (1-based), sign, side, sorted by voter and comment.
# <folder>/weights.arrow: one column per weighting, one row per comment.
using Arrow, Random, Tables

function trade!(x, y, n, rows, comment, side, i, j, buffer, rng)
    a, b, last_a, last_b = first(rows[i]), first(rows[j]), last(rows[i]), last(rows[j])
    empty!(buffer)
    plus = 0
    while a <= last_a && b <= last_b
        if comment[a] < comment[b]
            a += 1
        elseif comment[a] > comment[b]
            b += 1
        else
            if x[a] != x[b]
                push!(buffer, (a, b))
                plus += x[a] > 0
            end
            a += 1
            b += 1
        end
    end
    left = length(buffer)
    (plus == 0 || plus == left) && return
    shift = side[j] - side[i]
    for (a, b) in buffer
        up = rand(rng) * left < plus
        left -= 1
        plus -= up
        if up != (x[a] > 0)
            x[a], x[b] = x[b], x[a]
            y[comment[a]] += up ? -shift : shift
            n[comment[a]] += up ? shift : -shift
        end
    end
end

function run(folder, positions, sweeps)
    votes = Arrow.Table(joinpath(folder, "votes.arrow"))
    weights = Tables.matrix(Arrow.Table(joinpath(folder, "weights.arrow")))
    voter, comment, x0 = Int.(votes.voter), Int.(votes.comment), Int.(votes.sign)
    m, voters = size(weights, 1), maximum(voter)
    rows = [searchsorted(voter, i) for i in 1:voters]
    side = zeros(Int, voters)
    side[voter] = Int.(votes.side)
    y0, n0, ny, nn = (zeros(Int, m) for _ in 1:4)
    for (i, c, s) in zip(voter, comment, x0)
        s > 0 ? (y0[c] += side[i]; ny[c] += 1) : (n0[c] += side[i]; nn[c] += 1)
    end
    agree = @. ny * (ny - 1) + nn * (nn - 1)
    score(y, n) = @. 0.5 + 0.25 * ((y^2 + n^2 - ny - nn) / agree - y * n / (ny * nn))
    draws, total = zeros(positions, size(weights, 2)), zeros(m)
    function record!(position, y, n)
        s = score(y, n)
        draws[position, :] = s' * weights
        total .+= s
    end
    totals(x, key, size) = (t = zeros(Int, size); foreach((k, s) -> t[k] += s, key, x); t)
    function check(x, y, n)
        ok = totals(x, voter, voters) == totals(x0, voter, voters) &&
             totals(x, comment, m) == ny - nn &&
             totals(x .* side[voter], comment, m) == y - n
        ok || error("The path changed a fixed total")
    end
    rng = Xoshiro(parse(Int, read(joinpath(folder, "seed"), String)))
    index = rand(rng, 1:positions)
    record!(index, y0, n0)
    for path in (index-1:-1:1, index+1:positions)
        x, y, n, buffer = copy(x0), copy(y0), copy(n0), Tuple{Int,Int}[]
        for position in path
            for _ in 1:sweeps*voters
                i, j = rand(rng, 1:voters), rand(rng, 1:voters-1)
                trade!(x, y, n, rows, comment, side, i, j + (j >= i), buffer, rng)
            end
            record!(position, y, n)
        end
        check(x, y, n)
    end
    Arrow.write(joinpath(folder, "draws.arrow"),
        (; (Symbol("w", k) => draws[:, k] for k in axes(draws, 2))..., observed = (1:positions) .== index))
    Arrow.write(joinpath(folder, "comments.arrow"), (; score = score(y0, n0), null = total ./ positions))
end

positions, sweeps = parse.(Int, ARGS[1:2])
Threads.@threads :greedy for folder in ARGS[3:end]
    run(folder, positions, sweeps)
end

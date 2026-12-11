function run_task(task, root::AbstractString)
    op_name = String(task.op)
    haskey(OPS, op_name) || error("unknown op '$op_name' in task $(task.task_id)")
    net = load_network(joinpath(root, String(task.network)))
    rows = ResultRow[]
    task_id = String(task.task_id)
    emit(t, node, metric, value) =
        push!(rows, ResultRow(task_id, net.network_id, op_name, t, node, metric, value))
    OPS[op_name](net, task.params, emit)
    return rows
end

function run_manifest(manifest_path::AbstractString; root::AbstractString = pwd())
    manifest = JSON3.read(read(manifest_path, String))
    tasks = collect(manifest.tasks)
    for task in tasks
        haskey(OPS, String(task.op)) || error("unknown op '$(task.op)' in task $(task.task_id)")
    end
    per_task = Vector{Vector{ResultRow}}(undef, length(tasks))
    Threads.@threads for i in eachindex(tasks)
        per_task[i] = run_task(tasks[i], root)
    end
    output = joinpath(root, String(manifest.output))
    write_results(output, reduce(vcat, per_task; init = ResultRow[]))
    return output
end

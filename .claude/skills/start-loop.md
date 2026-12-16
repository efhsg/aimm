# Start one AIMM Loop

Use `start-loop <spec|implementation|bugfix> <directory> [--focus "topic"] [--zonder-monitor]`.
A bare directory name is enough. Focus is optional and only for an independent spec review.

Open a PromptManager assignment for AIMM (project 36) with `promptmanager_open`.
Follow its instructions. Use `promptmanager_execute` for `loop/start` with
`project_id`, `kind`, `directory` and the supplied `focus`, if any. Close the assignment
with `promptmanager_close`. If the result is unclear, check the existing run before retrying.

Report `project_name #loop_number` with the returned `detail_url`. Unless asked to skip
monitoring, pass the start result to `loop-monitor` for that project and Loop number.
Keep `run_id` only for the identity check. Leave owner decisions to the owner.

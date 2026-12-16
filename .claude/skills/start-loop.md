# Start one AIMM Loop

Use `start-loop <spec|implementation|bugfix> <directory> [--focus "topic"] [--zonder-monitor]`.
A bare directory name is enough. Focus is optional and only for an independent spec review.

Open a PromptManager assignment for AIMM (project 36) with `promptmanager_open`.
Follow its instructions. Use `promptmanager_execute` for `loop/start` with
`project_id`, `kind`, `directory` and the supplied `focus`, if any. Close the assignment
with `promptmanager_close`. If the result is unclear, check the existing run before retrying.

Report the returned `run_id` and dashboard link. Unless asked to skip monitoring,
follow that run with `loop-monitor`. Leave owner decisions to the owner.

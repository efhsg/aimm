# Start one AIMM Loop

Use `start-loop spec <directory> [--focus "question"] [--zonder-monitor]` or
`start-loop <implementation|bugfix> <directory> [--zonder-monitor]`.

Open a PromptManager assignment for AIMM (project 36) with `promptmanager_open`.
Follow its instructions. Use the `loop/start` argument descriptions in `promptmanager_actions`
for `directory` and `focus`. For a spec review of a bugfix report, pass `.ai/bugfix/<name>`.
Apply [Vroeg toetsen in een Loop](../../CLAUDE.md#vroeg-toetsen-in-een-loop).
A Loop succeeds on its text. Before an implementation or bugfix start, read `Laat toetsen` in
[schrijf-spec](schrijf-spec.md) or [schrijf-bugfixrapport](schrijf-bugfixrapport.md).
For `spec` only, use the owner's focus if supplied. Otherwise read the spec or report
and formulate one decisive question. Pass it as `focus` (maximum 300 characters)
and report it with the Loop link. Carry the question into the subsequent build.

Use `promptmanager_execute` for `loop/start` with
`project_id`, `kind`, `directory` and, for `spec` only, `focus`. Close the assignment
with `promptmanager_close`. If the result is unclear, check the existing run before retrying.

Report `project_name #loop_number` with the returned `detail_url`. Stop here for `--zonder-monitor`.
Otherwise pass the start result to `loop-monitor` for that project and Loop number.
For implementation and bugfix, pass the question as a monitor focus point.
Keep progress tracking on MCP. Run the separate AIMM probe during the first build
and respect requests for observation only.
Keep `run_id` only for the identity check. Leave owner decisions to the owner.

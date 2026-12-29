# Start one AIMM Loop

Use `start-loop spec <directory> [--focus "question"] [--zonder-monitor]` or
`start-loop <implementation|bugfix> <directory> [--zonder-monitor]`.

A Loop builds what its spec or report says. Before an implementation or bugfix start, read `Laat toetsen` in
[schrijf-spec](schrijf-spec.md) or [schrijf-bugfixrapport](schrijf-bugfixrapport.md).
[Vroeg toetsen in een Loop](../../CLAUDE.md#vroeg-toetsen-in-een-loop) gives the question: the `focus` of a
spec review and the monitor's focus point in an implementation or bugfix Loop.

Open a PromptManager assignment for AIMM (project 36) with `promptmanager_open` and follow its instructions.
Start with `loop/start`; `promptmanager_actions` describes its arguments, refusals and report. Report a focus
you chose with the Loop link.

Stop here for `--zonder-monitor`. Otherwise follow the Loop with `loop-monitor` in the same assignment.

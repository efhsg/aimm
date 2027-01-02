# Start one AIMM Loop

Use `start-loop spec <directory> [--focus "question"] [--zonder-monitor]` or
`start-loop <implementation|bugfix> <directory> [--zonder-monitor]`.

A Loop builds what its spec or report says. Before an implementation or bugfix start, read `Laat toetsen` in
[schrijf-spec](schrijf-spec.md) or [schrijf-bugfixrapport](schrijf-bugfixrapport.md).
Give a spec review with `--focus` one testable question about the main promise (Erwin's own focus takes
precedence). In an implementation or bugfix Loop, the monitor tests during the first build only what is still
uncertain and can change the investor's judgement, on original input outside the builder's working directory.

This skill requires an MCP client session with `promptmanager_open` (not AI Chat).
Open a PromptManager assignment for AIMM (project 36) with `promptmanager_open` and follow its instructions.
Start with `loop/start`; `promptmanager_actions` describes its arguments, refusals and report. Report a focus
you chose with the Loop link.

Stop here for `--zonder-monitor`. Otherwise follow the Loop with `loop-monitor` in the same assignment.

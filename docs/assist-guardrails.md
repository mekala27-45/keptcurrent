# Assist guardrails

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

A model may suggest a fix. It never decides one. These are the rules, and where the code holds each one.

1. **Generated data only.** The assistant works on this lab and on generated fixtures. No real code, data or identifier goes into a prompt.
2. **No secrets in a prompt.** The context is one finding, a window of the file around it and the test command. Before anything leaves, `assist/guard.py` scans it for the planted fake credentials, the usual secret shapes and the same identifiers the commit gates look for. A hit blocks the proposal, and the provider is never called. The proposed patch gets the same scan and is dropped on a hit. The audit line names the kind and line, never the value.
3. **Four separate steps.** Propose writes a proposal and changes nothing. Dry run applies the patch in a throwaway worktree, runs the tests and the rescan, and deletes the worktree. Approve records a named person. Apply makes one local branch with one commit. Each step is its own command and its own audit event.
4. **Checks before trust.** The patch must apply, the unit's tests must pass and the rescan must come back clean. Any one failing stops the proposal at the dry run. A failure is kept, not hidden.
5. **A person approves.** The approver is a named person. The assistant cannot approve its own proposal. The approval is bound to the SHA-256 of the patch; if the patch changes afterwards, apply refuses.
6. **Nothing merges.** Apply never pushes and never merges. Opening the pull request and merging it are a person's steps, through normal review.
7. **Safe to repeat.** The proposal id is a hash of the finding and the patch. Proposing or applying the same thing twice changes nothing and says so.
8. **Every call logged.** `audit.jsonl` is append only. Each line holds the hash of the line before it, so an edited or deleted line shows when the chain is checked.

## What is tested

`tests/assist/test_assist_flow.py` replays recorded answers (cassettes) through the real flow on a generated repository: a good patch, a wrong patch caught by a test, a patch that keeps the finding and fails the rescan, a secret in the context, a secret in a patch, apply without approval, self approval, a patch changed after approval, repeat calls, and an edited audit line.

## What is not built

Live model calls, the daily budget and the measurement on twenty practice findings are not built. They need an API key set as a repository secret by the owner. Until then the flow runs only on cassettes, and nothing here claims a model fixed anything. See `docs/not-built.md`.

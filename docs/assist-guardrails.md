# Assist guardrails

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

A model may suggest a fix. It never decides one. These are the rules, and where the code holds each one.

1. **Generated data only.** The assistant works on this lab and on generated fixtures. No real code, data or identifier goes into a prompt.
2. **No secrets in a prompt.** The context is one finding, a window of the file around it and the test command. Before anything leaves, `assist/guard.py` scans it for the planted fake credentials, the usual secret shapes and the same identifiers the commit gates look for. A hit blocks the proposal, and the provider is never called. The proposed patch gets the same scan and is dropped on a hit. The audit line names the kind and line, never the value.
3. **Four separate steps.** Propose writes a proposal and changes nothing. Dry run applies the patch in a throwaway worktree, runs the tests and the rescan, and deletes the worktree. Approve records a named person. Apply makes one local branch with one commit. Each step is its own command and its own audit event.
4. **Checks before trust.** The patch must apply, the unit's tests must pass and the rescan must come back clean. Any one failing stops the proposal at the dry run. A failure is kept, not hidden.
5. **A person approves current evidence.** The approver is a named person. The assistant cannot approve its own proposal. Each dry run gets an evidence id built from the base commit, the patch hash, the three checks and the time it ran. The approval names the patch hash, the base commit and that evidence id. Any new dry run withdraws the approval, because the evidence it was given on is gone. Apply refuses unless the latest dry run passed on the same patch and base and the approval names that same dry run. An edited dry run record no longer matches its evidence id and is refused.
6. **Nothing merges.** Apply never pushes and never merges. Opening the pull request and merging it are a person's steps, through normal review.
7. **Safe to repeat.** The proposal id is a hash of the finding and the patch. Proposing or applying the same thing twice changes nothing and says so.
8. **Every call logged.** `audit.jsonl` is append only. Each line holds the hash of the line before it, so an edit to any line that has a line after it, or a line deleted from the middle, shows when the chain is checked. The chain cannot see a change to its last line, or lines cut from the end, because the shorter log is still a whole chain. `python -m assist checkpoint` writes the line count and the hash of the last line. Keep that checkpoint where the writer of the log cannot change it, such as a commit or a CI job summary. `python -m assist audit --checkpoint FILE` then shows an edited or missing tail. Without a checkpoint, the audit check says the last line is not covered.

## What is tested

`tests/assist/test_assist_flow.py` replays recorded answers (cassettes) through the real flow on a generated repository: a good patch, a wrong patch caught by a test, a patch that keeps the finding and fails the rescan, a secret in the context, a secret in a patch, apply without approval, self approval, a patch changed after approval, a failed dry run after approval, a stale approval copied back, a base commit changed after the dry run, an edited dry run record, repeat calls, an edited audit line, and the tail boundary: a changed or removed last line passes the chain alone and fails against a checkpoint.

## What is not built

Live model calls, the daily budget and the measurement on twenty practice findings are not built. They need an API key set as a repository secret by the owner. Until then the flow runs only on cassettes, and nothing here claims a model fixed anything. See `docs/not-built.md`.

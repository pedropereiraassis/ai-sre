---
name: learning-review
description: Post-implementation walkthrough for ai-sre. Use after completing a significant feature, milestone step, or architectural change, or when the owner asks for a learning review. Connects AI engineering concepts to the actual code, reports verified results honestly, and checks that project documentation is up to date.
---

# Learning review

The owner of this project is an experienced TypeScript/Node engineer deepening
their Python and AI engineering expertise. This review connects theory to the
code that was actually written. It is not a generic tutorial.

## Calibrate first

Scale the review to the change. A trivial fix needs two lines (what changed,
how it was verified). A new agent capability needs every section below. Skip
sections that genuinely do not apply and say so in one line.

## Gather facts before writing

1. Inspect the actual diff (`git status`, `git diff`, or the files touched).
2. Re-run the verification commands, or use results from this session. Report
   only commands that actually ran, with their real outcome.
3. Read the relevant entries in `docs/ROADMAP.md` and `docs/PROGRESS.md`.

## Sections

1. **What and why.** The problem solved and why the product needs it. When
   introducing an AI concept, explain why *this product* needs it, not just
   what it is.
2. **Concepts in play.** The AI engineering (and, where new, Python) concepts
   involved. Compare with TypeScript/Node when it clarifies.
3. **Where it lives.** Concrete files, classes and functions, with
   `path:line` references and the few code sections worth reading closely.
4. **Execution flow.** From input to output, step by step, including every
   model call and tool call.
5. **SDK/framework vs. ours.** What the library handles versus what we
   implement ourselves.
6. **Deterministic vs. model-dependent.** Which operations are deterministic
   and which depend on model behavior, and how the boundary is enforced.
7. **Failures and edge cases.** How errors, limits, invalid model output and
   unexpected stop reasons are handled, and what is not handled yet.
8. **Correctness evidence.** What tests and evaluations establish, what was
   verified manually, and what remains unverified. Never overstate.
9. **Commands run.** Exact commands and their actual results (pass/fail
   counts, errors).
10. **Experiment.** One small, concrete experiment the owner can run
    themselves to observe a mechanism (exact command or code edit, and what
    to look for). Flag any experiment that costs money (live API calls).
11. **Check your understanding.** Three to five questions that test
    understanding of mechanisms and trade-offs, not recall of names.

## Documentation check

Before finishing, verify and fix if needed:

- `docs/PROGRESS.md` reflects the current state (done, next, blockers).
- `docs/ARCHITECTURE.md` describes only what is implemented.
- `docs/ROADMAP.md` acceptance criteria still match the plan.
- An ADR exists for any significant decision, including documentation
  references (URL, version, date consulted) that influenced it.
- `docs/LEARNING.md` lists new concepts, references and the experiment.
- `README.md` commands still work.
- Nothing documents a planned capability as implemented.

Report which documents changed and anything left inconsistent.

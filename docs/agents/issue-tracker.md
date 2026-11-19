# Issue tracker: Local Markdown

Issues and specs for this repo live as markdown files in `.scratch/`.

## Conventions

- One effort per directory: `.scratch/<effort-slug>/`
- The spec is `.scratch/<effort-slug>/spec.md`
- Implementation issues are one file per ticket at `.scratch/<effort-slug>/issues/<NN>-<slug>.md`, numbered from `01` in dependency order, never a single combined tickets file; when the effort already has decision tickets (a wayfinder map), continue after their numbers in the same `.scratch/<effort-slug>/issues/` directory; a decision ticket carries a `Type:` line and a `## Question` heading, while an implementation ticket carries a `**What to build:**` line
- Triage state is recorded as a `Status:` line near the top of each issue file (see `triage-labels.md` for the role strings)
- Comments and conversation history append to the bottom of the file under a `## Comments` heading
- Outside an effort's own tracker files, tracked prose cites a ticket as `<effort>#NN` — the effort slug, a `#`, and the ticket number — or by the ticket's full path or title; a bare number is legal only inside that effort's own files

## When a skill says "publish to the issue tracker"

Create a new file under `.scratch/<effort-slug>/` (creating the directory if needed).

## When a skill says "fetch the relevant ticket"

Read the file at the referenced path. The user will normally pass the path or the issue number directly.

## Worktrees and spawned implementers

A spawned implementer starts in its own worktree, outside the tracker: `.scratch/` is git-ignored, so the worktree has no copy of the tickets. When you delegate ticket-sized work, do two things:

1. Pass the canonical absolute path to the ticket — the path in the parent checkout, not a path relative to the child's worktree.
2. Inline the ticket body in the spawn prompt whenever the child may not read outside its worktree.

## Wayfinding operations

Used by `@wayfinder`. The **map** is a file with one **child** file per ticket.

- **Map**: `.scratch/<effort>/map.md` (the Notes / Decisions-so-far / Fog body).
- **Child ticket**: `.scratch/<effort>/issues/NN-<slug>.md`, numbered from `01`, with the question in the body. A `Type:` line records the ticket type (`research`/`prototype`/`grilling`/`task`); a `Status:` line records `open`/`claimed`/`resolved`.
- **Blocking**: a `Blocked by: NN, NN` line near the top. A ticket is unblocked when every file it lists is `resolved`.
- **Frontier**: scan `.scratch/<effort>/issues/` for files that are open, unblocked, and unclaimed; first by number wins.
- **Claim**: set `Status: claimed` and save before any work.
- **Unclaim**: set `Status: open` when a claim was never taken up — for a
  prototype ticket, that is a claim with no `prototype/<slug>` branch.
- **Resolve**: append the answer under an `## Answer` heading, set `Status: resolved`, then append a context pointer (gist + link) to the map's Decisions-so-far in `map.md`.

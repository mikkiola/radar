# Radar — Backlog

Two kinds of entries, kept separate: **Tasks** (a session can execute
these directly) and **Owner decisions needed** (only the project owner
can resolve these — a session should not guess a value or proceed past
one without an answer). Not a history log — see `docs/adr/` and `git
log` for decided/completed things.

P0 = blocks other work. P1 = should do soon. P2 = someday, not urgent.
P3 = speculative or purely conditional on an external trigger (data
accumulation, a scheduled event, a future need) — lower urgency than
"someday," not currently actionable at all. Priority applies within
each section separately.

Every entry carries a stable `[B-NNN]` ID, assigned once in file order
(top to bottom) and never reused or renumbered. One flat sequence
covers both **Tasks** and **Owner decisions needed** — not two separate
counters — since both live in this one file and a single namespace
keeps cross-references unambiguous. IDs are inline: on the heading line
(`#### [B-NNN]`) for a titled entry, on the bullet itself for a plain
list-item entry — see tooltempest's Documentation Rules
(`docs/reference/documentation-rules.md`) for the full `Closes: B-NNN`
closure convention this ID scheme supports. The pre-push hook runs
ToolTempest's ADR citation check (ADR-0034); rule DR-11 exempts this file,
so a `B-NNN` entry may cite an ADR number here.

## Closed this revision (2026-08-25 / 2026-08-26)

**Full platform migration, GitLab → GitHub — closed in full.** Not
planned in advance as a separate task — arose mid-session (2026-08-25)
from a "migrate and delete GitLab" decision, triggered by GitLab
compute-minute exhaustion. Decision and consequences: ADR-0013. `vault`
branch public/private decision, open since 2026-08-07: ADR-0014.

Facts not already covered by ADR-0013/ADR-0014:
- `.gitlab-ci.yml` deleted from the repository entirely (see
  `docs/ARCHITECTURE.md`'s CI/CD section, commit `fd6e8b4`); all GitLab
  mentions in README/mkdocs.yml/telegram_post.py replaced with their
  GitHub equivalents.
- GitLab repository sent to deletion (30-day grace period, physical
  deletion 2026-09-24); GitLab personal access tokens `mirror-check-temp`
  and `radar` revoked. `brain-ci` deliberately left untouched — belongs
  to a different project.
- `TELEGRAM_BOT_TOKEN` was rotated through BotFather as part of the
  secrets rebuild (see `docs/ARCHITECTURE.md`/`docs/CONSTITUTION.md`
  for the full secrets list — this is the one mechanism detail neither
  of those carries).
- Acceptance: full SHA parity between GitLab and GitHub confirmed for
  both `main` and `vault` before GitLab deletion (identical hashes on
  both branches). First and, at the time, only real GitHub Actions run
  (`pages.yml`) — success, site substantively working.

**Previously closed items, unchanged this revision:** SPEC C (ADR-0011,
Superseded by ADR-0013), SPEC E (ADR-0010), SPEC D (ADR-0012) — closed
2026-08-07, full detail in each ADR and in `git log`. Their specific
technical content became moot alongside GitLab's deletion, but the fact
that they were correctly implemented and documented at the time they
closed still stands — that's history, not current state.

SPEC B (Repository Discoverability), closed 2026-08-07 — the README
audit that found and fixed the Scripts-table/CI-table drift and the
missing `GITHUB_READ_TOKEN` mention. No dedicated ADR was written for
this decision; it remains documented only in `git log`.

**DocOps/tooltempest-merge — the bulk of this item is now done.**
Originally deferred whole on 2026-08-25 in favor of the GitLab→GitHub
migration; resumed and largely completed 2026-08-26. Landed: 14 ADRs
(commit `f29367e`), `docs/{ARCHITECTURE,ROADMAP,BACKLOG,CONSTITUTION}.md`
+ `docs/adr/ADR-INDEX.md` + generator script, root `ARCHITECTURE.md`
removed and README.md's reference updated (commit `1726443`),
`.tooltempest.lock` pinned plus local pre-commit/pre-push hooks
installed (commit `467955a`), `SPEC.md` trimmed to idle state plus
`scripts/verify.py` added (commit `ab2d36d`), README's root tree
diagram corrected (commit `fb10dea`). Remaining piece tracked
separately below: [B-013].

## Closed this revision (2026-09-18)

#### [B-001] Interactive graph doesn't render on GitHub Pages (404 on graph.json) — Resolved, misdiagnosed

Found: 2026-08-25, end of the GitLab→GitHub migration session. Closed:
2026-09-18.

Resolved — misdiagnosed. The real fetch path
(`/assets/javascripts/graph.json`, `docs/assets/javascripts/interactive_graph.js:2`)
returns 200 with valid data; the literal path named in the original
ticket (`/graph.json`) was never the one the code uses and its own 404
is not a defect. The graph is functionally working today.

**Source.** `docs/assets/javascripts/interactive_graph.js:2`; live
`curl` check against
`https://mikkiola.github.io/radar/assets/javascripts/graph.json`
(200, `application/json`, valid node data); session 2026-09-18.

## Rejected

**From the 2026-08-25 revision:** llm-tldr, Article Engine,
`repo.pushed_at` as a freshness proxy, a full FSM for
`check_repo_alive()`, reusing `check_repo_alive()` literally inside
`recheck_lifecycle.py`, Radar 2.0 Phase 3 item 4 (fastembed+HDBSCAN),
abstracting the code for a configurable domain for SPEC D's sake,
restoring a Telegram notification for new `VALIDATED_SHIFT` entries,
GitLab MR as the standard process for every task, full isolation of
SPEC E's acceptance run, duplicating the GitHub PAT into GitLab CI/CD
Variables (fully moot after GitLab's deletion), a CI job/Telegram
notification for mirror-sync failure (moot), a GitLab CI pipeline
status badge in README (moot), a separate GitHub Release when SPEC B
closed, detailing unimplemented layers in `docs/ARCHITECTURE.md`'s
Roadmap section.

**The built-in `GITHUB_TOKEN` instead of a dedicated PAT for writing to
`vault`** (2026-08-25). Technically simpler (no separate secret
needed), but doesn't let `pages.yml` react to a push automatically —
GitHub's anti-loop protection doesn't cascade events from the system
token, which would have required workflow_run/repository_dispatch
plumbing instead of a plain `on: push`. Rejected in favor of a PAT with
one clear job.

**Identity federation (WIF) instead of a static `ANTHROPIC_API_KEY`**
(2026-08-25). A real, official Anthropic feature, but it requires
implementing token-exchange logic (RFC 7523 JWT-bearer) by hand in
every pipeline Python script — Radar uses the bare Anthropic SDK in
hand-written scripts, not the ready-made `anthropics/claude-code-action`
where WIF is already built in. Rejected as disproportionate to that
session's scope; recorded here as a future technical option, not a
substantively rejected idea.

## Tasks

### P1

#### [B-004] P1 — Unmitigated prompt injection risk in analyze.py/patterns.py/fetch_analysts.py

Found: 2026-08-26, this session's history review.

Untrusted repository content (README text, descriptions, external
analyst content) reaches LLM prompts in these three scripts with no
isolation or sanitization step. `docs/CONSTITUTION.md`'s threat model
already names "prompt injection through external sources" generically;
this is the concrete, unmitigated instance of it — not previously
tracked as its own backlog item.

- [ ] Design and implement an isolation/sanitization step for external
      content before it reaches a prompt in these three scripts, or
      make an explicit, recorded decision that the current risk is
      acceptable and why.

**Source.** Session 2026-08-26, history review.

### P2

#### [B-009] P2 — update_assessments.py/recheck_lifecycle.py race condition on the shared vault file

Found: 2026-08-07, during the SPEC A→D sequence. Related-but-out-of-
scope across several SPECs in a row since; not addressed.

Both scripts can write to the same vault file without coordination.
Scope and exact mechanism not yet designed.

- [ ] Design a coordination mechanism (lock file, sequencing, or
      similar) and implement it.

Update 2026-12-25: `update_assessments.py` no longer runs on a schedule
(see [B-024], ADR-0035), so the race cannot occur in a scheduled run;
it stays open for a manual run. Not closed: closing needs the Owner's
go-ahead.

**Source.** Roadmap_v14, "Следующая очередь" candidates list.

#### [B-013] P2 — Repeat article-pipeline/tooltempest recon post-migration

Found: 2026-08-25, noted as a follow-up during the DocOps-merge work;
still open as of 2026-08-26.

Recon for the DocOps merge was partially done at the start of the
2026-08-25 session, against article-pipeline/tooltempest's
pre-migration state (article-pipeline/tooltempest structure read,
ADR-0032 "Drift Warning" confirmed to physically live in
article-pipeline not tooltempest, tooltempest had exactly one real
consumer at recon time). Radar's own reality changed substantially
since (GitHub instead of GitLab, new CI system) — the pre-migration
recon snapshot shouldn't be relied on as still-current without
re-checking.

- [ ] Re-run the article-pipeline/tooltempest structure recon and
      confirm nothing relevant drifted since the pre-migration
      snapshot (consumer count, ADR-0032's location, MANIFEST.txt
      contents).

**Source.** Roadmap_v14 / session 2026-08-25, carried forward from the
original DocOps-merge task's own recommendation.

- [ ] [B-007] Timeout unification across pipeline scripts — undecided,
      no new context since first noted.
- [ ] [B-008] GitHub API retry logic — undecided, no new context since
      first noted.

### P3

- [ ] [B-003] Confirm each GitHub Actions cron schedule actually fires
      as designed. Updated 2026-08-27: of the 6 workflows with an
      actual cron trigger, 4 are now confirmed firing on schedule —
      `daily-run.yml`, `publish.yml`, `security.yml`, `lint-vault.yml`
      (all `success` except one `daily-run.yml` failure, root-caused
      and fixed the same day — see this session's `fix(auth)` commit).
      `weekly-patterns.yml` (`Thu 22:00 UTC`) and `monthly-lifecycle.yml`
      (1st of month, `17:00 UTC`) remain unconfirmed — neither has
      reached its next scheduled occurrence yet. `confirm-candidate.yml`
      was miscounted in this entry's original text: it is
      `workflow_dispatch`-only, has no cron trigger, and will never
      "confirm by firing on its own" — dropped from this item's scope.
      `pages.yml`/`test.yml` remain push-triggered, already confirmed.
      Remaining passive: waits on the next Thursday and next
      month-start respectively, not further work.
- [ ] [B-005] less-tokens / README-fetch+llm-tldr compression — blocked,
      the content this would compress doesn't exist in the pipeline
      yet.
- [ ] [B-006] Phase 3b: transition matrix / Temporal Consistency
      Validator — event-triggered, waits on accumulated data.
- [ ] [B-010] Observability gated layer — waits on an explicit trigger
      from data; the 2026-07-15 sequencing decision (not before the
      other gated layers below) stays in force.
- [ ] [B-011] Trust & Security gated layer — waits on an explicit
      trigger from data; same 2026-07-15 sequencing decision applies.
- [ ] [B-012] Optimization & Evolution gated layer — waits on an
      explicit trigger from data; same 2026-07-15 sequencing decision
      applies.

## Owner decisions needed

### P2

#### [B-002] P2 — Does `vault` need GitHub branch protection now that the GitLab mirroring reason is gone?

Found: 2026-08-07 (as an unresolved side effect of SPEC C's mirroring
scope), resurfaced 2026-08-25 during the full platform migration.

On GitLab, `vault` was protected purely as a technical prerequisite for
the push-mirror filter (only protected branches get mirrored) — that
reason disappeared with the full migration. Whether `vault` needs some
protection on GitHub independent of the old reason (e.g. so the CI
token can't accidentally overwrite something outside the normal
pipeline) is an architectural call the owner hasn't made yet. This is
also ADR-0014's own stated open item.

- [ ] Owner decides: protect `vault` on GitHub (and under what rule),
      or leave it unprotected deliberately. Answer becomes an ADR if
      it sets a rule, or is applied directly as a GitHub setting if
      it's a simple configuration choice.

**Source.** SPEC C (2026-08-07), ADR-0014 (2026-08-25).

---

Version: reflects the 2026-08-26 revision — rewritten to match
article-pipeline's real `[B-NNN]` Tasks/Owner-decisions structure
(confirmed against article-pipeline's actual `docs/BACKLOG.md`, not
assumed). 13 entries assigned (`B-001` through `B-013`); prior prose-only
open/rejected/closed content preserved as historical narrative above the
ID-bearing sections. Source: this session's BACKLOG.md audit and
extraction-plan confirmation, 2026-08-26.

#### [B-014] P3 — Contributor governance deferred until first real external PR
Found: 2026-08-27, session recon + Taleb/O'Connor/Harari lens review.
Radar has zero external contributors today. Designing a tooltempest-shared
governance pattern (CODEOWNERS, pre-merge gate, mirroring article-pipeline's
ADR-0033/0034/0035 chain) now would hardcode against a hypothetical, not a
real need — the antifragile move is to build when the first real PR arrives,
not before. This is a deliberate freeze, not an oversight: revisit only when
an actual external PR shows up.
- [ ] No action until triggering event occurs
- [ ] When triggered: reference article-pipeline's docs/adr/0033-0035 chain
      (final state per 0035, not the superseded 0033 prose) as the design
      basis, generalized via tooltempest — not copied hardcoded per-project
**Source.** Session decision, 2026-08-27, cross-repo recon + explicit
architectural-lens review (Taleb/O'Connor/Harari).

#### [B-015] P4 — Drift notification: resolved by existing pre-push mechanism
Found: 2026-08-27, same session.
Considered a scheduled GitHub Actions workflow in tooltempest to detect
consumer drift without waiting for a push. Decided against: the existing
pre-push hook already caught real drift today (.tooltempest.lock pinned
622e326 vs tooltempest HEAD a59d9aa) at zero additional infrastructure
cost. A cross-repo Issue-opening mechanism would need a new PAT with
write access to consumer repos' Issues — new attack surface and failure
point for a scenario (solo maintainer not opening a repo for weeks) that
doesn't match actual daily-cron usage. Closed as resolved-by-existing-
mechanism, not deferred.
- [x] No further action — existing pre-push hook is sufficient
**Source.** Session decision, 2026-08-27, cross-repo recon + explicit
architectural-lens review (Taleb/O'Connor/Harari).

#### [B-016] P3 — Interactive graph works but visual presentation needs improvement
Found: 2026-09-18, graph-functionality investigation session (see
[B-001]'s closure above).
Owner confirmed 2026-09-18 the graph renders and functions correctly,
but the visual presentation itself is unsatisfying. No specific
requirement defined yet — needs owner input on what "better" means
(layout, styling, information density, or something else) before this
can be scoped as a task.
- [ ] Needs owner input before this is actionable — no task defined yet
**Source.** Session decision, 2026-09-18, following [B-001]'s
resolution (graph confirmed functionally working).

#### [B-017] P2 — telegram_post.py selects the next post via lexicographic filename sort, not parsed date
Found: 2026-09-18, publishing-gap investigation session.
`find_latest_shift()` in `src/telegram_post.py` sorts
`01_Assessments/*.md` via `sorted(glob.glob(pattern), reverse=True)` —
a reverse lexicographic (string) sort on the full file path, not a
parsed date comparison. This currently produces correct behavior
because assessment filenames consistently end in a `YYYY-MM-DD` date
suffix that happens to sort correctly as a string in this dataset.
This is a latent risk, not a live bug: a filename that breaks this
assumption (a different date format, a missing date, a name that
sorts differently as a string than its actual date) could cause the
wrong assessment to be selected as "latest" with no error raised.
Owner decision (2026-09-18): log as a known risk, no fix scheduled
now.
- [ ] Known risk, logged only — no fix scheduled
**Source.** `src/telegram_post.py` (`find_latest_shift()`), session
2026-09-18, publishing-gap investigation.

#### [B-018] P2 — patterns.py has not clustered any of the 8 VALIDATED_SHIFT files promoted 2026-09-12 through 2026-09-17 into 02_Patterns/
Found: 2026-09-18, publishing-gap investigation session. Priority:
P2, not P3 — this is a self-contained investigation with no external
trigger blocking it (unlike this file's P3 criterion of "conditional
on an external trigger"); it is simply not urgent, matching P2's own
definition ("someday, not urgent").
Verified 2026-09-18: the most recent `weekly-patterns.yml` run
(2026-09-17 23:59:58 UTC) only archived 6 old pattern files into
`03_Archive/` — it created zero new pattern files, and none of the 8
files promoted to `VALIDATED_SHIFT` since 2026-09-12
(`AI-driven_toy_design_automation_platform`,
`LLM-maintained_knowledge_governance_standard`,
`Production_Stack_Testing_Automation`,
`Self-improving_agentic_orchestration_runtime`,
`Enterprise_Agent_Learning_Platform`,
`Persistent_Agent_Context_Workspace_Layer`,
`Agent-native_systems_programming_language`,
`Continual_Learning_Infrastructure_for_Agents`) appear in any
`02_Patterns/` file. Not yet diagnosed whether this is expected (too
few files sharing a common theme to cluster) or a gap in `patterns.py`'s
clustering logic. Owner decision (2026-09-18): log now, investigate
later — not a priority this session.
- [ ] Investigate later — not a priority this session
**Source.** Session decision, 2026-09-18, publishing-gap investigation
(`daily-run.yml`/`publish.yml`/`weekly-patterns.yml` log review).

#### [B-019] P3 — Wire scripts/doc_sync.py into hooks, matching article-pipeline's DocOps setup — RESOLVED
`scripts/doc_sync.py` has sat vendored on disk, untracked by git,
since commit `11e3305` (2026-09-11), which explicitly deferred
hook-wiring as a separate decision. Owner confirmed 2026-09-18 this
is a real, wanted piece of work — not dead weight to delete — tied to
the owner's broader intent to bring Radar's DocOps tooling in line
with article-pipeline's existing setup (shared ToolTempest hooks, not
a Radar-only reimplementation). Scope not yet defined: what
`doc_sync.py` actually does, which of its behaviors Radar should
adopt verbatim vs. adapt, and which hook(s) should call it, all need
research against article-pipeline's real, working configuration
before this is actionable as a task. Priority P3: explicitly deferred
("as soon as time appears" per the owner), no external trigger
blocking it, no urgency stated.
- [ ] Needs a research pass against article-pipeline's actual
      doc_sync.py wiring before this can be scoped as an
      implementation task — not yet actionable.
**Verified local helper alignment, 2026-10-20 (Owner decision).** The old
untracked copy was obsolete vendored tooling, not a Radar-specific fork.
`11e3305` explicitly left it untracked and deferred hook wiring; the source pin
later advanced while those local bytes remained unchanged. The current
pre-commit hook does not invoke it and no dedicated helper tests exist under
`tests/`. Radar's verifier explicitly deprecates CHECKPOINT discovery (its
historical ADR-0037 reference); no supported CHECKPOINT consumer was found.
The current Radar ADR directory has no numbered 0037 record, so that reference
is verifier-source evidence, not a newly recovered Radar ADR.

The Owner-approved local copy now equals canonical ToolTempest
`de4436adc4540593fec52978b0e5ad5b7b949d9e:scripts/doc_sync.py`, SHA-256
`663f019d987669bd9afb7a66e1fac2c5eb0f647835849faadfd8cd5cc4e25d7a`.
The prior bytes (SHA-256
`c54d0b441d10d526d64dc786ac4a09ba523be3d7e751e741a2ab2a90eb5f06c0`)
were backed up before replacement. `scripts/doc_sync.py` remains untracked,
matching `11e3305`; this documentation commit does not distribute or activate it.
The lock selects a canonical source revision and hash; it is not an installer
or evidence of global installation or hook registration.

Controlled temporary-repository comparison used identical valid inline SPECs
and a CHECKPOINT missing required fields: old and canonical helpers both
returned 0, with zero `reconcile` calls. An initial comparison using the actual
Radar SPEC staged returned 1 for both (UNKNOWN inline structure), also without
reconciliation; that initial failure is retained, not reported as PASS. Local
helper identity and untracked status were checked after alignment. Evidence files of that run: `radar-comparison.json`, `radar-comparison-valid-inline.json`, and `preservation/radar/scripts/doc_sync.py`.
Hook wiring remains the separate open task above; it is not closed by this
byte alignment.

**Lock integrity guard, 2026-10-20 (Owner decisions D1-a and D4).** The
mismatch behind the alignment above went unnoticed for 32 days: commit
`d853a3f` (2026-09-18) repinned `.tooltempest.lock` to `0df1b05` and changed its
`sha256` to `663f019d…`, while the local file kept the bytes of the earlier pin
`d35ff68` (SHA-256 `c54d0b44…`). Nothing compared the file with the lock; the
existing pre-push check compares the pin with ToolTempest's `main`, which is a
different property. Upstream `scripts/doc_sync.py` hashes to `c54d0b44…` at
`d35ff68` and to `663f019d…` at `0df1b05`, `a950f77` and `de4436a` (read-only
check with the `verify-upstream` block of ADR-0025). ADR-0025 (Proposed) records
the guard: `scripts/check_tooltempest_lock.py` compares the lock (working tree,
index or a given revision) with the materialized file; the versioned hooks in
`scripts/hooks/` run it in pre-commit (staged lock) and pre-push (lock of each
pushed tip); `scripts/install-hooks.sh` activates them per clone and refuses to
install unless the file is materialized and matches the lock. Limits, stated
plainly: the file stays untracked, so only a clone that activated the guard is
protected; `--no-verify` bypasses it; no CI layer can verify it; and the
lock-versus-upstream hash is checked only by the manual block in the ADR (Owner
decision D4: not automated). The guard never executes `doc_sync.py`, so wiring
`doc_sync.py` into hooks remains the open task of this entry. Not decided here:
whether `scripts/doc_sync.py` belongs in `.gitignore` (it shows as untracked).

**Progress, 2026-11-05 (DocOps Stage 7).** Radar now consumes ToolTempest's
core component at `1dc54c3`, alongside the lock guard (ADR-0026 records the
adoption; ADR-0025 is accepted). The lock was repinned from `de4436a`;
`scripts/tooling.py materialize --apply` created 24 files and recorded
`scripts/doc_sync.py` unchanged (SHA-256 `663f019d…`), and
`scripts/tooling.py verify` exited 0. The materialized files are untracked and
listed in `.gitignore`, which settles the open question above: `doc_sync.py`
is now ignored. `scripts/hooks/pre-commit` and `pre-push` run the shared
checker (`docops.py check --tree index` and `--push-stdin`); `SPEC.md` declares
`spec-state: idle`; the `git ls-remote` freshness warning is removed from
`pre-push`. Still open in this entry: `doc_sync.py` and `doc_sync_tier2.py` are
installed with core but invoked by nothing. Whether the shared checker closes
this entry, or the legacy helper is still to be wired, is an Owner decision;
this record does not close the entry.

**Progress, 2026-11-11 (DocOps Stage 8).** The ToolTempest pin is `d2172e7`.
Its manifest ships neither `scripts/doc_sync.py` nor `scripts/doc_sync_tier2.py`,
and `.gitignore` lists neither file. `.tooltempest.lock` declares
`scripts/docops.py`, and `scripts/hooks/pre-commit` and `pre-push` call it.
This entry stays open; this record does not close it.

**Resolution, 2026-11-12 (closed as obsolete; Owner decision; ADR-0030).** The
task as titled, wiring `scripts/doc_sync.py` into hooks, no longer exists: the
pinned ToolTempest manifest installs neither `scripts/doc_sync.py` nor
`scripts/doc_sync_tier2.py`, and `.tooltempest.lock` declares `scripts/docops.py`
instead. The entry's purpose, shared ToolTempest DocOps hooks as in
article-pipeline, is met by the tracked hook sources `scripts/hooks/pre-commit`
and `pre-push`, which run `docops.py`. That check runs only in clones that
installed the hooks with `scripts/install-hooks.sh`; no workflow runs it.
ADR-0030 (Accepted) records the retirement and supersedes three ADR-0026
statements about the retired scripts. The original text and the checkboxes
above stay as written. The "stays open" sentences above are superseded by this
block. The Owner's decision to repin across the removal is not recorded in a
repository file.

**Source.** Session decision, 2026-09-18, following the
`.tooltempest.lock` pin bump — connects to the owner's stated
longer-term goal of matching article-pipeline's DocOps cycle for
Radar.

#### [B-020] P3 — Evidence/interpretation separation in assessment presentation is a design constraint, not a Requirement, for O7 (Decision Support)
Found: 2026-09-18, this session's Product & Business Roadmap
reconciliation.
Real assessment files already separate factual cross-validation
(`## Self-Check (CoVe)`) from interpretive narrative structurally,
via `build_body_template()` in `src/analyze.py` — confirmed
2026-09-18. This satisfies O7's Outcome today; formalizing it further
is a design choice, not something O7's text requires.
- [ ] Logged as a design constraint already met in practice, not an
      open task.
**Source.** Session decision, 2026-09-18, Product & Business Roadmap
reconciliation.

#### [B-021] P3 — Formalized signal-selection rule for O11 (Article Pipeline distribution) is a measurement concern, not a Requirement
Found: 2026-09-18, this session's Product & Business Roadmap
reconciliation.
O11's "strongest signals" requires that some selection happens, but
not that the selection be a formalized, non-ad-hoc rule — an
Owner-driven manual selection is logically consistent with O11's
stated Outcome. Confirmed 2026-09-18 this is an acceptance/
measurement concern (how to verify selection isn't arbitrary), not a
Target-State property.
- [ ] No action needed unless Owner later decides a formal rule is
      wanted.
**Source.** Session decision, 2026-09-18, Product & Business Roadmap
reconciliation.

#### [B-022] P3 — O8/O9 (paid product / first revenue) and O11 (Article Pipeline integration) have no derivable technical Requirement on Radar's side
Found: 2026-09-18, this session's Product & Business Roadmap
reconciliation.
Confirmed 2026-09-18 — O8/O9 are product/business decisions outside
this repository's technical scope; O11 is additionally blocked by
article-pipeline's own `docs/ROADMAP.md`, which lists
Radar-as-claim-source as "paused pending migration" — the blocker is
on the other repository, not Radar's.
- [ ] No Radar-side task exists to pull until either a product
      decision is made (O8/O9) or article-pipeline's own pause lifts
      (O11).
**Source.** Session decision, 2026-09-18, Product & Business Roadmap
reconciliation.

#### [B-023] P2 — patterns_list included in every Haiku prompt with no truncation, will grow unboundedly
Found: 2026-09-23, prompt-caching implementation session (`src/analyze.py`).
`patterns_list` (`build_prompt()` call site, `src/analyze.py:467`) lists every
existing pattern filename with no cap, embedded in full in every one of the
up to 10 per-run Haiku calls. Unlike `assessments_list`'s `[-20:]` cap (line
468), there is no equivalent limit here — as the pattern corpus grows, this
block's token cost grows unboundedly per call. Distinct mechanism from
`[B-005]` (README-fetch+LLM-tldr compression) — not merged into it.
- [ ] Decide and implement a cap/truncation strategy for `patterns_list`
      analogous to `assessments_list`'s existing `[-20:]` limit, or an
      explicit decision that unbounded growth is acceptable and why.
**Source.** Session 2026-09-23, prompt-caching implementation task
(`src/analyze.py` review).

#### [B-024] P1 — update_assessments.py: uncapped per-file API calls, growing daily
Found: 2026-09-23, token-spend spike investigation session.
`src/update_assessments.py` sends one Anthropic API call per assessment
file older than 30 days (`DAYS_THRESHOLD`), on every single
`daily-run.yml` execution, unconditionally. Confirmed via log recon
(2026-09-23): 93-95 calls/run observed across 09-13 through 09-17,
dominating total API call volume for the pipeline by roughly 20x over
`analyze.py`'s 3-6 calls/run in the same window. The count grows over
time as more assessment files cross the 30-day threshold — nothing in
the current logic removes a file from eligibility once it qualifies.

Each call embeds the full assessment file body verbatim in the prompt
(see [B-026]) — response `max_tokens=400`, no retry/backoff logic
present.

Directly implicated in the 2026-09-15/09-16 token usage spike observed
on the Anthropic console: a missed 09-14 cron cycle caused two
`daily-run.yml` runs on 09-15 (00:05 and 23:50 UTC), producing ~188
`update_assessments.py` calls that calendar date (~2x the 09-13
baseline of 93) — consistent with the ~2x spike shown on the usage
graph for that date. 09-16's spike (comparable or higher on the
console despite only 95 calls, +5% vs baseline) is not explained by
call count alone; likely per-file prompt-body size variance across the
file set that day, not yet measured.
- [ ] Not fixed, blocked on a `/spec` session to clarify what
      `update_assessments.py`'s 30-day recheck is actually meant to
      catch, and whether it can be made conditional (e.g., skip if
      nothing relevant changed since the last check), batched, or
      capped on prompt body size — any of which is an architectural
      change to the pipeline's re-assessment logic, not a routine fix.

Update 2026-12-25 (Owner decision): the step is disabled, not
redesigned. `daily-run.yml` no longer runs `update_assessments.py`
(`grep -rn update_assessments .github/` prints nothing); the script,
its tests and the vault data stay. Why: the Owner read the
`daily-run` logs of 2026-12-24 and 2026-12-25: 141-145 of 148 replies
per run failed to parse (3 and 7 re-checks written; not re-verified in
the session that disabled the step). The re-check prompt holds the
assessment body, its age and the Owner opinion, and fetches no fresh
project data (`grep -n "requests\.\|ghapi\|GH_READ" src/update_assessments.py`
prints only the Anthropic call at line 140). The lines above describe
the pre-disable behavior. The `/spec` item stays open and is not
selected (ADR-0035).
**Source.** Session 2026-09-23, token-spend spike log recon
(`daily-run.yml` run logs, 09-13 through 09-17).

#### [B-025] P2 — No usage/token logging at any of the 7 Anthropic API call sites
Found: 2026-09-23, same investigation session.
None of the 6 files with the 7 Anthropic API call sites (`analyze.py`,
`update_assessments.py`, `patterns.py` x2, `fetch_analysts.py`,
`check_model_updates.py`, `telegram_post.py`) read or log the `usage`
field (`input_tokens`/`output_tokens`) from the API response. Per-call
token cost is currently unobservable from any pipeline log — all cost
analysis has to go through the Anthropic console instead.
- [ ] Add usage logging (print or structured log) at each of the 7
      call sites. Assessed as low-effort/routine by the architect
      chat, not verified against actual implementation complexity —
      flag if adding usage logging touches shared code paths across
      all 7 call sites in a way that turns out non-trivial.
**Source.** Session 2026-09-23, token-spend spike log recon.

#### [B-026] P1 — update_assessments.py has no prompt truncation cap
Found: 2026-09-23, same investigation session.
Unlike `analyze.py` (`README_MAX_CHARS=8000`, `MANIFEST_MAX_CHARS=3000`),
`update_assessments.py` embeds the full assessment file body verbatim
with no length cap of any kind. Distinct problem from [B-024]'s
uncapped call *count* — even if call count were fixed, individual call
size is currently unbounded and scales with however long an assessment
file's `evidence_log`/body has grown by the time it's 30+ days old.
- [ ] Same `/spec` session as [B-024] — a prompt-size cap here is part
      of the same re-assessment-logic redesign, not a separate fix.

Update 2026-12-25: the script does not run on a schedule (ADR-0035), so
no scheduled call carries this prompt; the entry stays open and is not
selected.
**Source.** Session 2026-09-23, token-spend spike log recon.

#### [B-027] P3 — scripts/install-hooks.sh cannot upgrade already-installed hooks — RESOLVED
Found: 2026-11-05, DocOps Stage 7.
The installer refuses when an installed hook differs from its versioned source
and a `<hook>.pre-lockguard-backup` already exists that differs from the
installed hook ("refusing to overwrite it"). A probe run against this
repository's hooks directory on 2026-11-05 refused for that reason and changed
no hook. Every later change to `scripts/hooks/` meets the same refusal once a
first install has left a backup, so installing the Stage 7 hooks needs the
existing backups moved aside by hand first.
- [ ] Decide the upgrade rule (for example one backup per replaced version, or
      keep the first backup and add no second) and cover it in
      `tests/test_install_hooks.py`. Not fixed in Stage 7: out of its scope.
      Update 2026-12-23: the rule is "move the earlier backup aside to
      `<hook>.pre-lockguard-backup.superseded-<UTC time>`, then make a new
      backup of the current hook"; `scripts/install-hooks.sh` and
      `tests/test_install_hooks.py` carry it. The Consequences sections of
      ADR-0031, ADR-0032 and ADR-0033 still state the refusal as it was when
      they were accepted. The entry stays open until the Owner closes it.
**Resolution, 2026-12-23 (Owner go-ahead in the project thread; fix in
`476b910`).** `scripts/install-hooks.sh` no longer refuses when an earlier
`<hook>.pre-lockguard-backup` differs from the installed hook. It moves that
backup aside to `<hook>.pre-lockguard-backup.superseded-<UTC time>`, makes a new
backup of the current hook and installs; nothing is overwritten or deleted.
`tests/test_install_hooks.py` covers the rule, and `python3 -m pytest tests/`
passed 277 of 277 on `476b910`. Not verified: the installer against the Owner's
real hooks directory in the state before the fix. ADR-0025 stays true; the
Consequences of ADR-0031, ADR-0032 and ADR-0033 still state the old refusal as it
was when they were accepted. The original text and the checkboxes above stay as
written. The "stays open" sentence in the update note above is superseded by this
block.

**Source.** Session 2026-11-05, observed by running the installer against
this repository's hooks directory.

#### [B-028] P3 — Hook activation does not check the DocOps checker, and two hook environments are unverified
Found: 2026-11-05, DocOps Stage 7.
`scripts/install-hooks.sh` still requires only the lock-guarded vendored file.
A clone that installs the hooks without materializing core has its commits and
pushes blocked ("scripts/docops.py not found"). Separately, the shared hooks
also run for commits made in the `vault` working tree, which may be made by the
Obsidian Git plugin; the checker accepted the current `vault` index (`N/A`),
but it is UNKNOWN whether the plugin's environment finds `python3` and the
main working tree's checker.
- [ ] Make the installer's preflight require the checker, as it requires the
      vendored file.
- [ ] Check a plugin-made commit in the `vault` working tree against the
      installed hooks.
**Source.** Session 2026-11-05, hook design review of the Stage 7 change.

#### [B-029] P3 — Pin freshness is no longer surfaced at push time
Found: 2026-11-05, DocOps Stage 7.
[B-015] was closed as "resolved by existing pre-push mechanism": the advisory
`git ls-remote` warning. That warning is removed (consumer hooks make no
network calls), so nothing now tells the owner at push time that the pin is
behind ToolTempest. `scripts/tooling.py status` and `verify` report freshness
when run, but they establish freshness and local integrity only when `--source`
points at a checkout that contains the pinned commit. Without it they report
"local integrity: not established", "freshness: unknown" and
`PIN_OBJECT_MISSING`, and `verify` exits 1.
- [ ] Decide whether a push-time or periodic freshness signal is wanted and,
      if so, where it may run without a network call in a hook.
**Source.** Session 2026-11-05, consequence of removing the hook's network call.

#### [B-030] P3 — The hooks print the checker's full JSON on every commit and push
Found: 2026-11-05, DocOps Stage 7.
`docops.py check` writes its complete result document (roughly 80 lines) to the
terminal on every passing commit and push, which buries the one-line hook
messages. The Stage 7 hooks run `check` as specified, unchanged.
- [ ] Decide whether the hooks should show only the summary, or use the
      checker's `report` command, without hiding a failing verdict.
**Source.** Session 2026-11-05, end-to-end run of the new hooks in a
disposable clone.

#### [B-031] P3 — The Constitution section 7 obligation text is untracked
Found: 2026-11-05, DocOps Stage 7.
Constitution section 7 now points to `docs/tooltempest/consumer-contract.md`
instead of repeating the obligation. That file is a materialized ToolTempest
core file: untracked and git-ignored. A fresh clone, and CI, therefore do not
have the text of the obligation, including the repin rule, until core has been
materialized: run ToolTempest's `scripts/tooling.py` from a ToolTempest
checkout that contains the pinned commit, as `materialize --apply` with
`--root` set to this repository and `--source` set to that checkout. The
ToolTempest copy of the contract at the pinned commit is the only source.
- [ ] Decide whether a fresh clone needs the text without materializing (for
      example a tracked pointer with the pinned commit, or a note in the
      README), or whether materializing first is the accepted procedure.
**Source.** Session 2026-11-05, review of the Stage 7 change.

#### [B-032] P3 — The committed freshness test covers only the warning text and the literal ls-remote
Found: 2026-11-06, DocOps Stage 7.
`test_d9_pre_push_makes_no_freshness_check_against_the_upstream` asserts that
the removed warning text does not appear and that the literal `ls-remote` is
absent from the hook sources. It does not catch another network-capable git
subcommand (for example a silent `git fetch --dry-run`). The no-network
property of the hooks was shown by a one-off run with a logging `git` shim.
The shim has to be placed through `GIT_EXEC_PATH`, because Git puts its own
exec path before `PATH` when it runs a hook, and a shim placed on `PATH` is
bypassed.
- [ ] Decide whether to keep the one-off evidence or add a committed test that
      runs the hooks with a logging `git` placed through `GIT_EXEC_PATH` and
      asserts that no network-capable subcommand is called.
**Source.** Session 2026-11-06, independent read-only review of the Stage 7
change.

#### [B-033] P3 — Whether lock verification should move onto the shared ToolTempest mechanism
Found: 2026-11-06, DocOps Stage 7.
Open question, not a commitment: is moving the ADR-0025 guard's verification onto
`scripts/tooling.py` needed at all? The gaps are listed in ADR-0026, Consequences.
A move can be considered only after a ToolTempest change with its own task and ADR,
and after these tests exist against the unchanged guard: exit 3 at checker level for
a revision with no lock in its history; exit 1 for a lock absent from the index and
for a lock removed at the pushed tip; exit 1 versus 2 asserted at hook level.
Run evidence: the gaps were reproduced on scratch copies on 2026-11-06.
- [ ] Decide whether the move is needed at all.
**Source.** Session 2026-11-06, decision to keep the ADR-0025 guard separate in
Stage 7.

#### [B-034] P2 — Constitution section 14 says that no check enforces DR-11 — RESOLVED
Found: 2026-12-23, pre-commit review of the commit that wires the ADR citation check into `pre-push`.
`docs/CONSTITUTION.md` section 14 states "No check enforces DR-11 here." After that commit the
statement is false: `grep -n -F 'check-adr-citation.sh' scripts/hooks/pre-push` lists the step
(ADR-0034). An agent MUST NOT edit a Constitution without an explicit Owner question (universal
rule WR-13, "How a rule changes"), so the sentence stays until the Owner decides.
- [x] Owner decides how section 14 changes (for example: point to the `pre-push` step, or delete
      the sentence). The change is a Constitution amendment: an Accepted ADR and the edit to
      `docs/CONSTITUTION.md` in the same change.
**Resolution, 2026-12-23 (Owner go-ahead in the project thread; fix in `b48fa90`).** The Owner told the session to
correct section 14 ("правь §14") and then to close this entry. Section 14 now says that `scripts/hooks/pre-push` runs the
ADR citation check that enforces DR-11 (`grep -n 'enforces DR-11' docs/CONSTITUTION.md` shows the sentence). The edit
states a fact that the Accepted ADR-0034 already decides and sets no new rule, so no new ADR accompanies it.
**Source.** Pre-commit review of the wiring commit, 2026-12-23. No external AI contributed.

#### [B-035] P3 — install-hooks.sh says "previous hooks were restored" when nothing was restored — RESOLVED
Found: 2026-12-23, second review pass of the B-027 fix.
When the first replacement `mv` fails, `scripts/install-hooks.sh` prints "could not install <hook>; previous hooks
were restored (backups kept)" although no hook was replaced before it and nothing was restored. No hook changes in that
path, so no data is lost; the wording is wrong. `grep -n 'previous hooks were restored' scripts/install-hooks.sh` shows the line.
- [x] Print the sentence only when the rollback ran (the list of installed hooks is not empty), and cover it in
      `tests/test_install_hooks.py`.
**Resolution, 2026-12-23 (Owner go-ahead in the project thread; fix in `b479afd`).** The Owner told the session to do
this entry ("делай B-035") and then to close it. The failure message now has three forms: no hook was changed, the replaced hooks were restored, or the rollback was incomplete. The last form covers
a rollback that itself failed, which the original wording also reported as restored. Tests in
`tests/test_install_hooks.py`: `test_i5_failure_of_the_first_rename_says_that_no_hook_was_changed_and_never_that_hooks_were_restored`,
`test_i5_a_completed_rollback_says_that_the_replaced_hooks_were_restored` and
`test_i5_a_failed_rollback_is_reported_as_incomplete_and_never_as_restored`. `python3 -m pytest tests/test_install_hooks.py -q -k i5`
runs them under each bash that the suite finds; the full suite passed 280 of 280 on `b48fa90`.
**Source.** Second review pass of the B-027 fix, 2026-12-23. No external AI contributed.

#### [B-036] P2 — Unpublished Phase 6 vault-pipeline work sits on a local branch and its IDs clash with main
Found: 2026-12-23, while numbering B-035.
The local branch `wip/vault-pipeline-20261112` is one snapshot commit
(`21cf1a3`, 2026-11-12, on `7e66e19`), never pushed and 41 commits behind
`main`. It holds the Phase 6 vault-pipeline work: 34 files, among them the new
`src/vault_pipeline.py`, `docs/VAULT_PIPELINE.md` and a draft
`docs/adr/0027-vault-pipeline-write-safety.md`, plus changed writers and
workflows (25 of the 34 files exist in `main` and differ from the branch's versions).
Its commit message says the branch must not be published or merged before a
passing review, and records a code-reviewer result NO (HIGH: the Thursday 22:00
UTC scheduled writers can collide). No file on `main` mentioned the branch
before this entry. The branch has entries `[B-034]`, `[B-035]` and `[B-036]` of
its own, different from the entries of the same IDs in `main`. Interpretation:
BL-1 binds the IDs that are in `main`; the branch entries were never in `main`,
so they take the next free IDs when the branch is rebased onto `main`. The ADR
draft is not affected: `main` has no ADR-0027 (its sequence goes from 0026 to
0029), and DR-2 forbids renumbering, so the draft keeps its number.
- [ ] Owner decision: continue this work stream (rebase, review, publish) or
      abandon it. It is a project-direction decision, not an agent decision.
- [ ] If continued: rebase onto `main`, give the branch's three entries the
      next free IDs at that time, keep the ADR number unless `main` has taken
      it by then (DR-2: list the numbers in `origin/main`, every local branch
      and every worktree before you assign one), and pass `code-reviewer`
      before any publication.
**Source.** The snapshot commit message and tree of the branch, read with
`git log`, `git show` and `git diff` on 2026-12-23. The HIGH and the result NO
are the earlier code-reviewer's claim as the commit message records it, not
verified here. No external AI contributed.

---

#### [B-037] P2 — A `CANDIDATE` outside GitHub never leaves quarantine
Found: 2026-12-29, external review of the daily-run fix.
`src/promote_candidates.py` needs an `owner/repo` from the repository URL and
skips a file whose URL is not on GitHub. `src/confirm_candidate.py` accepts only
`CANDIDATE_LOW_CONFIDENCE`. So such an assessment stays `CANDIDATE` and is never
published. Before the fix, a project outside GitHub that passed the threshold
stopped the daily run with a `KeyError`.
- [ ] Owner decision: send such assessments to manual confirmation, or leave
      them unpublished.

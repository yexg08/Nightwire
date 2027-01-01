# Nightwire agent instructions

Nightwire is a Windows fork of [RSCode](https://github.com/rokartur/rscode), a Rust/GPUI port of VS Code 1.151.0, with an interface of its own (README.md). Upstream VS Code is a checkout in `upstream/` (`VSCODE_SRC`), never edited: the upstream changes the port needs are `port/patches/*.patch` and `port/product.json`.

The owner's message wins over this file. This file wins over a skill, a document and a comment in the code: where two of them disagree, follow the higher one and name the disagreement in the report.

Three ways to lose work or leak it:

- Never edit `upstream/`. A change the port needs there is a file in `port/patches`.
- Never push tags (`--tags`, `--all`, `--mirror`): the inherited `v*.*.*.*` tags start the release workflows. Push to `main` only when the owner asked for it.
- The repository is public: no credentials, personal data, host names or internal links in code, commits, pull requests or docs. Name a secret by its variable, never by its value.

## The Nightwire layer

- Never compile on the owner's machine (no cargo, not even `cargo check`). Only GitHub Actions: `.github/workflows/nightwire-check.yml` (`cargo check -p app` on Linux, minutes) and `.github/workflows/nightwire.yml` (Windows build and smoke, about two hours). Group changes per batch.
- Releases: `.github/workflows/nightwire-release.yml` packages an existing build into the installer, tests the in-place update and, only with `publish`, creates the release (which creates its tag). Installed copies update from it, so never publish without the owner's OK.
- The quick check compiles no `windows.rs`, no `macos.rs` and no `#[cfg(test)]` code. Change only text there unless the full build runs.
- The interface lives in `native/crates/app/src/workbench/nightwire_*.rs`, `extensions/rscode-theme`, `design/` and the generated `native/crates/app/src/nightwire_icons.rs`. Mark each hook into an inherited file with a `// nightwire` comment. The design reference is `design/maqueta.html`.
- The look differs from VS Code on purpose. High contrast and compact density keep the original shapes.
- Keep merges from `upstream` easy: rename only what a user reads and leave identifiers (crate names, `engines.rscode`, extension ids, localization keys, `.rscode` folders, window classes).
- New code comments are in Spanish, start in lowercase and use no accents and none of `; : . ,`.
- Keep the attribution in `LICENSE.txt` and `NOTICE.txt`.

The port's state, about 1 MB: search it with `rg`, never read it whole.

- The ledger, the one source of truth. `port/ledger.md`, the open work: decisions, milestones with their "done when" checks and status; `port/ledger/done.md` the closed work. `port/ledger/units/<area>.md`, the Units table: one row per upstream unit with its milestone, status, open gaps and the narrowest check that proves it (`rg -n '^\| workbench/contrib/scm ' port/ledger/units`). A gap leaves its cell and an item turns `done` and moves to `done.md` in the commit that closes it; `bun port/tools/ledger/ledger-check.ts` checks the tables agree. A row that tracks a GitHub issue names it as `rscode#N`; `bun port/tools/ledger/ledger-issues.ts` lists where the rows and the issues disagree.
- `port/notes.md`: decisions, traps and findings per milestone, reached from the ledger rows (`rg -n '^## ' port/notes.md` lists its sections).

How the code is built, read before the first edit in an area:

- `ARCHITECTURE.md`: the crates, the processes, the path of a key and of a frame, the invariants. Read it before a change that crosses a module or adds one.
- `docs/README.md`: the table from the code a change touches to the area document to read, the table of shared helpers to reuse before adding one, and the libraries that differ from the stock ones.
- `docs/recipes.md`: the steps to start a task, close a gap, add a command, answer a host call, cover every surface and ship.
- `GLOSSARY.md`: the port's own words (unit, gap, verified, lane, gate). Use them as defined, in reports, commits and test names.
- `docs/memory-safety.md`: read before a change to `unsafe` code, FFI, a raw pointer or a `Send`/`Sync` impl.
- `docs/performance.md`: read before a change to a `render`, `key_context`, a list row, tokenization or startup.

Rules inherited from the port:

- Apart from the interface, behavior and tests match upstream 1.151.0, citing the upstream file. A difference is a decision in `port/notes.md` or a ledger row that is not `verified`.
- Markdown: one paragraph per source line, no hard wrapping.
- UI labels use title-style capitalization, as upstream's.
- Remove temporary files and scripts made while working.
- `unsafe` only in `app` and `exthost`, each block under a `// SAFETY:` comment that names the fact it relies on, its file a row of the inventory in `docs/memory-safety.md`.
- Speed and memory are the product (`docs/performance.md`). Every change picks the design that costs the least time and memory.
- No I/O and no work in proportion to the whole document or tree on the main thread in a hot path.
- Documents cite code as a path plus a symbol, never a line number.

# Logo Designer — workflow utilities

These are optional, offline tools for the confirmed semi-automatic workflow in [SKILL.md](../SKILL.md). They automate repeatable technical work only. The designer must still read the relevant references, create original artwork, ask the client for input, obtain real approvals, review renders at actual size and document limitations. Never enter `--confirmed` unless the client actually approved or explicitly delegated the decision. This is a local editable project record, not a verified signature or legal authorization.

## Setup

- Python 3.11+ for all scripts; run them from the skill's `scripts/` directory.
- Core record, lookup, palette, SVG inspection and revision comparison use the Python standard library only.
- Rendering and delivery require **Inkscape** on PATH and Pillow; PDF verification needs PyMuPDF; EPS verification needs Ghostscript (`gs`). See `requirements.txt`. Install dependencies only when the environment and user authorize it.
- These tools run locally and never browse external sources or send information to a service. Keep client records, artwork, export directories and rights evidence private unless publication is explicitly authorized. Work on trusted, original or authorized SVGs; static checks and process limits are not a security sandbox for hostile files.
- Generate actual editable paths using your available vector tools. The exporter accepts a conservative self-contained SVG subset: valid positive viewBox, supported vector elements, local references and no embedded raster, unsupported CSS, live fonts or active/external content. Preserve the original editable master before preparing a portable outlined copy. Never trace a third-party mark or treat an SVG-wrapped bitmap as vector.

## Script routing

| Script | Workflow stage | Function |
| --- | --- | --- |
| `project_state.py` | 1–10 | Record brief, decisions, revisions, explicit approvals and exact approved source/format scope |
| `lookup_inspiration.py` | 2–5 | Search the 91 link-occurrence catalogue, private screenshot records and transcript mapping |
| `palette.py` | 4, 7, 8 | Exact sRGB HEX/RGB, approximate unprofiled CMYK, contrast ratios |
| `svg_qa.py` | 5–8, 10 | Structural SVG audit, vector/unsupported content, references, live text, literal HEX values |
| `compare_revision.py` | Revision loop | Compare source SHA-256 and named SVG subtrees; flag missing/changed locked IDs |
| `render_checks.py` | 6–9 | Render actual target widths and simulate approved background colors; record real artifacts |
| `export_logo.py` | 6–8 previews; 10 final | Genuine SVG/PNG/JPG/PDF/EPS, exact dimensions and rendered/opened output checks, export manifest |
| `package_delivery.py` | 10 | Enforce current recorded source/format/variant scope, repack verified files plus supplied documents, ZIP CRC/SHA-256 check |
| `common.py` | Shared | File/hash/JSON options and validation helpers |

Read corresponding [brief](../references/client-brief.md), [research](../references/research-and-inspiration.md), [moodboard](../references/moodboard.md), [color](../references/color-theory.md), [revision](../references/feedback-and-revisions.md), [QA](../references/quality-assurance.md), [originality](../references/originality-and-copyright.md) and [production](../references/production.md) instructions before running tools. The [asset catalogue](../assets/inspiration-index.md) remains the source of third-party reference records.

## Example flow

The following filenames, decisions, words and colors are placeholders to replace with verified project facts. Each command is independent; do not run the approval/export examples blindly. Use shell quoting (examples are Bash-compatible). Create the working parent directory yourself and use new output paths; files and exports are not silently overwritten.

### 1. Discovery and actual decision tracking

```bash
python project_state.py init work/project.json --id example-brand --brand 'Example Brand' --brief 'Confirmed requirements record' --mode new
python project_state.py show work/project.json
# Only after the client actually confirms this brief:
python project_state.py gate work/project.json brief approved --note 'Client-confirmed requirements' --by 'Actual approver' --confirmed
```

Record relevant stages with `gate`: brief, research-positioning, category-style, moodboard, concept-exploration, concept-selection, refinement, quality-assurance, final-presentation and delivery. Pending/proposed/rejected decisions do not need `--confirmed`; approved/delegated ones do. Use `--mode targeted` for a narrow revision, `--mode single-stage` for a scoped task, or `redesign` for a full redesign. For new/redesign final approval, confirmed/delegated material gates are required. A new revision invalidates final approval, preserves earlier decision events, and requires current-version QA before any final reapproval. Reconfirm any changed material gates; reuse unaffected approvals. The operator records the real feedback, affected scope and locked elements, never infers approval from silence.

```bash
python project_state.py revision work/project.json --feedback 'Actual requested change' --locked 'Approved elements to preserve'
python compare_revision.py work/prior.svg work/candidate.svg --locked symbol wordmark
```

Stable SVG IDs must be assigned to relevant artwork for subtree comparison. It does not prove unchanged appearance: ancestor transforms, inherited styling, unnamed objects, paint order and referenced resources can change pixels. Visually compare at matching scale as well.

### 2. Research and direction

```bash
python lookup_inspiration.py moodboard --kind links --limit 10
python lookup_inspiration.py kerning --kind all
python palette.py 'primary=#24445F' 'accent=#CF8847' 'neutral=#FFFFFF'
```

The inspiration tool searches preserved metadata, not live pages or actual image contents. Verify provenance and licenses before use; do not download/copy marks merely because they are linked. Palette uses six-digit sRGB HEX. CMYK is an **unprofiled estimate**, not a printer ICC conversion or Pantone match. Ratios do not prove legibility of actual logo shapes or backgrounds. Record approved colors and verify print values with the printer where required.

### 3. Structural and actual-size review

```bash
python svg_qa.py work/master.svg --portable
python render_checks.py work/compact.svg work/compact-qa --widths 16 24 32 256 --backgrounds '#FFFFFF' '#121827'
python export_logo.py work/candidate.svg work/preview --variant candidate-a --formats svg png --widths 256 1024
```

Use 16–32 px for compact variants where appropriate, not as a mandatory wordmark size. Choose real sizes for each variant. Open every actual PNG and compare the monochrome/reversed variants separately; the utility does not automatically recolor or invent logo variations. Background composites are digital simulations, not physical print/embroidery tests. `render-checks.json` records actual render artifacts; visual review is explicitly not tested until you record your observations. SVG audit reports literal HEX colors only, not computed paints from every possible representation. Unsupported SVG features are rejected rather than silently changed. A zero-error static audit is not proof of quality or rights.

### 4. Record genuine final approval; export approved assets only

After actual checks and final client approval/delegation, record the exact approved source SVG(s) and format scope. All named source variants must be approved; names are kebab-case (e.g. primary-horizontal, primary-black, symbol-white). Use shared formats/widths for all variants when appropriate, or an explicit per-variant scope file. Do not export unwanted variants.

```bash
# Replace the QA note with actual observations and limits; obtain real confirmation.
python project_state.py gate work/project.json quality-assurance approved --note 'Actual QA findings and outstanding limits' --by 'Actual approver' --confirmed
python project_state.py approve-final work/project.json --source primary=work/master.svg --source compact=work/compact.svg --formats svg png pdf --widths 256 1024 --by 'Actual approver' --note 'Explicit approval of exact designs and deliverable scope' --qa-note 'Actual QA evidence and limitations' --confirmed
python export_logo.py work/master.svg work/final-primary --variant primary --formats svg png pdf --widths 256 1024 --final-project work/project.json
python export_logo.py work/compact.svg work/final-compact --variant compact --formats svg png pdf --widths 256 1024 --final-project work/project.json
```

To approve different formats or raster widths per variant, prepare an actual client-approved scope JSON:

```json
{
  "primary": {"formats": ["svg", "pdf"], "widths": []},
  "compact": {"formats": ["svg", "png"], "widths": [16, 24, 32]}
}
```

In `approve-final` replace shared `--formats ... --widths ...` with `--scope-file work/approved-scope.json` (keep both source arguments and approval details). Each export command must exactly match its corresponding variant's scope. Optional `jpg_background` is required for any scope containing JPG. This lets a compact icon and long wordmark have different tested sizes without forcing inappropriate widths.

For an explicit final-selection delegation use `--delegated --confirmed` only with client authorization. For JPG, add `jpg` and the explicitly approved `--jpg-background '#FFFFFF'` to both approval and export, and use widths; JPG is composited opaque. PNG preserves the rendered transparency of actual artwork; do not claim transparent backgrounds when the source intentionally covers the whole viewport. PNG/JPG width is measured in pixels. Require no widths if exporting vectors only.

- SVG is a byte-for-byte portable source copy, rendered in QA; no auto-tracing.
- PNG/JPG are decoded, opened, dimension/alpha checked, and verified against format.
- PDF is genuinely produced by Inkscape and opened/rendered with PyMuPDF; the verifier requires vector drawings and rejects raster image objects. Digital PDF is not automatically press-ready.
- EPS is genuinely produced by Inkscape and rendered using Ghostscript's safer mode; independent EPS vector-only certification and press readiness are not claimed. Only use if the client/vendor requires it.
- AI/CDR are intentionally unsupported; offer legitimate interchange formats or use actual licensed native tools if available. No renamed files or unsupported fake output.
- Preview exports are marked `preview` and cannot enter the final package. Changed source hashes, unapproved formats, wrong widths and incorrect variants are rejected.

### 5. Package and verify

Prepare the **actual** approved usage guideline and QA report (Markdown, text or readable PDF), including measured clear space and tested minimum sizes, approved colors/type, misuse, application examples, rights/limitations and print constraints where applicable. Do not fabricate them with scripts. Add explicitly approved supporting license/ownership documents only as needed.

```bash
python package_delivery.py pack work/project.json work/delivery-v1.zip --exports work/final-primary work/final-compact --guidelines work/brand-guidelines.md --qa-report work/qa-report.md
python package_delivery.py verify work/delivery-v1.zip
```

The packaging command requires all approved variants/formats/sizes, verifies each file again against its export record, matches approved SVG bytes, rejects preview/tampered/missing files, creates a manifest and verifies archive names, CRC, file sizes and SHA-256. The project record itself is not included. The operator must supply approved document contents and scope; these are not independently authenticated, and checksums are integrity checks, not digital signatures. Do not edit the manifest to bypass approval. Keep the private project record, approved source and earlier versions as well as any rights evidence; never publish without consent.

## Tests

From this directory:

```bash
python -m unittest discover -s tests -v
```

Tests use synthetic geometry, temporary directories and the existing catalogue. Static tests work without optional dependencies. Rendering tests skip with an explicit reason if needed tools are missing; full EPS/PDF integration requires all rendering dependencies. Read the test summary before claiming support. The test suite checks actual generated formats, archive integrity, approval gating, revision preservation and invalid inputs. It does not evaluate a real client's logo or certify legal, typographic, optical or production quality.

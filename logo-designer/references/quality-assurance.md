# Logo testing and quality assurance

## Contents
- Scope and review framework
- Test matrix
- Technical verification and reporting
- Final approval checklist

## Review against the approved brief

Check brand purpose, audience, positioning, personality, exact name/casing/tagline, selected category/style, approved creative direction, colors/type and required placements. Compare all variants and review previous feedback/locked constraints. Critique against simplicity, relevance, distinctiveness, memorability, legibility, scalability, versatility, optical balance, longevity and consistency. Use the ten-point review in [logo-design-rules.md](logo-design-rules.md) if comparing candidates; score only what has been tested. Beauty alone does not satisfy the brief.

## Test matrix

| Test | Procedure and pass criteria |
| --- | --- |
| Scalability | Render actual mark/lockups at intended smallest and largest use sizes. Check line clarity, gaps, symbol, text and clipping. A compact icon/favicon often needs 16, 24 and 32 px checks; long wordmarks have their own minimum width. Test in realistic context, not only zoom. |
| Readability and spelling | Check exact characters, case, language, tagline, glyph shape, counters, kerning, tracking, baseline and name/tagline hierarchy. Compare multilingual variants if required. |
| Recognition and silhouette | View solid black on white, no color/effects or mockup. Inspect quick recognition and rough-recall/sketch test when meaningful. A memorable simple idea should survive; don't force literal or hidden meaning. |
| Optical balance and craft | Inspect proportions, weight, grids, optical overshoot, stroke widths, radii, corners, joins, tangents, curves, alignment and spacing. Check both close and small-size views. |
| Monochrome / reverse | Render solid black, solid white and one-color variants as applicable. Ensure counters and negative space are transparent/intentional; no white patches that break on dark backgrounds. Inspect reversal/rotation for accidental readings. |
| Color / backgrounds | Verify exact approved HEX/RGB and defined print spec or disclose profile-dependent conversion. Test neutral, light, dark, color and intended photographic backgrounds. Verify separation, contrast, hierarchy and color-independent recognition. |
| Distinctiveness | Review actual competitors/reference attributes; check potential lookalikes, preliminary reverse-image/trademark resources and rights. Record uncertainty. Inform client that this is not formal clearance. |
| Print and physical production | Inspect dimensions, stroke/gap, small text, one-color reproducibility, correct background, output profile, expected embossing/embroidery/packaging/signage constraints when relevant. Use actual print proof if available; label digital simulations as such. Confirm vendor specs; no fictitious production tests. |
| Digital application | Test website/header, favicon/app icon, avatar, dark mode, social crop or other specified placements with actual rendered files. Use responsive lockups rather than cramming all elements into a square. |
| Revision integrity | Compare with latest approved baseline at matching size; verify specifically requested edits and unchanged areas; recheck relevant tests after changes. |
| Deliverable integrity | Open/parse/render every file, check genuine vector path content, transparency, artboard/viewBox, dimensions, cropping, missing fonts, embedded raster dependencies, color values, names/variants and archive integrity. Confirm manifest and actual files match. |
| Originality / licensing | Check source and license evidence, custom drawing/asset permissions and unresolved rights issues; don't claim guaranteed ownership or registration. |

## Production-ready technical checks

- Keep scalable vector master (when requested and technically possible), editable native source and portable derivatives separate. Check paths, compound shapes/fill rules, smooth curves, optimized but not over-simplified anchors, intentional stroke scaling/outline strategy, visible bounds and no stray or hidden geometry. Raster images in SVG do not become vectors.
- Check SVG has valid XML, viewBox and accessible visible artwork; no external font/image/script dependency or embedded raster masquerading as vectors. Validate imported output in target renderer when feasible. For exports requiring editable type, retain proper fonts/licensing; for portable outlined finals, verify shape fidelity and license.
- Render each output (SVG, PDF, EPS/AI if feasible, PNG/JPG) with tools appropriate to format; verify dimensions and file magic/format; check alpha for transparent PNG, opaque intended background for JPG, correct artboard and color modes. Do not simply rename an extension or assert an unsupported format.
- Review minimum size for each actual variant in digital and print units; document clear space using identifiable measurement unit; show correct/incorrect use and background examples.
- For each test record artifact/version, size/context, observation, pass/fail or not-tested and reason, corrective action, re-test. Fix obvious failures and rerun before presenting final; don't claim inspection when tests were unavailable.

## Final readiness checklist

- [ ] Approved brief, concept, final spelling/color/type/variant scope and feedback are satisfied.
- [ ] Design is original, clear and strategically differentiated; unresolved similarities/rights issues disclosed.
- [ ] Form, proportion, spacing, typography, hierarchy, recognition, colors and actual target renderings pass applicable checks.
- [ ] Small/digital, large, mono/reversed, light/dark and required print/application checks are completed or limitations stated.
- [ ] Each required format and file is present, valid, opened/rendered and named correctly; no falsified assets.
- [ ] Guidelines document measured clear space/minimum size, approved colors/fonts, proper misuse examples and background rules.
- [ ] Final approval or explicit client delegation is recorded; export only the approved design.
- [ ] Provide a verified file inventory and known limitations; preserve earlier versions and licenses.

## Research basis

Part 1 responsibilities 7–11, 13–14; Part 2 ten-point review and master exercises; Part 3 non-negotiable concept tests, logo design rules and completed quality-assurance/final-delivery sections 11–12. The 16–32 px targets apply to compact variants, not every wordmark or universal minimum. Actual test results and tool capability must always be distinguished from advice.

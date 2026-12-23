# Implementation test record

The committed test suite was executed locally on synthetic vector artwork and the repository's original source manifest. No real client art, private records, third-party images, external rights claims or physical proofs were used.

## Reproduce

```bash
python -m unittest discover -s tests -v
```

Environment: Python 3.12.16, Inkscape 1.4, Ghostscript 10.05.1, Pillow 13.0.0, PyMuPDF 1.26.6.

Observed result: **26 tests passed, 0 failures, 0 errors, 0 skips** (9.090 seconds). This is the implementation test run, not ongoing CI or a real client evaluation.

| Area | Exercised behavior |
| --- | --- |
| Core & palette | Exact sRGB, black/white contrast, invalid input, offline catalogue lookup |
| SVG audit | Valid geometry, malformed XML/viewBox, duplicate/missing IDs, embedded raster, external URLs, scripts, DTD/processing instructions and live-text portability |
| Revision & approvals | Named locked-subtree checks, explicit actor/confirmation, full-project mandatory gates, current-version QA, revision invalidation, non-overwrite |
| Render & export | Actual 16/24/32 px renders, approved background simulations, real PNG/JPG/SVG, transparency/dimensions, fake file rejection, unchanged approved source and format check |
| Final integrations | Genuine SVG, PNG, JPG, vector PDF (opened/rendered and checked for vector drawings/no raster objects), EPS (opened/rendered via Ghostscript), variant-specific format/size scope |
| Delivery | Preview/modified/unapproved/incomplete exports rejected, ZIP path traversal and tampering rejected, complete approved package opens and verifies with SHA-256/CRC, previous ZIP preserved |

See [README.md](README.md) for dependencies, command examples and limits. Test results cover the synthetic fixtures, not all SVG features, fonts, target renderers or every possible project. Native AI/CDR, press profiles, EPS vector-only certification, print/embroidery proofs, legal clearance, real user approvals and design/typography quality are not certified by these tests.

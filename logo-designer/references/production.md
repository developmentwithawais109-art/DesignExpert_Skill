# Digital vectorization, final delivery and logo guidelines

## Contents
- Digital artwork workflow
- Final variants and formats
- Production and usage guidelines
- Package and deliver
- Source coverage

## Digital artwork workflow

Transform the approved original sketches into clean digital artwork, not simply a raster picture of a logo. Begin with flat monochrome form; refine the geometry and typography before evaluating color, gradients or effects. Seek client approval at meaningful decisions (type, shapes, color, supporting lockups) and do not alter agreed elements.

1. Bring an original sketch into an appropriate vector tool or author original paths. Place the sketch on a separate low-opacity locked reference layer if useful, or start with primitives; draw with Pen/Bezier curves and intentional straight segments. Never trace another brand or stock artwork.
2. Explore proportion and geometry with guides/grid, repeated modules, circles/rectangles/lines, boolean join/subtract/intersect, compound paths and intentional negative space. Tools shown in supplied tutorials include Illustrator pen, direct selection/curvature, shape builder/Pathfinder, offset paths, width/expand appearance, smooth and alignment tools. CorelDRAW examples use original primitives, reflection, contour and trims. Other vector editors or genuinely generated paths can accomplish equivalent tasks. Exact menus/commands may vary.
3. Smooth curves and optimize anchor points, keep clean joins, consistent radii and stroke weights, remove unnecessary points/stray shapes and improve optical corrections. Treat grids as guides, not compulsory golden-ratio constructions. Design actual negative-space cutouts rather than pasted opaque white shapes.
4. Set exact approved wordmark/tagline; preserve original editable lettering or source and appropriately licensed font information. For portable exports, outline text when appropriate; retain an editable type version if agreed. Re-check kerning, legibility, size and outlines.
5. Develop the approved palette and lockups. Check global color values, spacing, guide-free visible bounds and orientation at real scales. Perform actual SVG and raster/PDF rendering where feasible. See [quality-assurance.md](quality-assurance.md).
6. Preserve concept/revision history and final master. If source is raster-only and accurate vector recreation is impossible, explain and label the approximation. An SVG with an embedded bitmap is not genuine editable vectorization. Do not claim image-generated concepts are finished vectors unless actually rebuilt and checked.

## Final logo variations

Deliver the approved primary logo and only relevant agreed variants. Do not invent unrelated symbols just for completeness.

- Primary mark and approved secondary/alternate mark.
- Horizontal and stacked/vertical lockups as needed.
- Symbol-only/monogram/icon where an actual identity symbol exists; wordmark-only version when applicable.
- Full color, solid black, white/reversed, monochrome and applicable light/dark/background variants; gradient/effect version only when deliberate and approved, with practical flat fallback as applicable.
- Favicon/compact responsive mark and social avatar or app icon where required.
- Optional tagline/no-tagline, multilingual or reproduction-specific versions if approved. Simplify small variants without creating a new identity.

Compare all variants at matching scale as well as actual target dimensions, and keep relationship across formats and colors. A compact icon may need 16–32 px tests; determine actual minimums for each mark.

## File formats

| Format | Purpose | Checks / notes |
| --- | --- | --- |
| SVG | Resolution-independent digital vector and portable source | Clean real paths and viewBox, correct fills/transparent areas, no embedded raster-only dependency, rendered/validated. |
| AI | Editable Adobe Illustrator native source | Provide only if actually supported and valid; retain layers/source and appropriate editable type where agreed. Do not rename another format as AI. |
| CDR | Editable CorelDRAW native source (a format in the cosmetics case-study delivery) | Offer only if actually supported and requested; do not relabel other formats. |
| EPS | Vector interchange/printing (where vendor needs it) | Confirm actual output is vector and compatible with requested print workflow; test. |
| PDF | Sharing, proofing and print-ready vector where supported | Export paths and correct page/artboard; confirm fonts, color and actual print/vendor specs. Label proof versus confirmed press-ready file. |
| PNG | Raster export, transparent when requested | Correct dimensions, alpha, sharp edge rendering, no clipping; multiple sizes when agreed. |
| JPG/JPEG | General raster usage | Opaque background chosen intentionally, suitable resolution/quality; not transparent or vector. |

Vector artwork is mathematically represented curves/shapes and can scale without pixelation of genuine vectors; raster is a fixed pixel grid (e.g., PNG/JPG). Some SVG/PDF/EPS can contain raster content, so extension alone doesn't verify vector quality. Do not promise unavailable formats: state what can be generated and suggest a valid alternative (e.g., SVG/PDF for editable vector interchange where native AI is not possible). Only claim tested file validity after opening/rendering it.

## Logo brand guidelines

Document actual final artwork, not generic mockups or arbitrary standards. Include:

- Logo concept and rationale, approved primary/secondary/lockups and their designated roles.
- Brand color palette: primary/support/accent/neutral roles, exact HEX, RGB, actual CMYK print profile values where required, and verified spot/Pantone when necessary. Label any estimated conversion; confirm process, substrate and printer specifications. Provide black, white and mono versions.
- Typography specification: family/style/case/weights, approved custom lettering use, supporting brand families/fallbacks and license conditions; distinguish logo outlines from fonts that are meant to be editable.
- Clear space: define an exclusion zone based on a stable, measurable icon or letter element, illustrate how to measure, prohibit other text/elements/edges inside that zone.
- Minimum sizes: document actual tested widths/heights for each variant, digital px and print mm/in as applicable; use compact mark where full wordmark/secondary text no longer reads.
- Correct use: approved backgrounds, contrast, spacing, lockups, clear space and color variants. Incorrect use: stretching, distortion, recoloring or unauthorized gradients/shadows/outlines, rotation, crowding, rearranged/changed type, low-contrast or busy background and clipping. Show with the actual mark if needed.
- Practical examples: selected website/header, profile/avatar, app, signage, packaging, business card, merchandise, emboss/embroidery as relevant. Use realistic mockups only after actual logo work; demonstrate intended use.
- Original artwork, source history, licensing/ownership terms as agreed; clarify preliminary rights-screen limits.

For business-card application, communicate company/mark, name, necessary contact(s) and optional title as appropriate; prefer readable, purposeful hierarchy with front/back if needed. The master study used 3.5 × 2 inches as a common wallet/card-holder example, not a universal maximum or production requirement. Confirm regional format, bleed, safe margins, paper and printer specs. A long-lived identity/card should not become dated through flashy trend-only styling; distinguish a temporary campaign.

## Package and deliver

1. Obtain final design approval or explicit final-selection delegation, confirm agreed formats/variants, deadline and ownership expectations.
2. Produce only verified approved files, name consistently by design version, variant, arrangement, color mode/background and format (e.g. brand-primary-horizontal-fullcolor.svg). Keep editable master, outlined portable files, raster exports, documentation, license records and revisions distinguishable. Never overwrite the approved baseline without retaining it.
3. Open and inspect all exports at relevant sizes, validate archive and manifest, test transparent/background versions, document tested minimum sizes and applicable limitations. Use [quality-assurance.md](quality-assurance.md); fix and re-export any failures. Do not claim physical tests or legal registration absent actual evidence.
4. Provide a clear deliverable inventory, actual available verified file links/package and short guidance on when to use each. State what is incomplete, approximate or not technically available, and recommend workable alternatives. Do not send placeholders as final assets.
5. Preserve the approved final design/source, version history and agreed licensing/ownership records. Fulfill agreed deadline/scope; request authorization before publishing client's files externally; keep third-party raw materials private.

## Research basis

Part 1 responsibilities 10, 11, 12, 14 and file formats/variations/usage guidance; screenshots SS 07–08 and the three vectorization tutorials; Part 2 master Vector vs Raster, business card, logo identity lesson and exercises; Part 3 sections 5, 7–8, 9, 11–12. Original process/wordmark cases illustrate digital construction, color/background variants and actual-use presentation, not artwork to reproduce. Source catalogue: [assets/inspiration-index.md](../assets/inspiration-index.md).

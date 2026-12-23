"""Local tests: synthetic artwork only; no external assets or client data."""
from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
from common import sha256
from compare_revision import compare
from export_logo import export_logo, verify_file
from package_delivery import package, validate_archive
from palette import color, contrast
from project_state import approval
from render_checks import render_checks
from svg_qa import audit

SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="120" height="80" viewBox="0 0 120 80">
<path id="locked" fill="#24445F" d="M12 12 L42 12 L42 68 L12 68 Z"/>
<path id="editable" fill="#CF8847" d="M58 12 Q108 12 108 40 Q108 68 58 68 Z"/>
</svg>"""
RENDER_READY = bool(shutil.which("inkscape") and importlib.util.find_spec("PIL"))
FULL_READY = bool(RENDER_READY and importlib.util.find_spec("fitz") and shutil.which("gs"))


class Fixture(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.logo = self.root/"original.svg"
        self.logo.write_text(SVG)

    def file(self, name, content):
        p = self.root/name
        p.write_text(content)
        return p

    def cli(self, script, *args, ok=True):
        p = subprocess.run([sys.executable, str(SCRIPTS/script), *map(str,args)],
                           capture_output=True, text=True, timeout=90)
        if ok:
            self.assertEqual(p.returncode, 0, p.stdout+p.stderr)
        else:
            self.assertNotEqual(p.returncode, 0, p.stdout+p.stderr)
        return p

    def project(self, mode="targeted"):
        p = self.root/"project.json"
        self.cli("project_state.py", "init", p, "--brand", "Test geometry", "--id", "test-geometry",
                 "--mode", mode, "--brief", "Synthetic shape exercise.")
        return p

    def qa_gate(self, p):
        self.cli("project_state.py", "gate", p, "quality-assurance", "approved",
                 "--note", "Synthetic fixture QA", "--by", "Test approver", "--confirmed")

    def approve(self, p, formats=("svg",), widths=(), ok=True, confirmed=True):
        args = ["approve-final", p, "--source", "primary="+str(self.logo), "--formats", *formats,
                "--by", "Test approver", "--note", "Synthetic confirmed scope",
                "--qa-note", "Digital fixture only"]
        if widths:
            args += ["--widths", *map(str,widths)]
        if "jpg" in formats:
            args += ["--jpg-background", "#FFFFFF"]
        if confirmed:
            args += ["--confirmed"]
        return self.cli("project_state.py", *args, ok=ok)


class StaticTests(Fixture):
    def test_palette_black_white(self):
        self.assertEqual(color("#000000")["cmyk_estimate_percent"],[0,0,0,100])
        self.assertEqual(color("ffffff")["rgb"],[255,255,255])
        self.assertEqual(contrast([0,0,0],[255,255,255]),21)
        self.assertEqual(contrast([10,20,30],[10,20,30]),1)

    def test_palette_bad_input(self):
        with self.assertRaises(ValueError):
            color("#GGGGGG")
        self.cli("palette.py", "primary=#fff", ok=False)

    def test_palette_cli(self):
        data=json.loads(self.cli("palette.py","primary=#24445F","accent=#CF8847").stdout)
        self.assertEqual(len(data["contrast_pairs"]),1)
        self.assertIn("estimate",data["limitations"])

    def test_clean_svg(self):
        r=audit(self.logo,portable=True)
        self.assertFalse(r["errors"])
        self.assertEqual(r["vector_elements"],2)
        self.assertEqual(r["literal_hex_colors"],["#24445F","#CF8847"])

    def test_malformed_svg_and_viewbox(self):
        for n,s in [("bad.svg","<svg>"),("box.svg",SVG.replace("0 0 120 80","0 0 0 80"))]:
            with self.subTest(n=n):
                self.assertTrue(audit(self.file(n,s),True)["errors"])

    def test_raster_and_external_svg_rejected(self):
        for extra in ['<image href="data:image/png;base64,AAAA"/>',
                      '<use href="https://example.test/file.svg#item"/>',
                      '<path d="M0 0L2 2" fill="url(https://example.test/paint)"/>',
                      '<script>alert(1)</script>',
                      '<foreignObject/>',
                      '<g onclick="alert(1)"/>',
                      '<style>@import "https://example.test/x";</style>']:
            with self.subTest(extra=extra):
                self.assertTrue(audit(self.file("bad.svg",SVG.replace("</svg>",extra+"</svg>")),True)["errors"])

    def test_dtd_and_processing_instruction_rejected(self):
        for pre in ['<!DOCTYPE svg [<!ENTITY foo "test">]>',
                    '<?xml-stylesheet href="https://example.test/a.css"?>']:
            self.assertTrue(audit(self.file("bad.svg",pre+SVG),True)["errors"])

    def test_live_text_portability(self):
        live=self.file("live.svg",SVG.replace("</svg>",'<text x="2" y="3">Example</text></svg>'))
        self.assertTrue(audit(live,True)["errors"])
        self.assertFalse(audit(live,False)["errors"])
        self.assertTrue(audit(live,False)["warnings"])

    def test_duplicate_and_missing_reference(self):
        bad=self.file("bad.svg",SVG.replace('id="editable"','id="locked"') )
        self.assertTrue(audit(bad,True)["errors"])
        missing=self.file("missing.svg",SVG.replace("</svg>",'<use href="#absent"/></svg>'))
        self.assertTrue(audit(missing,True)["errors"])

    def test_revision_locked_and_changed(self):
        after=self.file("changed.svg",SVG.replace("#CF8847","#FF0000"))
        r=compare(self.logo,after,["locked"])
        self.assertEqual(r["changed_ids"],["editable"])
        self.assertFalse(r["locked_subtree_violations"])
        self.assertEqual(compare(self.logo,after,["editable"])["locked_subtree_violations"],["editable"])

    def test_inspiration_catalogue(self):
        data=json.loads(self.cli("lookup_inspiration.py","moodboard","--kind","links","--limit",5).stdout)
        self.assertGreaterEqual(data["matches"],32)
        self.assertEqual(len(data["results"]),5)
        self.assertIn("not been checked",data["notice"])

    def test_no_approval_without_confirmation_or_qa(self):
        p=self.project()
        self.approve(p,ok=False)
        self.qa_gate(p)
        self.approve(p,ok=False,confirmed=False)
        with self.assertRaises(ValueError):
            approval(p)

    def test_full_project_gate_required(self):
        p=self.project("new")
        self.qa_gate(p)
        self.approve(p,ok=False)
        for s in ("brief","research-positioning","category-style","moodboard","concept-selection","refinement"):
            self.cli("project_state.py","gate",p,s,"approved","--note","Fixture confirmation",
                     "--by","Test approver","--confirmed")
        self.approve(p)
        self.assertEqual(approval(p)[1]["sources"]["primary"],sha256(self.logo))

    def test_gate_requires_actor(self):
        p=self.project()
        self.cli("project_state.py","gate",p,"moodboard","approved","--note","unconfirmed",ok=False)

    def test_revision_invalidates_and_rechecks_qa(self):
        p=self.project()
        self.qa_gate(p)
        self.approve(p)
        self.cli("project_state.py","revision",p,"--feedback","Change accent","--locked","locked")
        self.assertEqual(json.loads(p.read_text())["version"],2)
        self.assertIn("previous_approval",json.loads(p.read_text())["events"][-1])
        self.approve(p,ok=False)
        self.qa_gate(p)
        self.approve(p)

    def test_init_no_overwrite(self):
        p=self.project()
        old=sha256(p)
        self.cli("project_state.py","init",p,"--brand","New","--id","test","--brief","changed",ok=False)
        self.assertEqual(sha256(p),old)

    def test_archive_path_traversal_rejected(self):
        z=self.root/"unsafe.zip"
        with zipfile.ZipFile(z,"w") as f:
            f.writestr("../secret","bad")
        with self.assertRaises(ValueError):
            validate_archive(z)


@unittest.skipUnless(RENDER_READY,"Requires Inkscape and Pillow")
class RenderTests(Fixture):
    def test_render_checks_actual_sizes(self):
        out=self.root/"qa"
        r=render_checks(self.logo,out,[16,24,32],["#FFFFFF","#121827"])
        self.assertEqual(len(r["artifacts"]),9)
        self.assertEqual(verify_file(out/"original-16px.png")["width"],16)
        self.assertTrue(verify_file(out/"original-16px.png")["has_transparency"])
        self.assertFalse(verify_file(out/"on-ffffff-16px.png")["has_transparency"])
        self.assertIn("not tested",r["visual_review"])

    def test_preview_export_png_jpg_svg(self):
        out=self.root/"preview"
        r=export_logo(self.logo,out,"primary",["svg","png","jpg"],[64],"#FFFFFF")
        self.assertEqual(r["kind"],"preview")
        self.assertEqual(len(r["files"]),3)
        self.assertEqual(sha256(self.logo),sha256(out/"primary.svg"))
        self.assertEqual(verify_file(out/"primary-64px.jpg")["width"],64)
        self.assertFalse(verify_file(out/"primary-64px.jpg")["has_transparency"])
        with self.assertRaises(FileExistsError):
            export_logo(self.logo,out,"primary",["svg"],[])

    def test_reject_mismatched_dimensions_and_fake_png(self):
        out=self.root/"preview"
        export_logo(self.logo,out,"primary",["png"],[32])
        with self.assertRaises(ValueError):
            verify_file(out/"primary-32px.png",64)
        fake=self.file("fake.png","not png")
        with self.assertRaises(OSError):
            verify_file(fake)

    def test_reject_unapproved_or_changed_source(self):
        p=self.project()
        self.qa_gate(p)
        with self.assertRaises(ValueError):
            export_logo(self.logo,self.root/"not-approved","primary",["svg"],[],project=p)
        self.approve(p)
        self.logo.write_text(SVG.replace("#CF8847","#FF0000"))
        with self.assertRaises(ValueError):
            export_logo(self.logo,self.root/"changed","primary",["svg"],[],project=p)

    def test_reject_unapproved_format(self):
        p=self.project()
        self.qa_gate(p)
        self.approve(p)
        with self.assertRaises(ValueError):
            export_logo(self.logo,self.root/"not-approved","primary",["png"],[32],project=p)

    def test_package_preview_or_modified_export_refused(self):
        p=self.project()
        self.qa_gate(p)
        self.approve(p)
        docs=[self.file("guidelines.md","Fixture guidelines"),self.file("qa.md","Fixture QA")]
        preview=self.root/"preview"
        export_logo(self.logo,preview,"primary",["svg"],[])
        with self.assertRaises(ValueError):
            package(p,self.root/"bad.zip",[preview],*docs)
        out=self.root/"final"
        export_logo(self.logo,out,"primary",["svg"],[],project=p)
        (out/"primary.svg").write_text(SVG.replace("#CF8847","#666666"))
        with self.assertRaises(ValueError):
            package(p,self.root/"bad.zip",[out],*docs)

    def test_per_variant_approved_scope(self):
        p=self.project()
        self.qa_gate(p)
        compact=self.file("compact.svg",SVG.replace("#CF8847","#24445F"))
        scope=self.file("scope.json",json.dumps({
            "primary":{"formats":["svg"],"widths":[]},
            "compact":{"formats":["png"],"widths":[16,32]}
        }))
        self.cli("project_state.py","approve-final",p,"--source","primary="+str(self.logo),
                 "--source","compact="+str(compact),"--scope-file",scope,"--by","Test approver",
                 "--note","Fixture scope","--qa-note","Synthetic QA","--confirmed")
        primary=self.root/"primary-export"
        icon=self.root/"compact-export"
        export_logo(self.logo,primary,"primary",["svg"],[],project=p)
        with self.assertRaises(ValueError):
            export_logo(compact,icon,"compact",["png"],[32],project=p)
        export_logo(compact,icon,"compact",["png"],[16,32],project=p)
        guide=self.file("guide.md","Fixture guidelines")
        qa=self.file("qa.md","Fixture QA")
        with self.assertRaises(ValueError):
            package(p,self.root/"incomplete.zip",[primary],guide,qa)
        result=package(p,self.root/"complete.zip",[primary,icon],guide,qa)
        self.assertEqual(result["file_count"],5)

    def test_pack_verify_and_tamper(self):
        p=self.project()
        self.qa_gate(p)
        self.approve(p)
        out=self.root/"final"
        export_logo(self.logo,out,"primary",["svg"],[],project=p)
        docs=[self.file("guidelines.md","Fixture guidelines"),self.file("qa.md","Fixture QA")]
        archive=self.root/"final.zip"
        r=package(p,archive,[out],*docs)
        self.assertEqual(r["file_count"],3)
        self.assertTrue(validate_archive(archive)["verified"])
        # Rebuild the ZIP with changed bytes but same manifest/filenames.
        bad=self.root/"bad.zip"
        with zipfile.ZipFile(archive) as orig, zipfile.ZipFile(bad,"w") as changed:
            for name in orig.namelist():
                changed.writestr(name,b"altered" if name=="logos/primary.svg" else orig.read(name))
        with self.assertRaises(ValueError):
            validate_archive(bad)
        # An existing package is never silently replaced.
        with self.assertRaises(FileExistsError):
            package(p,archive,[out],*docs)
        self.assertTrue(validate_archive(archive)["verified"])


@unittest.skipUnless(FULL_READY,"Requires Inkscape, Pillow, PyMuPDF and Ghostscript")
class FullExportTests(Fixture):
    def test_all_five_formats_final_delivery(self):
        p=self.project()
        self.qa_gate(p)
        formats=["svg","png","jpg","pdf","eps"]
        widths=[32,256]
        self.approve(p,formats,widths)
        out=self.root/"export"
        manifest=export_logo(self.logo,out,"primary",formats,widths,"#FFFFFF",p)
        self.assertEqual(len(manifest["files"]),7)
        report=verify_file(out/"primary.pdf")
        self.assertGreater(report["vector_drawings"],0)
        self.assertEqual(report["raster_images"],0)
        self.assertIn("render",verify_file(out/"primary.eps"))
        qa=self.file("qa.md","Synthetic export checks; physical print and trademark not tested.")
        guide=self.file("guide.md","Synthetic worksheet: not client artwork.")
        archive=self.root/"delivery.zip"
        result=package(p,archive,[out],guide,qa)
        self.assertTrue(result["verified"])
        self.assertEqual(result["file_count"],9)


if __name__ == "__main__":
    unittest.main(verbosity=2)

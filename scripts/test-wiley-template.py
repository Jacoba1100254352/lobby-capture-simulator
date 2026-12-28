#!/usr/bin/env python3
"""Check the two published WileyDesign layouts without downloading or distributing either one."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from zipfile import ZipFile


class TemplateTest(unittest.TestCase):
    resources = ("USG.cls", "LETTERSP.STY", "NJDnatbib.sty", "images/Wiley_logo.eps",
                 "images/Wiley_logo-eps-converted-to.pdf")

    def install(self, prefix, *, omit=None, extra=None):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = Path(__file__).with_name("fetch-wiley-template.sh")
            script = root/"scripts"/source.name
            script.parent.mkdir()
            shutil.copyfile(source, script)
            cache = root/"paper/.wiley-template"
            cache.mkdir(parents=True)
            with ZipFile(cache/"WileyDesign.zip", "w") as z:
                for name in self.resources:
                    if name != omit:
                        z.writestr(prefix+name, name)
                z.writestr(prefix+"sample.log", "unneeded")
                if extra:
                    z.writestr(extra, "ambiguous")
            result = subprocess.run(["sh", script], capture_output=True, text=True)
            dest = cache/"Optimal-Design-layout"
            if omit or extra:
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(dest.exists())
            else:
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual({p.relative_to(dest).as_posix(): p.read_text()
                                  for p in dest.rglob("*") if p.is_file()}, {k: k for k in self.resources})

    def test_original_and_nested_layouts(self):
        for root in ("Optimal-Design-layout/", "OD-TwoColumn (Nov 2026)/Wiley Standard PDF Layout/"):
            with self.subTest(prefix=root):
                self.install(root)

    def test_reject_partial_or_ambiguous_archive(self):
        self.install("current/", omit="NJDnatbib.sty")
        self.install("current/", extra="previous/USG.cls")


if __name__ == "__main__":
    unittest.main()

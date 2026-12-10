# SPDX-License-Identifier: MIT
# Copyright (c) 2026 VanguardMod
"""Tests for md3check.py, on synthetic models only (see synth.py for why)."""

from __future__ import annotations

import contextlib
import io
import os
import sys
import tempfile
import unittest
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

import md3check  # noqa: E402
import synth  # noqa: E402

VENOM_SHADER = "models/weapons2/venom/venom.tga"
FWD = synth.IDENTITY


def levels(model, level):
    return [m for lvl, m in model.issues if lvl == level]


def gun(n_tris=2000, tags=(("tag_barrel", (30.0, 0.0, 0.0), FWD), ("tag_flash", (40.0, 0.0, 0.0), FWD)),
        shader=VENOM_SHADER):
    # Several surfaces of <= 900 triangles each, like a real export would be
    # split, so the "over 1000 vertices per surface" warning stays quiet.
    surfaces = []
    left = n_tris
    while left:
        n = min(left, 900)
        verts, tris = synth.strip(n)
        surfaces.append((f"part{len(surfaces)}", verts, tris, [shader]))
        left -= n
    return synth.md3(surfaces, tags=tags)


def run_main(args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = md3check.main(args)
    return rc, buf.getvalue()


class ParseTests(unittest.TestCase):
    def test_cube_summary(self):
        verts, tris = synth.cube(8.0)
        data = synth.md3([("body", verts, tris, ["models/test/body.tga"])],
                         tags=[("tag_barrel", (4.0, 0.0, 0.0), FWD)])
        m = md3check.parse_md3("cube.md3", data)
        self.assertEqual(m.version, 15)
        self.assertEqual(len(m.frames), 1)
        self.assertEqual(m.tag_names, ["tag_barrel"])
        self.assertEqual(m.num_tris, 12)
        self.assertEqual(m.num_verts, 8)
        self.assertEqual(m.surfaces[0].shaders, ["models/test/body.tga"])
        self.assertEqual(m.bounds(), ((-4.0, -4.0, -4.0), (4.0, 4.0, 4.0)))
        self.assertEqual(levels(m, "ERROR"), [])
        self.assertEqual(levels(m, "WARN"), [])
        text = "\n".join(md3check.describe(m))
        self.assertIn("tag_barrel", text)
        self.assertIn("12 triangles, 8 vertices", text)
        self.assertIn("8.0 x 8.0 x 8.0 units", text)

    def test_multiple_frames_and_tags_per_frame(self):
        verts, tris = synth.cube()
        data = synth.md3([("s", verts, tris, ["a.tga"])], frames=5,
                         tags=[("tag_a", (0, 0, 0), FWD), ("tag_b", (1, 2, 3), FWD)])
        m = md3check.parse_md3("anim.md3", data)
        self.assertEqual(len(m.frames), 5)
        self.assertEqual(len(m.tags), 5)
        self.assertEqual(m.tag("tag_b", 4).origin, (1.0, 2.0, 3.0))

    def test_mdc_and_wrong_version(self):
        verts, tris = synth.cube()
        m = md3check.parse_md3("x.mdc", synth.md3([("s", verts, tris, ["a"])], ident=b"IDPC"))
        self.assertTrue(any("MDC" in e for e in levels(m, "ERROR")))
        m = md3check.parse_md3("x.md3", synth.md3([("s", verts, tris, ["a"])], version=14))
        self.assertTrue(any("version 14" in e for e in levels(m, "ERROR")))

    def test_truncated_file(self):
        verts, tris = synth.cube()
        data = synth.md3([("s", verts, tris, ["a.tga"])])
        m = md3check.parse_md3("cut.md3", data[:200])
        self.assertTrue(levels(m, "ERROR"))
        m = md3check.parse_md3("tiny.md3", data[:20])
        self.assertTrue(levels(m, "ERROR"))

    def test_bad_triangle_index(self):
        verts, _ = synth.cube()
        m = md3check.parse_md3("bad.md3", synth.md3([("s", verts, [(0, 1, 99)], ["a.tga"])]))
        self.assertTrue(any("index missing" in e for e in levels(m, "ERROR")))

    def test_degenerate_triangle(self):
        verts, _ = synth.cube()
        m = md3check.parse_md3("deg.md3", synth.md3([("s", verts, [(0, 1, 1)], ["a.tga"])]))
        self.assertTrue(any("degenerate" in w for w in levels(m, "WARN")))

    def test_vertex_limits(self):
        verts, tris = synth.strip(1200)  # 1202 vertices
        m = md3check.parse_md3("big.md3", synth.md3([("s", verts, tris, ["a.tga"])]))
        self.assertTrue(any("2.60b" in w for w in levels(m, "WARN")))
        self.assertEqual(levels(m, "ERROR"), [])
        verts, tris = synth.strip(10000)  # 10002 vertices
        m = md3check.parse_md3("huge.md3", synth.md3([("s", verts, tris, ["a.tga"])]))
        self.assertTrue(any("drops models" in e for e in levels(m, "ERROR")))

    def test_shader_paths(self):
        verts, tris = synth.cube()
        cases = {
            "C:/Users/me/venom.tga": "ERROR",
            "models\\weapons2\\venom\\venom.tga": "WARN",
            "/models/weapons2/venom/venom.tga": "WARN",
            "Models/Weapons2/Venom/Venom.tga": "WARN",
        }
        for sh, level in cases.items():
            m = md3check.parse_md3("s.md3", synth.md3([("s", verts, tris, [sh])]))
            self.assertTrue(levels(m, level), f"{sh!r} should give {level}")
        m = md3check.parse_md3("s.md3", synth.md3([("s", verts, tris, [])]))
        self.assertTrue(any("no shader" in w for w in levels(m, "WARN")))

    def test_surface_name_suffix_is_cut(self):
        verts, tris = synth.cube()
        m = md3check.parse_md3("s.md3", synth.md3([("barrel_1", verts, tris, ["a.tga"])]))
        self.assertEqual(m.surfaces[0].name, "barrel")
        self.assertTrue(levels(m, "INFO"))

    def test_header_bounds_mismatch(self):
        verts, tris = synth.cube(8.0)
        data = synth.md3([("s", verts, tris, ["a.tga"])], bounds=((-1, -1, -1), (1, 1, 1)))
        m = md3check.parse_md3("b.md3", data)
        self.assertTrue(any("culling" in w for w in levels(m, "WARN")))

    def test_tag_axis_checks(self):
        verts, tris = synth.cube()
        scaled = ((2.0, 0, 0), (0, 1.0, 0), (0, 0, 1.0))
        data = synth.md3([("s", verts, tris, ["a.tga"])], frames=3, tags=[("tag_x", (0, 0, 0), scaled)])
        m = md3check.parse_md3("t.md3", data)
        warns = [w for w in levels(m, "WARN") if "orthonormal" in w]
        self.assertEqual(len(warns), 1, "one warning per tag, not per frame")
        self.assertIn("3 frames", warns[0])
        nan = ((float("nan"), 0, 0), (0, 1, 0), (0, 0, 1))
        m = md3check.parse_md3("n.md3", synth.md3([("s", verts, tris, ["a.tga"])], tags=[("tag_n", (0, 0, 0), nan)]))
        self.assertTrue(any("NaN" in e for e in levels(m, "ERROR")))

    def test_tag_name_warnings(self):
        verts, tris = synth.cube()
        data = synth.md3([("s", verts, tris, ["a.tga"])],
                         tags=[("Tag_Barrel", (0, 0, 0), FWD), ("barrel", (0, 0, 0), FWD)])
        m = md3check.parse_md3("t.md3", data)
        w = " ".join(levels(m, "WARN"))
        self.assertIn("case-sensitively", w)
        self.assertIn("does not start with 'tag_'", w)


class RequireTagsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "gun.md3")
        with open(self.path, "wb") as fh:
            fh.write(gun(tags=(("Tag_Barrel", (0, 0, 0), FWD), ("tag_flash", (1, 0, 0), FWD))))

    def tearDown(self):
        self.tmp.cleanup()

    def test_present_tag_passes(self):
        rc, _ = run_main(["--require-tags", "tag_flash", self.path])
        self.assertEqual(rc, 0)

    def test_missing_tag_fails_with_case_hint(self):
        rc, out = run_main(["--require-tags", "tag_flash,tag_barrel", self.path])
        self.assertEqual(rc, 1)
        self.assertIn("required tag 'tag_barrel' is missing", out)
        self.assertIn("wrong case", out)

    def test_unreadable_file_is_exit_2(self):
        rc, _ = run_main([os.path.join(self.tmp.name, "nope.md3")])
        self.assertEqual(rc, 2)

    def test_strict_turns_warnings_into_failure(self):
        rc, _ = run_main(["--strict", self.path])  # Tag_Barrel -> case warning
        self.assertEqual(rc, 1)

    def test_read_from_pk3(self):
        pk3 = os.path.join(self.tmp.name, "test.pk3")
        with zipfile.ZipFile(pk3, "w") as zf:
            zf.write(self.path, "models/test/Gun.md3")
        rc, out = run_main([f"{pk3}:models/test/gun.md3"])  # case-insensitive like the game
        self.assertEqual(rc, 0)
        self.assertIn("models/test/Gun.md3 (test.pk3)", out)


class VenomRuleTests(unittest.TestCase):
    def check(self, name, data):
        m = md3check.parse_md3(name, data)
        md3check.venom_rules(m, name)
        return m

    def test_good_first_person_model(self):
        m = self.check("models/weapons2/venom/v_venom.md3", gun(2000))
        self.assertEqual(levels(m, "ERROR"), [])
        self.assertEqual(levels(m, "WARN"), [])

    def test_missing_tag_barrel_is_error(self):
        m = self.check("v_venom.md3", gun(2000, tags=(("tag_flash", (40, 0, 0), FWD),)))
        self.assertTrue(any("tag_barrel" in e for e in levels(m, "ERROR")))

    def test_missing_tag_flash_and_budget_warn(self):
        m = self.check("venom.md3", gun(3000, tags=(("tag_barrel", (30, 0, 0), FWD),)))
        w = " ".join(levels(m, "WARN"))
        self.assertIn("tag_flash", w)
        self.assertIn("500-1000", w)

    def test_tag_barrel_must_point_forward(self):
        back = ((-1.0, 0, 0), (0, -1.0, 0), (0, 0, 1.0))
        m = self.check("venom.md3", gun(800, tags=(("tag_barrel", (0, 0, 0), back), ("tag_flash", (0, 0, 0), FWD))))
        self.assertTrue(any("+X" in w for w in levels(m, "WARN")))

    def test_shader_outside_venom_folder(self):
        m = self.check("venom.md3", gun(800, shader="models/multiplayer/mg42/s_mg42.tga"))
        self.assertTrue(any("outside models/weapons2/venom/" in w for w in levels(m, "WARN")))

    def test_barrel_must_be_centred_on_x(self):
        verts, tris = synth.cube(4.0, center=(10.0, 0.0, 0.0))
        ok = self.check("v_venom_barrel.md3", synth.md3([("b", verts, tris, [VENOM_SHADER])]))
        self.assertEqual(levels(ok, "WARN"), [])
        verts, tris = synth.cube(4.0, center=(10.0, 3.0, 0.0))
        off = self.check("venom_barrel.md3", synth.md3([("b", verts, tris, [VENOM_SHADER])]))
        self.assertTrue(any("wobble" in w for w in levels(off, "WARN")))

    def test_unknown_name(self):
        m = self.check("gatling.md3", gun(800))
        self.assertTrue(any("not a model name" in w for w in levels(m, "WARN")))


def full_venom_set(upper_icon=False):
    """Every required and optional Venom file, synthetic, all valid."""
    import synth as s
    loop = s.wav(seconds=0.6, freq=450.0)  # 450 Hz * 0.6 s = 270 whole cycles: seamless
    icon = "icons/ICONW_VENOM.tga" if upper_icon else "icons/iconw_venom.tga"
    barrel_v, barrel_t = s.cube(4.0, center=(10.0, 0.0, 0.0))
    return [
        ("models/weapons2/venom/v_venom.md3", gun(2000)),
        ("models/weapons2/venom/venom.md3", gun(800)),
        ("models/weapons2/venom/v_venom_barrel.md3",
         s.md3([("b", barrel_v, barrel_t, ["models/weapons2/venom/venom_barrel.tga"])])),
        ("models/weapons2/venom/venom.tga", s.tga(512, 512, 24)),
        ("models/weapons2/venom/venom_barrel.tga", s.tga(256, 256, 24)),
        ("sound/weapons/venom/venom_spinup.wav", s.wav(seconds=0.6)),
        ("sound/weapons/venom/venom_fire.wav", loop),
        ("sound/weapons/venom/venom_spindown.wav", s.wav(seconds=1.0)),
        ("sound/weapons/venom/venom_reload.wav", s.wav(seconds=3.2)),
        (icon, s.tga(128, 64, 32, alpha=0)),
        ("icons/iconw_venom_1_select.tga", s.tga(128, 64, 32, alpha=0)),
    ]


class VenomChecklistTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def checklist(self, root):
        buf = io.StringIO()
        rc = md3check.venom_checklist(root, out=buf)
        return rc, buf.getvalue()

    def test_complete_folder_passes(self):
        synth.write_tree(self.tmp.name, full_venom_set())
        rc, out = self.checklist(self.tmp.name)
        self.assertEqual(rc, 0, out)
        self.assertIn("checklist: OK (0 errors, 0 warnings)", out)
        self.assertIn("venom_barrel.tga", out)  # referenced skin got checked

    def test_complete_pk3_passes_via_cli(self):
        pk3 = os.path.join(self.tmp.name, "zz_venom.pk3")
        with zipfile.ZipFile(pk3, "w") as zf:
            for rel, data in full_venom_set():
                zf.writestr(rel, data)
        rc, out = run_main(["--venom", pk3])
        self.assertEqual(rc, 0, out)

    def test_missing_required_file_fails(self):
        files = [f for f in full_venom_set() if not f[0].endswith("venom_reload.wav")]
        synth.write_tree(self.tmp.name, files)
        rc, out = self.checklist(self.tmp.name)
        self.assertEqual(rc, 1)
        self.assertIn("venom_reload.wav", out)
        self.assertIn("the Venom stays disabled", out)

    def test_wrong_case_path_warns(self):
        pk3 = os.path.join(self.tmp.name, "case.pk3")
        with zipfile.ZipFile(pk3, "w") as zf:
            for rel, data in full_venom_set(upper_icon=True):
                zf.writestr(rel, data)
        rc, out = self.checklist(pk3)
        self.assertEqual(rc, 0)
        self.assertIn("use lower case", out)

    def test_bad_icon_and_sound_fail(self):
        files = dict(full_venom_set())
        files["icons/iconw_venom.tga"] = synth.tga(100, 50, 24)       # wrong size, no alpha
        files["sound/weapons/venom/venom_fire.wav"] = synth.wav(fmt_tag=3, bits=32)  # float
        synth.write_tree(self.tmp.name, files.items())
        rc, out = self.checklist(self.tmp.name)
        self.assertEqual(rc, 1)
        self.assertIn("expected 128x64", out)
        self.assertIn("needs an alpha channel", out)
        self.assertIn("IEEE float", out)


if __name__ == "__main__":
    unittest.main()

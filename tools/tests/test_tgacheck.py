# SPDX-License-Identifier: MIT
# Copyright (c) 2026 VanguardMod
"""Tests for tgacheck.py, on synthetic images only (see synth.py for why)."""

from __future__ import annotations

import contextlib
import io
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

import synth  # noqa: E402
import tgacheck  # noqa: E402


def levels(info, level):
    return [m for lvl, m in info.issues if lvl == level]


class TgaTests(unittest.TestCase):
    def test_plain_24bit(self):
        info = tgacheck.parse_tga("a.tga", synth.tga(256, 128, 24))
        self.assertEqual((info.width, info.height, info.pixel_size), (256, 128, 24))
        self.assertFalse(info.has_alpha)
        self.assertEqual(info.issues, [])

    def test_32bit_alpha_range(self):
        info = tgacheck.parse_tga("a.tga", synth.tga(64, 64, 32, alpha=40))
        self.assertTrue(info.has_alpha)
        self.assertEqual((info.alpha_min, info.alpha_max), (40, 40))
        self.assertEqual(info.issues, [])

    def test_opaque_32bit_is_info_only(self):
        info = tgacheck.parse_tga("a.tga", synth.tga(64, 64, 32, alpha=255))
        self.assertEqual(levels(info, "WARN"), [])
        self.assertTrue(levels(info, "INFO"))

    def test_not_power_of_two(self):
        info = tgacheck.parse_tga("a.tga", synth.tga(100, 64))
        self.assertTrue(any("power of two" in w for w in levels(info, "WARN")))

    def test_rle_decodes_and_warns(self):
        info = tgacheck.parse_tga("a.tga", synth.tga(128, 64, 32, rle=True, alpha=7))
        self.assertTrue(info.rle)
        self.assertEqual(levels(info, "ERROR"), [])
        self.assertTrue(any("RLE" in w for w in levels(info, "WARN")))
        self.assertEqual(info.alpha_min, 7)

    def test_truncated_rle_and_raw(self):
        info = tgacheck.parse_tga("a.tga", synth.tga(128, 64, 32, rle=True, truncate=10))
        self.assertTrue(any("RLE" in e for e in levels(info, "ERROR")))
        info = tgacheck.parse_tga("a.tga", synth.tga(64, 64, 24, truncate=1))
        self.assertTrue(any("truncated" in e for e in levels(info, "ERROR")))

    def test_unsupported_formats(self):
        self.assertTrue(levels(tgacheck.parse_tga("a", synth.tga(8, 8, 16)), "ERROR"))
        self.assertTrue(levels(tgacheck.parse_tga("a", synth.tga(8, 8, 8, image_type=1, colormap=1)), "ERROR"))
        self.assertTrue(levels(tgacheck.parse_tga("a", synth.tga(8, 8, 8, image_type=11)), "ERROR"))
        self.assertTrue(levels(tgacheck.parse_tga("a", b"\0" * 10), "ERROR"))

    def test_grey_8bit_loads(self):
        info = tgacheck.parse_tga("a.tga", synth.tga(16, 16, 8, image_type=3))
        self.assertEqual(levels(info, "ERROR"), [])

    def test_alpha_bits_declared_zero(self):
        info = tgacheck.parse_tga("a.tga", synth.tga(16, 16, 32, alpha=0, alpha_bits=0))
        self.assertTrue(any("0 alpha bits" in w for w in levels(info, "WARN")))

    def test_top_down_is_fine(self):
        info = tgacheck.parse_tga("a.tga", synth.tga(16, 16, 24, top_down=True))
        self.assertTrue(info.top_down)
        self.assertEqual(info.issues, [])

    def test_rules(self):
        info = tgacheck.parse_tga("a.tga", synth.tga(128, 64, 24))
        tgacheck.apply_rules(info, need_alpha=True, size=(128, 64))
        self.assertTrue(any("alpha" in e for e in levels(info, "ERROR")))
        info = tgacheck.parse_tga("a.tga", synth.tga(2048, 2048, 24))
        tgacheck.apply_rules(info)
        self.assertTrue(any("larger than" in w for w in levels(info, "WARN")))

    def test_venom_rules(self):
        ok = tgacheck.parse_tga("icons/iconw_venom.tga", synth.tga(128, 64, 32, alpha=0))
        tgacheck.venom_rules(ok, "icons/iconw_venom.tga")
        self.assertEqual(ok.issues, [])
        bad = tgacheck.parse_tga("icons/iconw_venom_1_select.tga", synth.tga(64, 64, 32, alpha=0))
        tgacheck.venom_rules(bad, "icons/iconw_venom_1_select.tga")
        self.assertTrue(any("expected 128x64" in e for e in levels(bad, "ERROR")))
        skin = tgacheck.parse_tga("x", synth.tga(1024, 1024, 24))
        tgacheck.venom_rules(skin, "models/weapons2/venom/venom.tga")
        self.assertTrue(any("larger than 512" in w for w in levels(skin, "WARN")))

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = os.path.join(tmp, "good.tga")
            bad = os.path.join(tmp, "bad.tga")
            with open(good, "wb") as fh:
                fh.write(synth.tga(64, 64, 32, alpha=0))
            with open(bad, "wb") as fh:
                fh.write(synth.tga(64, 64, 16))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                self.assertEqual(tgacheck.main([good]), 0)
                self.assertEqual(tgacheck.main([good, "--size", "32x32"]), 1)
                self.assertEqual(tgacheck.main([bad]), 1)
                self.assertEqual(tgacheck.main([os.path.join(tmp, "missing.tga")]), 2)
            self.assertIn("64x64 (power of two)", buf.getvalue())


if __name__ == "__main__":
    unittest.main()

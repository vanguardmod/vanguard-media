# SPDX-License-Identifier: MIT
# Copyright (c) 2026 VanguardMod
"""Tests for wavcheck.py, on synthetic sounds only (see synth.py for why)."""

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
import wavcheck  # noqa: E402


def levels(info, level):
    return [m for lvl, m in info.issues if lvl == level]


class WavTests(unittest.TestCase):
    def test_good_mono_16bit(self):
        info = wavcheck.parse_wav("a.wav", synth.wav(seconds=0.5))
        self.assertEqual((info.channels, info.rate, info.bits), (1, 22050, 16))
        self.assertAlmostEqual(info.seconds, 0.5, places=3)
        self.assertEqual(info.issues, [])

    def test_float_is_error(self):
        info = wavcheck.parse_wav("a.wav", synth.wav(fmt_tag=3, bits=32))
        self.assertTrue(any("IEEE float" in e for e in levels(info, "ERROR")))

    def test_extensible_pcm_is_fine_but_extensible_float_is_not(self):
        info = wavcheck.parse_wav("a.wav", synth.wav(extensible=True))
        self.assertEqual(levels(info, "ERROR"), [])
        info = wavcheck.parse_wav("a.wav", synth.wav(extensible=True, fmt_tag=3, bits=32))
        self.assertTrue(levels(info, "ERROR"))

    def test_stereo_rate_and_depth_warn(self):
        w = " ".join(levels(wavcheck.parse_wav("a", synth.wav(channels=2, rate=48000, bits=8)), "WARN"))
        self.assertIn("mono", w)
        self.assertIn("48000", w)
        self.assertIn("8-bit", w)

    def test_not_a_wav(self):
        self.assertTrue(levels(wavcheck.parse_wav("a", b"OggS" + b"\0" * 40), "ERROR"))

    def test_smpl_chunk_is_reported(self):
        info = wavcheck.parse_wav("a.wav", synth.wav(smpl=True))
        self.assertIn("smpl", info.chunks)
        self.assertTrue(any("ignores them" in i for i in levels(info, "INFO")))

    def test_loop_seam(self):
        # 450 Hz for 0.6 s = 270 whole cycles: seamless. 441 Hz from phase 1.5
        # = 264.6 cycles ending far from where it started: the seam jumps.
        clean = wavcheck.parse_wav("a", synth.wav(seconds=0.6, freq=450.0))  # 270 whole cycles
        self.assertTrue(wavcheck.loop_seam_ok(clean))
        clicky = wavcheck.parse_wav("a", synth.wav(seconds=0.6, freq=441.0, phase=1.5))
        self.assertFalse(wavcheck.loop_seam_ok(clicky))

    def test_venom_rules(self):
        ok = wavcheck.parse_wav("venom_fire.wav", synth.wav(seconds=0.6, freq=450.0))
        wavcheck.venom_rules(ok, "sound/weapons/venom/venom_fire.wav")
        self.assertEqual(ok.issues, [])
        long = wavcheck.parse_wav("venom_spinup.wav", synth.wav(seconds=2.0))
        wavcheck.venom_rules(long, "sound/weapons/venom/venom_spinup.wav")
        self.assertTrue(any("0.5-0.8 s" in w for w in levels(long, "WARN")))
        hi = wavcheck.parse_wav("venom_empty.wav", synth.wav(seconds=0.1, rate=44100))
        wavcheck.venom_rules(hi, "venom_empty.wav")
        self.assertTrue(any("22050" in w for w in levels(hi, "WARN")))

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "venom_fire.wav")
            with open(path, "wb") as fh:
                fh.write(synth.wav(seconds=0.6, freq=441.0, phase=1.5))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                self.assertEqual(wavcheck.main([path]), 0)
                self.assertEqual(wavcheck.main(["--loop", "--strict", path]), 1)
                self.assertEqual(wavcheck.main([os.path.join(tmp, "x.wav")]), 2)
            self.assertIn("mono", buf.getvalue())


if __name__ == "__main__":
    unittest.main()

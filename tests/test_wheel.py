import sys
import unittest
from pathlib import Path

import re2
from re2 import _re2


class WheelTests(unittest.TestCase):
    def test_wasm_extension(self):
        self.assertEqual(sys.platform, "emscripten")
        with Path(_re2.__file__).open("rb") as binary:
            self.assertEqual(binary.read(4), b"\0asm")

    def test_unicode_offsets(self):
        pattern = re2.compile(r"(?P<word>\p{L}+)-(\d+)")
        match = pattern.search("🌐café-42!", 1, 8)
        self.assertEqual(match.span(), (1, 8))
        self.assertEqual(match.groupdict(), {"word": "café"})
        self.assertEqual(match[2], "42")
        self.assertGreater(pattern.programsize, 0)

    def test_empty_matches(self):
        self.assertEqual(
            [m.span() for m in re2.finditer("", "🍵é")], [(0, 0), (1, 1), (2, 2)]
        )

    def test_binary(self):
        options = re2.Options()
        options.encoding = re2.Options.Encoding.LATIN1
        self.assertEqual(re2.findall(b".", b"\xff\x00", options), [b"\xff", b"\x00"])

    def test_options(self):
        options = re2.Options()
        options.case_sensitive = False
        options.longest_match = True
        self.assertEqual(re2.match("a|abc", "ABC", options)[0], "ABC")

    def test_replace(self):
        self.assertEqual(re2.subn(r"(\w+)=(\d+)", r"\2:\1", "a=1 b=2"), ("1:a 2:b", 2))

    def test_set_and_filter(self):
        for engine in (re2.Set.SearchSet(), re2.Filter()):
            engine.Add(r"red\d+")
            engine.Add("blue")
            engine.Compile()
            self.assertCountEqual(engine.Match("red12 and blue"), [0, 1])
            self.assertIsNone(engine.Match("green"))

    def test_re2_errors(self):
        options = re2.Options()
        options.log_errors = False
        for pattern in ("(", "(?=a)", r"(.)\1"):
            with self.assertRaises(re2.error):
                re2.compile(pattern, options)
        # Exercise a C++ exception translated into Python by pybind11.
        with self.assertRaises(re2.error):
            re2.Filter().Match("before Compile")
        self.assertIsNotNone(re2.fullmatch("a+", "aa"))

    def test_long_nonmatch(self):
        self.assertIsNone(re2.fullmatch("(a+)+", "a" * 100_000 + "!"))

// Run the wheel and upstream tests in one clean Pyodide interpreter.
import { readFile } from "node:fs/promises";
import { basename } from "node:path";
import { loadPyodide } from "pyodide";

async function main() {
  const wheel = process.argv[2];
  if (process.argv.length !== 3 || !wheel?.endsWith(".whl")) {
    throw new Error("Pass exactly one wheel to node tests/verify.mjs");
  }

  const py = await loadPyodide();
  console.log("Pyodide", py.version, "on", process.version);
  await py.loadPackage("micropip");
  const path = "/tmp/" + basename(wheel);
  py.FS.writeFile(path, await readFile(wheel));
  py.globals.set("wheel_uri", "emfs:" + path);
  py.FS.writeFile("test_wheel.py", await readFile("tests/test_wheel.py"));
  py.FS.writeFile("re2_test.py", await readFile("build/re2_test.py"));

  await py.runPythonAsync(`
import micropip
import sys
import unittest
from importlib.metadata import version

await micropip.install(wheel_uri)
import re2
from re2 import _re2
print("Python", sys.version.split()[0], "re2-pyodide", version("re2-pyodide"), _re2.__file__)

def check(module):
    tests = unittest.defaultTestLoader.loadTestsFromModule(module)
    result = unittest.TextTestRunner(stream=sys.stdout).run(tests)
    if not result.wasSuccessful() or not result.testsRun:
        raise AssertionError(f"{module.__name__} did not pass")

import test_wheel
check(test_wheel)

# Only the upstream test suite needs absl-py.
await micropip.install("absl-py==2.5.1")
import re2_test
check(re2_test)
`);
}

main().catch(error => {
  console.error(error.stack ?? error);
  process.exitCode = 1;
});

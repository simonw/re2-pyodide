"""Build the Pyodide side module and package only it and the upstream Python API."""

import os
import subprocess
from pathlib import Path

from hatchling.builders.hooks.plugin.interface import BuildHookInterface


class PyodideWheel(BuildHookInterface):
    def initialize(self, version, build_data):
        root = Path(self.root)
        build = root / "build"
        jobs = os.environ.get(
            "CMAKE_BUILD_PARALLEL_LEVEL", str(min(os.cpu_count() or 2, 8))
        )
        subprocess.run(
            ["emcmake", "cmake", "-S", root, "-B", build, "-DCMAKE_BUILD_TYPE=Release"],
            check=True,
        )
        subprocess.run(
            ["cmake", "--build", build, "--parallel", jobs, "--target", "_re2"],
            check=True,
        )
        build_data["pure_python"] = False
        build_data["tag"] = "cp314-cp314-pyemscripten_2026_0_wasm32"
        extension = "_re2.cpython-314-wasm32-emscripten.so"
        build_data["force_include"] = {
            str(build / extension): f"re2/{extension}",
            str(build / "__init__.py"): "re2/__init__.py",
        }

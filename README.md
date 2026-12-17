# re2-pyodide

[Google RE2](https://github.com/google/re2) and the [google-re2](https://pypi.org/project/google-re2/) Python bindings compiled to WebAssembly for [Pyodide](https://pyodide.org/). The wheel bundles RE2 and Abseil and uses the original Python API.

## Install in Pyodide

With `micropip` loaded in Pyodide, install the distribution as `re2-pyodide` and import it as `re2`.

```python
import micropip

await micropip.install("re2-pyodide")

import re2

match = re2.search(r"(?P<name>\p{L}+)-(\d+)", "🌐café-42")
assert match.group("name") == "café"
assert match.span() == (1, 8)
```

To try an unpublished build, download the `wheel` artifact from a [successful workflow run](https://github.com/simonw/re2-pyodide/actions/workflows/publish.yml), unzip it, and serve the `.whl` file from your app. Pass its full URL to `micropip.install()` in place of the package name.

This release targets Python 3.14 with the `pyemscripten_2026_0_wasm32` platform tag and is tested on Pyodide 314.0.8. For native Python use `google-re2`. Both distributions provide the same `re2` module. If your project supports both runtimes, select the distribution using [environment markers](https://packaging.python.org/en/latest/specifications/dependency-specifiers/#environment-markers).

```toml
dependencies = [
    "google-re2; sys_platform != 'emscripten'",
    "re2-pyodide; sys_platform == 'emscripten'",
]
```

RE2 supports [its own regular expression syntax](https://github.com/google/re2/wiki/Syntax). For example, lookaround and backreferences in patterns raise `re2.error`.

## Build and test

Use [uv](https://docs.astral.sh/uv/), CMake 3.24 or newer, Make, Node.js 24 and [Emscripten](https://emscripten.org/docs/getting_started/downloads.html) 5.0.3. To set up the compiler on macOS or Linux, run these commands in the repository.

```sh
git clone --depth 1 --branch 5.0.3 https://github.com/emscripten-core/emsdk.git .emsdk
uv run --no-project --python 3.14 .emsdk/emsdk.py install 5.0.3
uv run --no-project --python 3.14 .emsdk/emsdk.py activate 5.0.3
source .emsdk/emsdk_env.sh
```

With the compiler active, build the wheel and run the tests.

```sh
uv build --wheel --python 3.14
npm ci --ignore-scripts
npm test
```

CMake downloads the pinned RE2 source, Python bindings, Abseil, pybind11 and Pyodide headers and verifies their SHA-256 hashes. It links the native code into one WebAssembly side module. Hatchling packages that module with the upstream `re2/__init__.py` and [license notices](https://github.com/simonw/re2-pyodide/tree/main/licenses). The wheel is in `dist/`.

The tests use Node.js to start a fresh Pyodide runtime, install the wheel with `micropip`, and run both the WebAssembly checks and Google's upstream Python tests. Some upstream cases intentionally log invalid regular expressions. To choose among multiple local builds, run `node tests/verify.mjs` with the path to a single wheel.

## Publish a release

The [GitHub Actions workflow](https://github.com/simonw/re2-pyodide/blob/main/.github/workflows/publish.yml) builds and tests on branch pushes, pull requests, manual runs and published releases. Only a published GitHub release that is not marked as a prerelease can upload to PyPI. The publishing job downloads the tested wheel and uses [Trusted Publishing](https://docs.pypi.org/trusted-publishers/) without a stored API token.

Before the first release, configure a [pending PyPI publisher](https://pypi.org/manage/account/publishing/) with these values. You can set up the `pypi` environment in the repository settings in advance if you want GitHub to require a reviewer before publishing.

| Field | Value |
| --- | --- |
| PyPI project name | `re2-pyodide` |
| Owner | `simonw` |
| Repository name | `re2-pyodide` |
| Workflow filename | `publish.yml` |
| Environment name | `pypi` |

For each release, set `version` in `pyproject.toml` to the upstream `google-re2` version. Use a `.postN` suffix for packaging updates to the same upstream version. When updating RE2, update the matching C++ and Python source URLs and hashes in `CMakeLists.txt` and check the bundled license files. Publish a GitHub release with a tag matching the wheel version, optionally prefixed with `v`, such as `v1.1.20261208`.

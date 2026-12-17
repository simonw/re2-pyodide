cmake_minimum_required(VERSION 3.24)
project(re2_pyodide LANGUAGES C CXX)
include(FetchContent)

if(NOT EMSCRIPTEN OR NOT EMSCRIPTEN_VERSION VERSION_EQUAL "5.0.3")
  message(FATAL_ERROR "Use Emscripten 5.0.3 for PyEmscripten 2026.0 (found ${CMAKE_SYSTEM_NAME} ${EMSCRIPTEN_VERSION})")
endif()

# Match the ABI of the CPython interpreter in Pyodide 314.
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)
set(BUILD_SHARED_LIBS OFF)
set(BUILD_TESTING OFF)
set(RE2_INSTALL OFF)
set(ABSL_PROPAGATE_CXX_STD ON)
set(PYBIND11_NOPYTHON ON)
add_compile_options(-O2 -fwasm-exceptions -sSUPPORT_LONGJMP=wasm -fvisibility=hidden)
# Keep the local checkout path out of C++ diagnostics embedded in the wheel.
add_compile_options("-ffile-prefix-map=${CMAKE_CURRENT_SOURCE_DIR}=.")

FetchContent_Declare(abseil
  URL https://codeload.github.com/abseil/abseil-cpp/tar.gz/refs/tags/20250814.1
  URL_HASH SHA256=1692f77d1739bacf3f94337188b78583cf09bab7e420d2dc6c5605a4f86785a1)
FetchContent_Declare(re2
  URL https://codeload.github.com/google/re2/tar.gz/refs/tags/2026-12-08
  URL_HASH SHA256=d1f900f69d85bf46f5c3245b447d19f1830cc0d965bc8a5554545489d5244e0e)
FetchContent_Declare(bindings
  URL https://files.pythonhosted.org/packages/60/17/6f4b92aa26860a5e9594addcd3511e9f58edde60a6c541c8064c8bbd420f/google_re2-1.1.20261208.tar.gz
  URL_HASH SHA256=5698d1fd7936d13267d16234db874856c8b8ee85764b9537cfc7d4c09ef82951)
FetchContent_Declare(pybind11
  URL https://codeload.github.com/pybind/pybind11/tar.gz/refs/tags/v3.0.2
  URL_HASH SHA256=2f20a0af0b921815e0e169ea7fec63909869323581b89d7de1553468553f6a2d)
FetchContent_Declare(xbuildenv
  URL https://github.com/pyodide/pyodide/releases/download/314.0.8/xbuildenv-314.0.8.tar.gz
  URL_HASH SHA256=ba3ca1187b13dbb5d1210aa8c0ce10720ace512d64b174ef6432ce12983f9c37)
FetchContent_MakeAvailable(abseil re2 bindings pybind11 xbuildenv)

# Abseil's config.h uses the old spellings of the Emscripten version macros.
target_compile_options(absl_config INTERFACE -Wno-deprecated-pragma)
# Avoid Abseil's JavaScript stack tracing code in a dynamically loaded module.
target_compile_definitions(absl_stacktrace PRIVATE STANDALONE_WASM)
target_compile_definitions(absl_symbolize PRIVATE STANDALONE_WASM)

# An executable target gives the link step explicit control of the side module.
add_executable(_re2 "${bindings_SOURCE_DIR}/_re2.cc")
target_include_directories(_re2 PRIVATE
  "${xbuildenv_SOURCE_DIR}/pyodide-root/cpython/installs/python-3.14.2/include/python3.14")
target_link_libraries(_re2 PRIVATE re2::re2 pybind11::headers)
target_link_options(_re2 PRIVATE -O2 -fwasm-exceptions -sSUPPORT_LONGJMP=wasm
  -sSIDE_MODULE=2 -sEXPORTED_FUNCTIONS=_PyInit__re2)
set_target_properties(_re2 PROPERTIES SUFFIX ".cpython-314-wasm32-emscripten.so")
configure_file("${bindings_SOURCE_DIR}/re2/__init__.py" __init__.py COPYONLY)
configure_file("${re2_SOURCE_DIR}/python/re2_test.py" re2_test.py COPYONLY)

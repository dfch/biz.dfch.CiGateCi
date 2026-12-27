# C++ gate pack (deferred)

Deferred (decision D5): no current repo has C++ CI. This pack is a note, not an
implementation. When a C++ repo first needs the standard, build the pack from
the BydCanProtocol toolchain.

## Reference toolchain (BydCanProtocol)

BydCanProtocol is CMake + PlatformIO (ESP32 targets) with a `.clangd`. The
gates it would carry:

| Tool | Role |
|---|---|
| clang-format | format (`--dry-run` / a verify mode) |
| clang-tidy | static analysis |
| CMake + CTest | build and test |
| cppcheck | (optional) static analysis |

## Adoption

When needed: pin clang-format / clang-tidy / CTest, copy the recipe shape from
the python or dotnet pack (a gate is a recipe that exits 0 or non-zero and
prints a diagnostic), and record the pins in `tools/versions.env`.

## Reference

Decision D5; BydCanProtocol (CMake/PlatformIO, `.clangd`).

"""Project structure detection for qnx-doctor.

Identifies how a project is built for QNX 8.0 and which QNX markers it
carries, using only the file tree and file contents (no execution):

* recursive Makefile (QNX SDP style: common.mk, QNX_HOST/QNX_TARGET,
  qcc -Vgcc_nto<platform>, PLATFORM, .pinfo/.use via usemsg)
* CMake (CMAKE_SYSTEM_NAME QNX, QNX_TARGET env, qnx toolchain file)
* Momentics IDE project (.project / .cproject)
* mkifs buildfiles (*.bld / *.build)
* qnx/build/ staging Makefile, qnx/shiplist/, dependencies.yml
* target CPUs (x86_64, aarch64le)
"""

from __future__ import annotations

import os
import re

from .qnx_api import QNX_PLATFORMS

MAKEFILE_NAMES = {"Makefile", "makefile", "GNUmakefile"}


class ProjectInfo:
    def __init__(self, root: str):
        self.root = root
        self.files: list = []          # relative paths of all files
        self.build_system: str = "unknown"   # make | cmake | momentics | none
        self.markers: list = []        # [(marker, detail)]
        self.platforms: list = []      # e.g. ["x86_64", "aarch64le"]
        self.buildfiles: list = []     # relative paths of *.bld / *.build
        self.makefiles: list = []
        self.cmake_files: list = []
        self.c_sources: list = []
        self.qnx_env_refs: list = []   # [(var, file, line)]
        self.uses_qcc = False
        self.uses_plain_gcc_for_qnx = False
        self._walk()
        self._analyze()

    def _walk(self) -> None:
        skip_dirs = {".git", ".svn", "__pycache__", "node_modules", ".venv", "venv", "build", "install"}
        for dirpath, dirnames, filenames in os.walk(self.root):
            dirnames[:] = [d for d in dirnames if d not in skip_dirs]
            for name in filenames:
                full = os.path.join(dirpath, name)
                rel = os.path.relpath(full, self.root)
                self.files.append(rel)
                base, ext = os.path.splitext(name)
                if name in MAKEFILE_NAMES or name.endswith(".mk"):
                    self.makefiles.append(rel)
                if name == "CMakeLists.txt" or name.endswith(".cmake"):
                    self.cmake_files.append(rel)
                if ext.lower() in (".c", ".h", ".cc", ".cpp", ".cxx", ".hh", ".hpp"):
                    self.c_sources.append(rel)
                if ext.lower() in (".bld", ".build"):
                    self.buildfiles.append(rel)

    def _analyze(self) -> None:
        # Build system.
        if self.cmake_files:
            self.build_system = "cmake"
        elif self.makefiles:
            self.build_system = "make"
        if os.path.exists(os.path.join(self.root, ".project")) or os.path.exists(
            os.path.join(self.root, ".cproject")
        ):
            self.build_system = "momentics" if self.build_system == "unknown" else self.build_system + "+momentics"

        # Markers from file names.
        for rel in self.files:
            name = os.path.basename(rel)
            if name == "common.mk":
                self.markers.append((name, "QNX recursive Makefile include"))
            elif name == "dependencies.yml":
                self.markers.append((name, "QNX build dependencies file (qnx/build/)"))
            elif name.endswith(".pinfo"):
                self.markers.append((name, "QNX usage-message (.pinfo) metadata"))
            elif name.endswith(".use"):
                self.markers.append((name, "QNX usage-message (.use) file"))
            if rel.startswith("qnx/build/") and name == "Makefile":
                self.markers.append(("qnx/build/Makefile", "QNX staging build (qnx/build/)"))
            if "qnx/shiplist/" in rel and rel.endswith(".xml"):
                self.markers.append((rel, "QNX shiplist (qnx/shiplist/)"))

        # Content markers in Makefiles / CMake files.
        for rel in self.makefiles + self.cmake_files:
            full = os.path.join(self.root, rel)
            try:
                with open(full, "r", encoding="utf-8", errors="replace") as handle:
                    text = handle.read()
            except OSError:
                continue
            for var in ("QNX_HOST", "QNX_TARGET", "QNX_CONFIGURATION"):
                for match in re.finditer(r"\b" + var + r"\b", text):
                    line = text.count("\n", 0, match.start()) + 1
                    self.qnx_env_refs.append((var, rel, line))
            if "qcc" in text:
                self.uses_qcc = True
                for plat in QNX_PLATFORMS:
                    if f"nto{plat}" in text or f"gcc_nto{plat}" in text:
                        if plat not in self.platforms:
                            self.platforms.append(plat)
            if re.search(r"^\s*CC\s*=\s*gcc\b", text, re.MULTILINE) and "BUILD_QNX" in text:
                self.uses_plain_gcc_for_qnx = True
            for plat in QNX_PLATFORMS:
                if plat in text and plat not in self.platforms:
                    self.platforms.append(plat)
            if "CMAKE_SYSTEM_NAME" in text and "QNX" in text:
                self.markers.append((rel, "CMake targets QNX (CMAKE_SYSTEM_NAME QNX)"))
            if "QNX_TOOLCHAIN" in text or "qnx-toolchain" in text:
                self.markers.append((rel, "References a QNX CMake toolchain file"))

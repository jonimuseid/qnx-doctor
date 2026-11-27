# qnx-doctor rule catalog

Every rule links to the primary source it is based on: the QNX 8.0
public documentation, or the hackathon rules.

| Rule | Severity | Title | Source |
|------|----------|-------|--------|
| API001 | warning | Linux-only API used (not available on QNX) | [QNX 8.0 docs](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/) |

**API001** — This function does not exist on QNX Neutrino. Use the suggested QNX alternative.

| API002 | info | Review-worthy call (fork/system/popen) | [QNX 8.0 docs](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/s/spawn.html) |

**API002** — This call exists on QNX but is discouraged in real-time code; prefer spawn()/posix_spawn() and avoid shells in drivers and resource managers.

| API003 | warning | MsgReceive without MsgReply in the same function | [QNX 8.0 docs](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/m/msgreceive.html) |

**API003** — A server that receives a message and never replies leaves the client REPLY-blocked forever. Every MsgReceive path needs a matching MsgReply/MsgError (unless the dispatch library handles replies).

| API004 | warning | Unregistered sigevent (QNX 7.1+ secure events) | [QNX 8.0 docs](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/m/msgregisterevent.html) |

**API004** — QNX 7.1 and later only allow registered events by default. Register the event with MsgRegisterEvent() before use.

| API005 | warning | Privileged call without a matching procmgr ability | [QNX 8.0 docs](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/p/procmgr_ability.html) |

**API005** — This call needs a process-manager ability (procmgr_ability) or it fails at runtime. Grant the ability explicitly.

| API006 | info | QNX-specific API used | [QNX 8.0 docs](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/) |

**API006** — Informational inventory entry: this QNX API is used here.

| BLD001 | error | Unbalanced braces in buildfile | [QNX 8.0 docs](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html) |

**BLD001** — Inline { ... } blocks must balance.

| BLD002 | error | No .bootstrap section in buildfile | [QNX 8.0 docs](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html) |

**BLD002** — A bootable image needs [virtual=<cpu>,...] .bootstrap = { startup-*, procnto, ... }.

| BLD003 | error | No procnto in .bootstrap section | [QNX 8.0 docs](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html) |

**BLD003** — The .bootstrap section must include procnto (the kernel).

| BLD004 | error | No startup-* in .bootstrap section | [QNX 8.0 docs](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html) |

**BLD004** — The .bootstrap section must include a startup-* program.

| BLD005 | error | Backslash line continuation in buildfile | [QNX 8.0 docs](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html) |

**BLD005** — mkifs does not allow '\' to break long lines.

| BLD006 | warning | Comment '#' without a preceding space | [QNX 8.0 docs](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html) |

**BLD006** — mkifs requires a space between a command and '#'.

| BLD007 | warning | Unknown buildfile attribute | [QNX 8.0 docs](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html) |

**BLD007** — mkifs silently ignores unknown attributes — usually a typo.

| BLD008 | error | Two attribute groups on one line | [QNX 8.0 docs](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html) |

**BLD008** — Only one [...] group is allowed per line.

| BLD009 | warning | [type=link] without target=source | [QNX 8.0 docs](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html) |

**BLD009** — A link entry needs the form [type=link] /target=/source.

| BLD010 | info | .script without 'reopen' | [QNX 8.0 docs](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html) |

**BLD010** — The startup script usually reopens the console.

| BLD011 | warning | Buildfile lists a file that is not in the project | [QNX 8.0 docs](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html) |

**BLD011** — The file is neither in the project tree nor a stock QNX system binary.

| PRJ001 | error | No QNX build markers found | [Hackathon rules](https://qnx.devpost.com/rules) |

**PRJ001** — No Makefile/CMake/Momentics file references QNX_HOST, QNX_TARGET, qcc, or any QNX-specific file. The project does not show how it builds for QNX 8.0.

| PRJ002 | warning | QNX target uses plain gcc instead of qcc | [QNX 8.0 docs](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/q/qcc.html) |

**PRJ002** — A Makefile sets CC=gcc for a QNX build. QNX cross-compiles use qcc -Vgcc_nto<platform> (e.g. qcc -Vgcc_ntoaarch64le).

| PRJ003 | info | No .pinfo / .use usage metadata | [QNX 8.0 docs](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/u/usemsg.html) |

**PRJ003** — QNX binaries usually ship a .pinfo/.use file so `use` can show usage text (usemsg). Add one with the usemsg tool.

| PRJ004 | warning | No target CPU declared | [Hackathon rules](https://qnx.devpost.com/rules) |

**PRJ004** — No x86_64 or aarch64le target was found in the build files. Declare PLATFORM (Makefile) or CMAKE_SYSTEM_PROCESSOR (CMake).

| PRJ005 | info | No mkifs buildfile found | [QNX 8.0 docs](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html) |

**PRJ005** — No .bld buildfile was found. A buildfile is needed to build a bootable QNX image with mkifs (optional for host tools).

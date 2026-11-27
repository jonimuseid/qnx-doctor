"""Rule catalog for qnx-doctor.

Each rule has a stable ID, a severity, a title, and a link to the primary
source it is based on (QNX 8.0 public documentation or the official
hackathon rules). Severity: error (must fix), warning (should fix),
info (worth knowing).
"""

RULES = {
    # -- project structure -------------------------------------------------
    "PRJ001": ("error", "No QNX build markers found",
               "No Makefile/CMake/Momentics file references QNX_HOST, "
               "QNX_TARGET, qcc, or any QNX-specific file. The project "
               "does not show how it builds for QNX 8.0.",
               "https://qnx.devpost.com/rules"),
    "PRJ002": ("warning", "QNX target uses plain gcc instead of qcc",
               "A Makefile sets CC=gcc for a QNX build. QNX cross-compiles "
               "use qcc -Vgcc_nto<platform> (e.g. qcc -Vgcc_ntoaarch64le).",
               "https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/q/qcc.html"),
    "PRJ003": ("info", "No .pinfo / .use usage metadata",
               "QNX binaries usually ship a .pinfo/.use file so `use` can "
               "show usage text (usemsg). Add one with the usemsg tool.",
               "https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/u/usemsg.html"),
    "PRJ004": ("warning", "No target CPU declared",
               "No x86_64 or aarch64le target was found in the build files. "
               "Declare PLATFORM (Makefile) or CMAKE_SYSTEM_PROCESSOR (CMake).",
               "https://qnx.devpost.com/rules"),
    "PRJ005": ("info", "No mkifs buildfile found",
               "No .bld buildfile was found. A buildfile is needed to build "
               "a bootable QNX image with mkifs (optional for host tools).",
               "https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html"),
    # -- API inventory / portability ---------------------------------------
    "API001": ("warning", "Linux-only API used (not available on QNX)",
               "This function does not exist on QNX Neutrino. Use the "
               "suggested QNX alternative.",
               "https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/"),
    "API002": ("info", "Review-worthy call (fork/system/popen)",
               "This call exists on QNX but is discouraged in real-time "
               "code; prefer spawn()/posix_spawn() and avoid shells in "
               "drivers and resource managers.",
               "https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/s/spawn.html"),
    "API003": ("warning", "MsgReceive without MsgReply in the same function",
               "A server that receives a message and never replies leaves "
               "the client REPLY-blocked forever. Every MsgReceive path "
               "needs a matching MsgReply/MsgError (unless the dispatch "
               "library handles replies).",
               "https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/m/msgreceive.html"),
    "API004": ("warning", "Unregistered sigevent (QNX 7.1+ secure events)",
               "QNX 7.1 and later only allow registered events by default. "
               "Register the event with MsgRegisterEvent() before use.",
               "https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/m/msgregisterevent.html"),
    "API005": ("warning", "Privileged call without a matching procmgr ability",
               "This call needs a process-manager ability (procmgr_ability) "
               "or it fails at runtime. Grant the ability explicitly.",
               "https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/p/procmgr_ability.html"),
    "API006": ("info", "QNX-specific API used",
               "Informational inventory entry: this QNX API is used here.",
               "https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/"),
    # -- buildfile ----------------------------------------------------------
    "BLD001": ("error", "Unbalanced braces in buildfile",
               "Inline { ... } blocks must balance.",
               "https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html"),
    "BLD002": ("error", "No .bootstrap section in buildfile",
               "A bootable image needs [virtual=<cpu>,...] .bootstrap = "
               "{ startup-*, procnto, ... }.",
               "https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html"),
    "BLD003": ("error", "No procnto in .bootstrap section",
               "The .bootstrap section must include procnto (the kernel).",
               "https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html"),
    "BLD004": ("error", "No startup-* in .bootstrap section",
               "The .bootstrap section must include a startup-* program.",
               "https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html"),
    "BLD005": ("error", "Backslash line continuation in buildfile",
               "mkifs does not allow '\\' to break long lines.",
               "https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html"),
    "BLD006": ("warning", "Comment '#' without a preceding space",
               "mkifs requires a space between a command and '#'.",
               "https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html"),
    "BLD007": ("warning", "Unknown buildfile attribute",
               "mkifs silently ignores unknown attributes — usually a typo.",
               "https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html"),
    "BLD008": ("error", "Two attribute groups on one line",
               "Only one [...] group is allowed per line.",
               "https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html"),
    "BLD009": ("warning", "[type=link] without target=source",
               "A link entry needs the form [type=link] /target=/source.",
               "https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html"),
    "BLD010": ("info", ".script without 'reopen'",
               "The startup script usually reopens the console.",
               "https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html"),
    "BLD011": ("warning", "Buildfile lists a file that is not in the project",
               "The file is neither in the project tree nor a stock QNX "
               "system binary.",
               "https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkifs.html"),
}

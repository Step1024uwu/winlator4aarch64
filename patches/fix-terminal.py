from pathlib import Path

path = Path("app/src/main/java/com/winlator/TerminalActivity.java")
source = path.read_text(encoding="utf-8")

source = source.replace(
    "        setSupportActionBar(toolbar);\n\n        terminalView = new TerminalView(this, null);",
    "        terminalView = new TerminalView(this, null);",
    1
)
source = source.replace(
    "        setContentView(layout);\n        startRootFSShell();",
    "        setContentView(layout);\n        setSupportActionBar(toolbar);\n        startRootFSShell();",
    1
)

source = source.replace(
    "if [ -x \\\"$ROOT/bin/bash\\\" ]; then LINUX_SHELL=/bin/bash; " +
    "elif [ -x \\\"$ROOT/usr/bin/bash\\\" ]; then LINUX_SHELL=/usr/bin/bash; " +
    "elif [ -x \\\"$ROOT/bin/sh\\\" ]; then LINUX_SHELL=/bin/sh; " +
    "elif [ -x \\\"$ROOT/usr/bin/sh\\\" ]; then LINUX_SHELL=/usr/bin/sh; " +
    "else echo 'No bash or sh found in the Winlator RootFS.'; exit 127; fi\\n" +
    "export HOME=/root\\n",
    "if [ -x \\\"$ROOT/bin/bash\\\" ]; then LINUX_SHELL=/bin/bash; LINUX_ARGS=-l; " +
    "elif [ -x \\\"$ROOT/usr/bin/bash\\\" ]; then LINUX_SHELL=/usr/bin/bash; LINUX_ARGS=-l; " +
    "elif [ -x \\\"$ROOT/bin/sh\\\" ]; then LINUX_SHELL=/bin/sh; LINUX_ARGS=-i; " +
    "elif [ -x \\\"$ROOT/usr/bin/sh\\\" ]; then LINUX_SHELL=/usr/bin/sh; LINUX_ARGS=-i; " +
    "else echo 'No bash or sh found in the Winlator RootFS.'; exit 127; fi\\n" +
    "export HOME=/root\\n",
    1
)
source = source.replace(
    "chroot \\\"$ROOT\\\" \\\"$LINUX_SHELL\\\" -l;",
    "chroot \\\"$ROOT\\\" \\\"$LINUX_SHELL\\\" $LINUX_ARGS;",
)
source = source.replace(
    "toybox chroot \\\"$ROOT\\\" \\\"$LINUX_SHELL\\\" -l;",
    "toybox chroot \\\"$ROOT\\\" \\\"$LINUX_SHELL\\\" $LINUX_ARGS;",
)
source = source.replace(
    "busybox chroot \\\"$ROOT\\\" \\\"$LINUX_SHELL\\\" -l;",
    "busybox chroot \\\"$ROOT\\\" \\\"$LINUX_SHELL\\\" $LINUX_ARGS;",
)
source = source.replace(
    "/data/adb/magisk/busybox chroot \\\"$ROOT\\\" \\\"$LINUX_SHELL\\\" -l;",
    "/data/adb/magisk/busybox chroot \\\"$ROOT\\\" \\\"$LINUX_SHELL\\\" $LINUX_ARGS;",
)
source = source.replace(
    "        @Override public void setTerminalShellPid(@NonNull TerminalSession session, int pid) { }\n",
    "",
    1
)
source = source.replace(
    "        @Override public boolean hasLogLevelDebug() { return false; }\n",
    "",
    1
)
source = source.replace(
    "        @Override public boolean hasLogLevelVerbose() { return false; }\n",
    "",
    1
)

source = source.replace(
    """    @Override
    protected void onDestroy() {
        if (terminalSession != null && terminalSession.isRunning()) {
            terminalSession.write(new byte[] {4}, 0, 1);
            TerminalSession session = terminalSession;
            new Handler().postDelayed(() -> {
                if (session.isRunning()) session.finishIfRunning();
            }, 300);
        }
        super.onDestroy();
    }
""",
    """    @Override
    protected void onDestroy() {
        if (terminalSession != null && terminalSession.getPid() > 0) {
            terminalSession.write(new byte[] {4}, 0, 1);
        }
        super.onDestroy();
    }
""",
    1
)

proguard = Path("app/proguard-rules.pro")
rules = proguard.read_text(encoding="utf-8")
jni_rule = "\\n-keep class com.termux.terminal.JNI { *; }\\n"
if "com.termux.terminal.JNI" not in rules:
    proguard.write_text(rules.rstrip() + jni_rule, encoding="utf-8")

source = source.replace(
    "        terminalView.setTerminalViewClient(new ViewClient());",
    "        terminalView.setTerminalViewClient(new ViewClient());\\n        terminalView.setTextSize(14);",
    1
)

path.write_text(source, encoding="utf-8")

print("Terminal activity adjustments applied.")

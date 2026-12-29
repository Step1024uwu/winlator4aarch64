#!/usr/bin/env python3
from pathlib import Path

def replace_once(path: str, old: str, new: str) -> None:
    file = Path(path)
    text = file.read_text(encoding="utf-8")
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected one occurrence, found {count} for {old!r}")
    file.write_text(text.replace(old, new, 1), encoding="utf-8")

def write_new(path: str, content: str) -> None:
    file = Path(path)
    if file.exists():
        raise SystemExit(f"Refusing to overwrite existing file: {path}")
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(content, encoding="utf-8")

# Use a distinct package id so Rootlator can coexist with the original Winlator.
properties_file = Path("gradle.properties")
properties = properties_file.read_text(encoding="utf-8").splitlines()
required_properties = {
    "minSdkVersion": "24",
    "targetSdkVersion": "28",
    "ndkVersion": "24.0.8215888",
    "compileSdkVersion": "34",
}
for key, value in required_properties.items():
    matching_lines = [i for i, line in enumerate(properties) if line.startswith(key + "=")]
    if matching_lines:
        properties[matching_lines[-1]] = key + "=" + value
    else:
        properties.append(key + "=" + value)
properties_file.write_text("\\n".join(properties) + "\\n", encoding="utf-8")

settings_file = Path("settings.gradle")
settings = settings_file.read_text(encoding="utf-8")
if ":terminal-emulator" not in settings:
    settings_file.write_text(
        "include ':app', ':terminal-emulator', ':terminal-view'\\n" +
        "project(':terminal-emulator').projectDir = new File(settingsDir, '../termux-app/terminal-emulator')\\n" +
        "project(':terminal-view').projectDir = new File(settingsDir, '../termux-app/terminal-view')\\n",
        encoding="utf-8"
    )

replace_once(
    "app/build.gradle",
    """        applicationId 'com.winlator'
""",
    """        applicationId 'com.rootlator'
"""
)
replace_once(
    "app/build.gradle",
    """        versionCode 27
        versionName "11.0"
""",
    """        versionCode 28
        versionName "11.1-terminal"
"""
)
replace_once(
    "app/build.gradle",
    """    implementation 'org.apache.commons:commons-compress:1.20'
""",
    """    implementation 'org.apache.commons:commons-compress:1.20'
    implementation project(':terminal-view')
"""
)

replace_once(
    "app/src/main/AndroidManifest.xml",
    """            android:authorities="com.winlator.FileProvider"
""",
    """            android:authorities="com.rootlator.FileProvider"
"""
)
replace_once(
    "app/src/main/AndroidManifest.xml",
    """        <activity android:name="com.winlator.XServerDisplayActivity"
""",
    """        <activity
            android:name="com.winlator.TerminalActivity"
            android:exported="false"
            android:theme="@style/AppThemeDark"
            android:configChanges="keyboard|keyboardHidden|orientation|screenSize|screenLayout|smallestScreenSize|density|navigation" />

        <activity android:name="com.winlator.XServerDisplayActivity"
"""
)

replace_once(
    "app/src/main/res/values/strings.xml",
    """    <string name="app_name">Winlator</string>
""",
    """    <string name="app_name">Rootlator</string>
"""
)
replace_once(
    "app/src/main/res/values/strings.xml",
    """    <string name="input_controls">Input Controls</string>
""",
    """    <string name="input_controls">Input Controls</string>
    <string name="linux_terminal">Linux Terminal</string>
"""
)

replace_once(
    "app/src/main/res/menu/main_menu.xml",
    """        <item android:icon="@drawable/icon_container" android:id="@+id/menu_item_containers" android:title="@string/containers" />
""",
    """        <item android:icon="@drawable/icon_container" android:id="@+id/menu_item_containers" android:title="@string/containers" />
        <item android:icon="@drawable/icon_terminal" android:id="@+id/menu_item_terminal" android:title="@string/linux_terminal" />
"""
)

replace_once(
    "app/src/main/java/com/winlator/MainActivity.java",
    """            case R.id.menu_item_input_controls:
""",
    """            case R.id.menu_item_terminal:
                drawerLayout.closeDrawer(GravityCompat.START);
                startActivity(new Intent(this, TerminalActivity.class));
                break;
            case R.id.menu_item_input_controls:
"""
)

replace_once(
    "app/src/main/java/com/winlator/core/FileUtils.java",
    """FileProvider.getUriForFile(activity, "com.winlator.FileProvider", file)""",
    """FileProvider.getUriForFile(activity, "com.rootlator.FileProvider", file)"""
)

write_new(
    "app/src/main/res/drawable/icon_terminal.xml",
    """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="24"
    android:viewportHeight="24">
    <path
        android:fillColor="@android:color/transparent"
        android:strokeColor="#FFFFFFFF"
        android:strokeWidth="1.8"
        android:strokeLineJoin="round"
        android:pathData="M3.5,4.5L20.5,4.5L20.5,19.5L3.5,19.5Z" />
    <path
        android:fillColor="@android:color/transparent"
        android:strokeColor="#FFFFFFFF"
        android:strokeWidth="1.8"
        android:strokeLineCap="square"
        android:strokeLineJoin="round"
        android:pathData="M7,9L10,12L7,15M12.5,15L17,15" />
</vector>
"""
)

write_new(
    "app/src/main/java/com/winlator/TerminalActivity.java",
    r'''package com.winlator;

import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.graphics.Color;
import android.os.Bundle;
import android.os.Handler;
import android.util.Log;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.view.inputmethod.InputMethodManager;
import android.widget.LinearLayout;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.appcompat.app.AppCompatActivity;
import androidx.appcompat.widget.Toolbar;

import com.termux.terminal.TerminalSession;
import com.termux.terminal.TerminalSessionClient;
import com.termux.view.TerminalView;
import com.termux.view.TerminalViewClient;
import com.winlator.core.AppUtils;
import com.winlator.xenvironment.RootFS;

import java.io.File;
import java.nio.charset.StandardCharsets;

public class TerminalActivity extends AppCompatActivity {
    private TerminalView terminalView;
    private TerminalSession terminalSession;

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        AppUtils.setActivityTheme(this);
        super.onCreate(savedInstanceState);
        getWindow().setSoftInputMode(
            WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE |
            WindowManager.LayoutParams.SOFT_INPUT_STATE_ALWAYS_HIDDEN
        );

        LinearLayout layout = new LinearLayout(this);
        layout.setOrientation(LinearLayout.VERTICAL);
        layout.setBackgroundColor(Color.BLACK);

        Toolbar toolbar = new Toolbar(this);
        toolbar.setTitle(R.string.linux_terminal);
        toolbar.setTitleTextColor(Color.WHITE);
        toolbar.setNavigationIcon(R.drawable.icon_action_bar_back);
        toolbar.setNavigationOnClickListener(v -> finish());
        layout.addView(toolbar, new LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT,
            ViewGroup.LayoutParams.WRAP_CONTENT
        ));
        setSupportActionBar(toolbar);

        terminalView = new TerminalView(this, null);
        terminalView.setBackgroundColor(Color.BLACK);
        terminalView.setFocusable(true);
        terminalView.setFocusableInTouchMode(true);
        terminalView.setTerminalViewClient(new ViewClient());
        layout.addView(terminalView, new LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, 0, 1.0f
        ));

        setContentView(layout);
        startRootFSShell();

        terminalView.post(() -> {
            terminalView.requestFocus();
            InputMethodManager imm = (InputMethodManager)getSystemService(Context.INPUT_METHOD_SERVICE);
            if (imm != null) imm.showSoftInput(terminalView, InputMethodManager.SHOW_IMPLICIT);
        });
    }

    private void startRootFSShell() {
        RootFS rootFS = RootFS.find(this);
        String rootPath = rootFS.getRootDir().getAbsolutePath();

        String rootCommand;
        if (rootFS.isValid()) {
            rootCommand = "exec su -c " + shellQuote(buildChrootScript(rootPath));
        } else {
            rootCommand = "echo 'RootFS is not installed yet. Return to Winlator and wait for system files installation.'; exec /system/bin/sh -i";
        }

        String[] args = new String[] {
            "/system/bin/sh",
            "-c",
            rootCommand
        };
        String[] env = new String[] {
            "HOME=/",
            "PATH=/system/bin:/system/xbin:/vendor/bin:/product/bin",
            "TERM=xterm-256color",
            "COLORTERM=truecolor",
            "LANG=C.UTF-8"
        };

        terminalSession = new TerminalSession(
            "/system/bin/sh",
            "/",
            args,
            env,
            2000,
            new SessionClient()
        );
        terminalView.attachSession(terminalSession);
    }

    private static String buildChrootScript(String rootPath) {
        return "ROOT=" + shellQuote(rootPath) + "\n" +
            "export PATH=/system/bin:/system/xbin:/vendor/bin:/product/bin\n" +
            "export TERM=xterm-256color COLORTERM=truecolor LANG=C.UTF-8\n" +
            "if [ ! -d \"$ROOT\" ]; then echo \"RootFS not found: $ROOT\"; exit 1; fi\n" +
            "mkdir -p \"$ROOT/root\" \"$ROOT/dev/pts\" \"$ROOT/dev/shm\" \"$ROOT/proc\" \"$ROOT/sys\" 2>/dev/null\n" +
            "mount -o bind /dev \"$ROOT/dev\" 2>/dev/null || true\n" +
            "mount -o bind /dev/pts \"$ROOT/dev/pts\" 2>/dev/null || true\n" +
            "mount -t proc proc \"$ROOT/proc\" 2>/dev/null || true\n" +
            "mount -o bind /sys \"$ROOT/sys\" 2>/dev/null || true\n" +
            "if [ -x \"$ROOT/bin/bash\" ]; then LINUX_SHELL=/bin/bash; " +
            "elif [ -x \"$ROOT/usr/bin/bash\" ]; then LINUX_SHELL=/usr/bin/bash; " +
            "elif [ -x \"$ROOT/bin/sh\" ]; then LINUX_SHELL=/bin/sh; " +
            "elif [ -x \"$ROOT/usr/bin/sh\" ]; then LINUX_SHELL=/usr/bin/sh; " +
            "else echo 'No bash or sh found in the Winlator RootFS.'; exit 127; fi\n" +
            "export HOME=/root\n" +
            "if command -v chroot >/dev/null 2>&1; then chroot \"$ROOT\" \"$LINUX_SHELL\" -l; " +
            "elif command -v toybox >/dev/null 2>&1 && toybox --list 2>/dev/null | grep -qx chroot; then " +
            "toybox chroot \"$ROOT\" \"$LINUX_SHELL\" -l; " +
            "elif command -v busybox >/dev/null 2>&1; then busybox chroot \"$ROOT\" \"$LINUX_SHELL\" -l; " +
            "elif [ -x /data/adb/magisk/busybox ]; then /data/adb/magisk/busybox chroot \"$ROOT\" \"$LINUX_SHELL\" -l; " +
            "else echo 'No chroot applet found. Check that Magisk is installed correctly.'; exit 127; fi\n" +
            "STATUS=$?\n" +
            "umount \"$ROOT/dev/pts\" 2>/dev/null || true\n" +
            "umount \"$ROOT/dev\" 2>/dev/null || true\n" +
            "umount \"$ROOT/proc\" 2>/dev/null || true\n" +
            "umount \"$ROOT/sys\" 2>/dev/null || true\n" +
            "exit \"$STATUS\"\n";
    }

    private static String shellQuote(String value) {
        return "'" + value.replace("'", "'\\''") + "'";
    }

    @Override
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

    private final class SessionClient implements TerminalSessionClient {
        @Override
        public void onTextChanged(@NonNull TerminalSession changedSession) {
            runOnUiThread(() -> {
                if (terminalView != null) terminalView.onScreenUpdated();
            });
        }

        @Override
        public void onTitleChanged(@NonNull TerminalSession changedSession) {
            runOnUiThread(() -> {
                String title = changedSession.getTitle();
                if (title != null && !title.isEmpty()) setTitle(title);
            });
        }

        @Override
        public void onSessionFinished(@NonNull TerminalSession finishedSession) {
            runOnUiThread(() -> {
                if (terminalView != null) terminalView.onScreenUpdated();
            });
        }

        @Override
        public void onCopyTextToClipboard(@NonNull TerminalSession session, String text) {
            ClipboardManager clipboard = (ClipboardManager)getSystemService(CLIPBOARD_SERVICE);
            if (clipboard != null) clipboard.setPrimaryClip(ClipData.newPlainText("terminal", text));
        }

        @Override
        public void onPasteTextFromClipboard(@Nullable TerminalSession session) {
            if (session == null) return;
            ClipboardManager clipboard = (ClipboardManager)getSystemService(CLIPBOARD_SERVICE);
            if (clipboard == null || !clipboard.hasPrimaryClip()) return;
            ClipData clip = clipboard.getPrimaryClip();
            if (clip == null || clip.getItemCount() == 0) return;
            CharSequence text = clip.getItemAt(0).coerceToText(TerminalActivity.this);
            if (text != null) {
                byte[] bytes = text.toString().getBytes(StandardCharsets.UTF_8);
                session.write(bytes, 0, bytes.length);
            }
        }

        @Override public void onBell(@NonNull TerminalSession session) { }
        @Override public void onColorsChanged(@NonNull TerminalSession changedSession) {
            runOnUiThread(() -> {
                if (terminalView != null) terminalView.invalidate();
            });
        }
        @Override public void onTerminalCursorStateChange(boolean state) { }
        @Override public void setTerminalShellPid(@NonNull TerminalSession session, int pid) { }
        @Override public Integer getTerminalCursorStyle() { return null; }

        @Override public void logError(String tag, String message) { Log.e(tag, message); }
        @Override public void logWarn(String tag, String message) { Log.w(tag, message); }
        @Override public void logInfo(String tag, String message) { Log.i(tag, message); }
        @Override public void logDebug(String tag, String message) { Log.d(tag, message); }
        @Override public void logVerbose(String tag, String message) { Log.v(tag, message); }
        @Override public void logStackTraceWithMessage(String tag, String message, Exception e) { Log.e(tag, message, e); }
        @Override public void logStackTrace(String tag, Exception e) { Log.e(tag, "Terminal error", e); }
        @Override public boolean hasLogLevelDebug() { return false; }
        @Override public boolean hasLogLevelVerbose() { return false; }
    }

    private final class ViewClient implements TerminalViewClient {
        @Override public float onScale(float scale) { return scale; }

        @Override
        public void onSingleTapUp(MotionEvent event) {
            InputMethodManager imm = (InputMethodManager)getSystemService(Context.INPUT_METHOD_SERVICE);
            if (imm != null) imm.showSoftInput(terminalView, InputMethodManager.SHOW_IMPLICIT);
        }

        @Override public boolean shouldBackButtonBeMappedToEscape() { return false; }
        @Override public boolean shouldEnforceCharBasedInput() { return false; }
        @Override public boolean shouldUseCtrlSpaceWorkaround() { return false; }
        @Override public boolean isTerminalViewSelected() { return true; }
        @Override public void copyModeChanged(boolean copyMode) { }
        @Override public boolean onKeyDown(int keyCode, KeyEvent event, TerminalSession session) { return false; }
        @Override public boolean onKeyUp(int keyCode, KeyEvent event) { return false; }
        @Override public boolean onLongPress(MotionEvent event) { return false; }
        @Override public boolean readControlKey() { return false; }
        @Override public boolean readAltKey() { return false; }
        @Override public boolean readShiftKey() { return false; }
        @Override public boolean readFnKey() { return false; }
        @Override public boolean onCodePoint(int codePoint, boolean ctrlDown, TerminalSession session) { return false; }
        @Override public void onEmulatorSet() { }
        @Override public void logError(String tag, String message) { Log.e(tag, message); }
        @Override public void logWarn(String tag, String message) { Log.w(tag, message); }
        @Override public void logInfo(String tag, String message) { Log.i(tag, message); }
        @Override public void logDebug(String tag, String message) { Log.d(tag, message); }
        @Override public void logVerbose(String tag, String message) { Log.v(tag, message); }
        @Override public void logStackTraceWithMessage(String tag, String message, Exception e) { Log.e(tag, message, e); }
        @Override public void logStackTrace(String tag, Exception e) { Log.e(tag, "Terminal view error", e); }
    }
}
'''
)

print("Rootlator terminal patch applied.")

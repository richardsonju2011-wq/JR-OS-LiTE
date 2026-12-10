# Build 020 GNOME secure-lock diagnostic

This targeted ARM64 trial is not a production change or a qualification shortcut.
At source `00e9acd`, ARM64 job 145588655194 completed four actual authenticated
desktop transitions but failed `org.gnome.ScreenSaver.Lock`. Its original
`boot-327.png` shows GNOME reporting that an app blocked locking. No password
trial or reliable locking pass is inferred from that run.

The installed package was `gnome-shell 48.7-0+deb13u2`. Upstream version 48.7
[`screenShield.js`](https://github.com/GNOME/gnome-shell/blob/48.7/js/ui/screenShield.js)
emits this warning if `_becomeModal()` cannot obtain a keyboard grab.
[`shellDBus.js`](https://github.com/GNOME/gnome-shell/blob/48.7/js/ui/shellDBus.js)
waits for `lock-screen-shown`; the separate
[`screenSaverService.js`](https://github.com/GNOME/gnome-shell/blob/48.7/js/dbusServices/screensaver/screenSaverService.js)
forwards the request. This explains why a longer external client timeout need
not prevent a returned internal timeout. It does not identify the actual
grabbing client, establish that every prior failure had this cause or claim
that the Debian patched source is byte-identical to the upstream tag.

`prepare-lock-trial.py` requires an unchanged separate controller copy and
records its exact instrumentation diff and both hashes. It adds only bounded
window/process/Xorg diagnostics around the original lock call. Failure is
re-raised with the existing password/lock assertions and timeouts retained.

After failure, `XF86LogGrabInfo` requests Xorg's grab log; the
[X.Org release notes](https://xorg.freedesktop.org/archive/X11R7.7/doc/xorg-docs/ReleaseNotes.pdf)
document this diagnostic separately from grab-release actions. The trial does
not send release/kill actions, change lock settings or force an unlock. This
diagnostic key is an ordinary virtual input event after the failure; it cannot
retroactively qualify that failure. If no owner remains at capture time,
transient grab/timestamp races remain hypotheses rather than proven causes.

The workflow builds the unchanged ARM64 archive, requires its existing
qualified SHA-256, then runs the original four-transition test in disposable
QEMU storage with the instrumented controller. It publishes reports/captures
only. Physical firmware, storage, kernel source/configuration, overlays,
Android runtime and production authentication components remain untouched.

GitHub returned HTTP 404 when dispatching the newly introduced manual workflow
on the feature branch. Its scoped `build-020` push trigger now runs only when
the workflow or instrumentation code changes. No main-branch modification or
repository permission change is needed; other OS tests are not restarted by
this diagnostic trigger.

The completed `7ef517d` trial reproduced the original lock failure. Its bounded
64 KiB Xorg tail/400 journal lines lost the earlier active-grab section beneath
the large passive-shortcut listing; no owner is established from that data.
The updated collector reads at most 2 MiB, extracts the last active section,
reports truncation explicitly and includes the actual human UID journal.
The original exception still propagates; this is not a successful-lock retry.

## Isolated Lite notification memory comparison

`prepare-shell-context.py` changes only an exact disposable shell copy. It
compares the existing Python introspection binding with explicitly typed calls
to GLib's documented global-default context,
[`pending`](https://docs.gtk.org/glib/method.MainContext.pending.html) and
[`iteration`](https://docs.gtk.org/glib/method.MainContext.iteration.html).
The context is borrowed, not freed; the callback retains the library handle.
Dispatch frequency and its finite iteration limit remain unchanged.

Both profiles run the unchanged native UI tests, including actual D-Bus
notification delivery, at 1366×768 and 1920×1080 in the same built container.
The wrapper records loaded modules/libraries after those tests; original
RSS/CPU samples and PNGs remain separate. The existing Dockerfile under
`android/` is reused without modifying Android code. This component experiment
does not qualify a whole OS, authentication, candidate-kernel boot or the
complete desktop memory target. Production adoption requires measured benefit
and subsequent integrated qualification.

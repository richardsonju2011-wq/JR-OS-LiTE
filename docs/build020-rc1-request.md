# JR OS Lite — Build 020 RC1 Continuation

## 1. Resume existing development

Resume Build 020 from the exact point where the previous Codex session stopped due to usage limits.

- Inspect existing uncommitted changes, Git history, build artifacts, continuity documents and test results.
- Do not restart development from scratch.
- Preserve completed Build 020 work.
- Build 019 baseline commit: `d38d1e9`.
- Repository: https://github.com/richardsonju2011-wq/JR-OS-LiTE
- Development budget: $0.

## 2. Finalized user preferences

The project owner has approved the following configuration:

- Default desktop: Choose during first-time setup.
- Android experience: Both individual application windows and full Android desktop.
- Application installation: Graphical app store and terminal.
- Login experience: Configurable.
- System updates: Manual.
- Default browser: Choose during setup.
- Primary performance goal: Maximum performance.

Implement these preferences without compromising system security, hardware safety or stability.

## 3. Dual desktop environments

JR OS Lite must provide two selectable desktop sessions.

### JR Desktop Mode

Deliver an authentic Ubuntu-style desktop experience using actual GNOME components where supported.

- GNOME Shell and Mutter.
- Yaru themes and icons.
- Ubuntu-style dock.
- Top status panel.
- Activities overview.
- Application grid and search.
- Virtual workspaces.
- GNOME Settings.
- Nautilus file manager.
- Quick settings and notifications.
- Ubuntu-style window animations.
- Functional login and lock screens.
- JR OS branding in appropriate system information, startup and installation screens.

Use Ubuntu 24.04 LTS as the visual reference while respecting licensing and trademarks.

Investigate the previously observed GNOME warning stating that screen locking requires the GNOME display manager.

### JR Lite Mode

Preserve the Build 019 lightweight Openbox desktop.

- JR launcher.
- Lightweight taskbar.
- Application search.
- Wallpaper and appearance controls.
- Notifications.
- File manager and terminal.
- Android controls.
- System settings.
- Minimal background resource consumption.

Maintain the desktop memory target of less than 100 MiB where practical, excluding external applications and operating system services.

Build 019 previously measured approximately 62–65 MiB for the shell and Openbox combined.

### Desktop switching

- Choose either mode during first-time setup.
- Allow switching through login or settings.
- Persist the selected desktop across reboots.
- Require logout rather than reboot where possible.
- Do not run both desktop environments simultaneously.
- Share applications, user files and compatible preferences.
- Verify repeated switching and session cleanup.

## 4. First-time setup

Create a polished graphical setup experience that includes:

- Welcome screen.
- Desktop mode selection with accurate previews.
- Firefox or Chromium selection.
- Optional browser installation later.
- Password login or optional automatic login.
- Manual update preferences.
- Performance configuration.
- Final configuration review.

Automatic login must remain optional and clearly explain its security implications.

Persist all selected preferences.

## 5. JR App Center

Implement or improve a graphical application store using trusted package repositories.

Support:

- Application browsing.
- Search.
- Categories.
- Installation and removal.
- Installed application management.
- Manual update checking.
- Installation progress.
- Clear error reporting.
- Appropriate authorization for privileged operations.

Retain standard APT terminal functionality.

Do not introduce untrusted repositories or silently install third-party software.

## 6. Android integration

Preserve previously verified Android functionality.

The intended experience includes:

- Individual Android application windows.
- Full Android desktop mode.
- Start and stop controls.
- Startup progress.
- Clear error reporting.
- Application launching.
- Resource monitoring.

Android must remain disabled at startup.

Build 018 verified x86-64 Android operation, but ARM64 framework startup remained blocked by SurfaceFlinger failures. ARM64 crosvm validation was also blocked by unavailable KVM.

Do not claim ARM64 Android or MT8189 Mali acceleration works without actual supporting evidence.

For this review-fix pass, do not modify Android runtime code. Document remaining Android issues separately for a future authorized development pass.

## 7. Independent code review — mandatory fixes

Claude independently reviewed Build 019. ChatGPT inspected the relevant source files and confirmed the four findings.

Complete all mandatory fixes below.

### Issue 1: Desktop appearance configuration

File: `scripts/shell.py`, approximately lines 40–45.

The saved color and wallpaper currently load inside one exception handler.

Problems:

- A missing wallpaper resets an otherwise valid saved color.
- Non-string wallpaper values can raise an uncaught TypeError.
- Malformed appearance settings can prevent desktop startup.

Required changes:

- Load and validate the configuration safely.
- Validate color and wallpaper independently.
- Catch appropriate TypeError, ValueError, OSError and Tk errors.
- Preserve valid color preferences when wallpaper loading fails.
- Fall back safely when configuration is malformed.

Regression tests:

- Valid color with missing wallpaper.
- Non-string wallpaper value.
- Invalid color with valid wallpaper.
- Malformed JSON.
- Non-object JSON configuration.
- Valid configuration.

### Issue 2: PNG memory consumption

File: `scripts/shell.py`, `load_wallpaper()`.

The existing 16 MiB limit checks compressed file size, not decoded image dimensions.

A small compressed PNG can declare enormous dimensions and cause excessive memory allocation.

Required changes:

- Retain the existing 16 MiB compressed-file limit.
- Validate the PNG signature and IHDR structure.
- Read width and height from the PNG header.
- Reject invalid or zero dimensions.
- Enforce a maximum pixel budget of approximately 16 megapixels before decoding.
- Do not call `tk.PhotoImage` for rejected images.
- Preserve the existing wallpaper if loading a replacement fails.

Regression tests:

- Tiny PNG with an IHDR declaring enormous dimensions.
- Invalid PNG signature.
- Truncated header.
- Zero dimensions.
- Valid ordinary PNG.
- Pixel-budget boundary.
- Compressed-file size limit.

### Issue 3: Installer hard-link preflight

File: `scripts/installer.py`, approximately line 151.

The installer currently discovers unsupported hard-link filesystems only after copying and verifying the entire image.

This wastes time when the destination uses FAT, exFAT or another filesystem without hard-link support.

Required changes:

- Create a small probe file inside the existing temporary staging directory.
- Attempt to hard-link it to a second name.
- Remove both probe files.
- Perform this check before opening and copying the source image.
- Fail early with a clear, actionable error when hard-link publication is unsupported.
- Preserve atomic publication and no-overwrite guarantees.
- Preserve cancellation, cleanup, GPT validation and SHA-256 verification.
- Do not replace atomic publication with an unsafe overwrite or rename fallback.

Regression tests:

- Supported hard-link filesystem.
- Simulated unsupported hard-link operation.
- Failure occurs before large image copying.
- No final destination is created on failure.
- Temporary probe files and staging directories are cleaned up.

### Issue 4: GUI/headless volatile installer parity

Claude and ChatGPT agree on the intended Build 015 behavior.

Persistent installation must retain the verified 2.49 GB image-copy capability.

Only explicitly volatile sessions should enforce the 64 MiB limit.

The existing headless path derives volatile status from:

- `JR_INSTALLER_VOLATILE_ROOT`
- `JR_INSTALLER_OUTPUT_ROOT`

The GUI currently does not forward the volatile parameter.

Required implementation:

1. Compute `volatile` exactly once in `main()`.

2. Preserve the existing precedence rule: `JR_INSTALLER_OUTPUT_ROOT` wins when both environment variables are present.

3. Pass the same computed value into both `launch_installer()` and the headless `install_image()` call.

4. Forward the value from `launch_installer()` into its GUI worker's `install_image()` call.

5. Do not independently rederive environment-variable logic inside the GUI.

6. Audit other GUI callers to ensure explicitly volatile sessions cannot accidentally lose their storage policy.

7. Preserve the existing free-space check. It remains the backstop for RAM-backed destinations without explicit volatile environment configuration.

8. Preserve the existing output-root restrictions and empty-output-root behavior.

Required parity tests:

| Session | Image size | GUI | Headless |
|---|---:|---|---|
| Volatile | 32 MiB | Accept | Accept |
| Volatile | 64 MiB | Accept | Accept |
| Volatile | 65 MiB | Reject | Reject |
| Persistent | 65 MiB | Accept | Accept |
| Persistent | 2.49 GB | Accept | Accept |
| Both environment variables set | 65 MiB | Accept | Accept |
| Insufficient free space | Any | Reject | Reject |

Acceptance assumes all other image validation requirements pass.

Use efficient fixtures or mocks for large-image unit tests where appropriate. Preserve or repeat the real large-image integration test when resources permit. Clearly distinguish simulated tests from actual full-size image copies.

Test actual GUI-worker argument forwarding, not merely the underlying install_image function.

## 8. Lower-priority code review improvements

Complete these only when inexpensive and adequately testable:

- Single-instance Settings, Notifications and Welcome panels.
- Avoid opening a new notifications window on every failed application launch.
- Move blocking amixer and wmctrl subprocess calls off the Tk event thread.
- Keep Tk widget updates on the Tk thread.
- Battery detection should require type=Battery and exclude scope=Device.
- Skip virtual network interfaces such as docker*, veth* and br-*.
- Display audio mute state.
- Honor notification replacement IDs.
- Centralize the 52 px dock height shared by shell.py and debian/configure-openbox.py.
- Update outdated README build information.
- Clean stale installer staging directories only when ownership and inactivity can be established. Never delete another active installation's files.

Do not let optional improvements delay the mandatory fixes.

## 9. Performance optimization

The project owner selected maximum performance.

Optimize:

- Desktop startup.
- Application launch latency.
- Idle CPU usage.
- Memory consumption.
- Background services.
- Desktop responsiveness.
- Session switching.
- Installer throughput.

Do not disable thermal protection, kernel security, essential system services or filesystem safeguards.

Measure actual performance instead of reporting unsupported estimates.

Report separate results for JR Desktop and JR Lite modes.

## 10. Testing and release qualification

Run all existing tests and new regression tests.

Where supported, validate:

- ARM64 and x86-64 desktop startup.
- Both desktop sessions.
- Repeated login and logout.
- Session switching.
- Preference persistence.
- Wallpaper error handling.
- Installer preflight failures.
- GUI/headless installer parity.
- Installation cancellation and retry.
- SHA-256 and GPT verification.
- Full-size virtual image installation.
- Reboot and clean shutdown.
- Filesystem integrity.
- Existing security regression tests.
- Existing Android functionality without changing its runtime.

Capture genuine screenshots at 1366×768 and 1920×1080 where possible.

Include screenshots of:

- Boot splash.
- First-time setup.
- Desktop mode selection.
- JR Desktop GNOME session.
- JR Lite Openbox session.
- App Center.
- Settings.
- Installer.
- Android controls.

Do not fabricate screenshots, test results or performance measurements.

## 11. Hardware and security restrictions

The target Chromebook is Google Obiwan Rev 3 / Skywalker, MediaTek MT8189 ARM64, SKU 131075.

Its internal storage is UFS, not eMMC.

Physical boot acceptance, live storage isolation, peripheral compatibility, Mali acceleration and production security qualification remain unresolved.

For this development pass:

- Do not modify kernel code.
- Do not modify firmware code.
- Do not modify Android runtime code.
- Do not change physical Chromebook settings.
- Do not write to Chromebook internal storage.
- Do not bypass firmware or device-management protections.
- Do not release unqualified physical boot binaries.
- Preserve previously implemented security and installer safeguards.

If completing a requested feature requires changes outside the authorized scope, document the blocker and request approval rather than silently expanding the scope.

## 12. Independent review handoff

After completing the mandatory fixes, produce a complete Git diff for Claude and ChatGPT to review.

Include:

- Exact baseline and resulting commit.
- Changed files.
- Explanation of each mandatory fix.
- Complete relevant code diff.
- New regression tests.
- Actual test output.
- Remaining known issues.
- Any deviations from the requested implementation.

Provide a focused diff for Claude's four findings, separately from unrelated desktop development changes where possible.

Do not declare the review complete until the changes are available for independent inspection.

## 13. Project continuity

Update existing project continuity documents, including applicable:

- AGENTS.md
- PROJECT_MEMORY.md
- BUILD_LOG.md
- ROADMAP.md
- KNOWN_ISSUES.md
- README.md

Record the finalized user preferences, independent review findings, implementation decisions and remaining blockers.

Commit and publish completed work to the appropriate Build 020 branch if repository access permits.

Do not overwrite or force-push existing work.

## 14. Final report

Return a detailed Build 020 report containing:

- Commit hash and branch.
- Completed features.
- Mandatory review-fix status.
- Existing and new test results.
- Actual desktop screenshots.
- GNOME and Lite performance measurements.
- Installer verification results.
- Android compatibility status.
- Hardware qualification status.
- Independent review diff.
- Remaining release blockers.
- Recommended Build 021 objectives.
- Total development expenditure.

Build 020 is a release candidate, not automatically a Stable release.

Prioritize correctness over adding unnecessary features.

Budget: $0.
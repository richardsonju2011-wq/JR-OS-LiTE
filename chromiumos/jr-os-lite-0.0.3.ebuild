EAPI=7

DESCRIPTION="JR OS Lite desktop and image tools for the ChromeOS session"
SLOT="0"
KEYWORDS="arm64"
RESTRICT="mirror"

RDEPEND="
    chromeos-base/sommelier
    dev-lang/python:3.11[tk]
    x11-base/xwayland
"

S="${WORKDIR}"

src_install() {
    insinto /usr/share/jr-os-lite
    doins "${FILESDIR}"/{desktop,installer,inspect_image,android_runtime,android_emulator,android_apps,build_metadata,shell,desktop_mode}.py
    insinto /etc/init
    doins "${FILESDIR}/jr-desktop.conf"
    dobin "${FILESDIR}/jr-session"
}

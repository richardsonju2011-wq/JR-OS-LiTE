ARG BASE
FROM ${BASE}
RUN rm /etc/apt/sources.list.d/debian.sources && \
    printf '%s\n' 'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20261130T000000Z trixie main' > /etc/apt/sources.list && \
    apt-get update && apt-get install -y --no-install-recommends python3 python3-tk dbus-daemon xvfb xauth scrot x11-utils libglib2.0-bin openbox gnome-shell gnome-session gnome-session-xsession gnome-control-center yaru-theme-gtk yaru-theme-icon yaru-theme-gnome-shell gnome-shell-extension-dashtodock gnome-shell-extension-user-theme mesa-utils libgl1-mesa-dri && \
    useradd -m tester

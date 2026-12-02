# Qualification-only userspace; never mixed into the Debian 13 OS rootfs.
FROM debian@sha256:65d15c0ac2dd6639a130a05ffaf36b9d60697ef8d07125d79aecaaa9871bc97b
RUN rm /etc/apt/sources.list.d/debian.sources && \
    printf '%s\n' 'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20261202T000000Z sid main' > /etc/apt/sources.list && \
    apt-get update && apt-get install -y --no-install-recommends crosvm python3 && \
    rm -r /var/lib/apt/lists/*

#!/bin/bash
# Run with an existing Docker installation; never install host dependencies.
# stdout is the local builder image ID, build diagnostics go to stderr.
set -euo pipefail
base=${1:?Supply the pinned Debian base image}
case "$base" in
    debian@sha256:*|docker.io/library/debian@sha256:*) ;;
    *) printf 'A pinned Debian image is required\n' >&2; exit 1 ;;
esac
root=$(cd "$(dirname "$0")/.." && pwd)
context=$(mktemp -d)
# Minimal context excludes Git credentials, user files, keys and boot artifacts.
for name in rootfs-builder.Dockerfile build-atspi-experiment.sh atspi-session-registration.patch test-atspi-registration.py; do
    cp "$root/debian/$name" "$context/$name"
done
docker build --progress=plain --iidfile "$context/image-id" --build-arg "JR_DEBIAN_BASE=$base" -f "$context/rootfs-builder.Dockerfile" "$context" >&2
cat "$context/image-id"

# All compiler/build dependencies stay in the disposable build stage.
ARG JR_DEBIAN_BASE
FROM ${JR_DEBIAN_BASE} AS compatibility
COPY build-atspi-experiment.sh atspi-session-registration.patch test-atspi-registration.py /input/debian/
RUN mkdir /out && bash /input/debian/build-atspi-experiment.sh

FROM ${JR_DEBIAN_BASE}
# Only the exact matching userspace component and provenance enter the builder.
# build-rootfs.sh must explicitly validate/install it before making an archive.
COPY --from=compatibility /out/atspi-overlay/usr/libexec/at-spi2-registryd /opt/jr-build-atspi/at-spi2-registryd
COPY --from=compatibility /out/atspi-runtime.json /opt/jr-build-atspi/runtime.json
COPY atspi-session-registration.patch /opt/jr-build-atspi/registration.patch

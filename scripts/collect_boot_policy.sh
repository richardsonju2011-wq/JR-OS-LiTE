#!/bin/sh
set -eu

# Run manually in an already authorized ChromeOS shell. Each invocation below
# is a read operation. No sudo, set flags, device opens, or firmware writes.
printf 'ChromeOS existing boot policy\n'
for property in hwid fwid ro_fwid mainfw_type devsw_boot board_id dev_boot_usb \
    dev_boot_signed_only kernkey_vfy; do
    printf '%s=' "$property"
    crossystem "$property" || :
    printf '\n'
done
for field in model compatible; do
    file=/proc/device-tree/$field
    if [ -r "$file" ]; then
        printf 'device_tree_%s=' "$field"
        tr '\000' ' ' < "$file"
        printf '\n'
    fi
done
if command -v cros_config >/dev/null; then
    printf 'cros_config_model='
    cros_config / name || :
    printf 'cros_config_sku='
    cros_config /identity sku-id || :
fi
if command -v device_management_client >/dev/null; then
    printf 'Existing firmware management parameters\n'
    device_management_client --action=get_firmware_management_parameters || :
fi

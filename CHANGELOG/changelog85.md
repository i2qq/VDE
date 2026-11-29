# Changelog 85 — Fix Wayfire VirtualBox `gbm_bo_create` Swapchain Failure

## Summary
Resolved Wayfire hanging without a visible window on VirtualBox nested sessions due to `vmwgfx` rejecting `gbm_bo_create` (`Permission denied`).

## Changes
- **Automatic VM / VirtualBox GPU Detection (`compositor/vde-session`):** Detects VirtualBox/QEMU/VMware environments and automatically enables `LIBGL_ALWAYS_SOFTWARE=1` + `GALLIUM_DRIVER=llvmpipe`, and uses `WLR_BACKENDS=x11` when nested inside an active desktop (`$DISPLAY` present) so Wayfire opens a real hardware/llvmpipe blurred window without hitting `vmwgfx` dmabuf/GBM permission errors.
- **Swapchain Watchdog & Clean Fallback (`compositor/vde-session`):** Captures both stdout and stderr to `/tmp/vde_compositor.log` and checks after 2.5s for `gbm_bo_create failed` or `Swapchain for output .* failed`; automatically retries with `llvmpipe` + `x11` backend and falls back cleanly to `labwc` (`WLR_RENDERER=pixman`) if Wayfire still cannot allocate an output buffer.

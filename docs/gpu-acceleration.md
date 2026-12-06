# uDroid GPU acceleration (Android / Termux)

uDroid runs glibc Mesa inside a PRoot guest. Android vendor graphics libraries
are Bionic libraries and must not be loaded directly into that guest. This
integration uses **VirGL**: a native Termux server uses Android's EGL/GLES
driver, while the guest uses Mesa's `virpipe` Gallium client for OpenGL.

This enables guest OpenGL acceleration, not Vulkan passthrough. Installing a
Termux Turnip ICD alone does not make that Bionic ICD loadable from a glibc
guest. A native Turnip/KGSL guest backend needs a separately built and verified
glibc Mesa stack for the exact GPU; it is not enabled here. Software rendering
remains the compatibility fallback.

## Install the Android host

Install Termux and the Termux:X11 Android app. From the Termux shell, in a
checkout of this repository, run:

```sh
bash tools/termux/udroid-gpu-host install
termux-x11 :0 -ac
```

Open the Termux:X11 app, return to Termux, and start the host:

```sh
bash tools/termux/udroid-gpu-host start
bash tools/termux/udroid-gpu-host status
```

The helper installs `x11-repo` and `virglrenderer-android`, then copies
itself to `$PREFIX/bin/udroid-gpu-host` so its subcommands are available from
any Termux directory. It logs to `$HOME/.local/state/udroid-gpu/virgl.log`.
Use `udroid-gpu-host stop` to stop the server. No root access is required.

## Launch a desktop

Keep the Termux host running, then launch inside the guest:

```sh
UDROID_GPU=auto udroid-gnome-x11
UDROID_GPU=auto udroid-xfce4-x11
UDROID_GPU=auto udroid-desktop start
```

Use the command matching the installed desktop. `auto` selects VirGL when the
host process is visible in `/proc`; otherwise it selects llvmpipe. Set `UDROID_GPU=virgl` to force a VirGL
attempt (useful if Android hides the host process from the guest's `/proc`),
or `UDROID_GPU=software` to disable acceleration. With `auto`, the desktop
always retains the software fallback when the host is not detected.

## Verify the renderer

From a terminal in the guest with the desktop display available:

```sh
udroid-gpu status
udroid-gpu verify
```

Verification only succeeds when `glxinfo -B` identifies a VirGL renderer. A
running host process is not itself proof of acceleration. If the renderer is
llvmpipe, check the Termux host status/log and restart the desktop after
starting the host.

## Limitations

- VirGL provides OpenGL only; it does not pass Vulkan to the guest.
- Results depend on the device's Android EGL/GLES driver, Termux:X11, the
  VirGL host package and guest Mesa.
- Use `UDROID_GPU=software` to force the existing CPU fallback.

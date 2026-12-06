#!/usr/bin/env bash
# Shared GPU backend selection for uDroid PRoot desktop launchers.
udroid_gpu_virgl_server_running() {
    local cmdline
    for cmdline in /proc/[0-9]*/cmdline; do
        [[ -r "$cmdline" ]] || continue
        if tr '\0' ' ' < "$cmdline" 2>/dev/null | grep -Fq 'virgl_test_server_android'; then
            return 0
        fi
    done
    return 1
}
udroid_gpu_configure() {
    local requested="${UDROID_GPU:-auto}" selected
    case "$requested" in
        auto) if udroid_gpu_virgl_server_running; then selected=virgl; else selected=software; fi ;;
        virgl)
            if udroid_gpu_virgl_server_running; then selected=virgl
            else
                printf '[uDroid GPU] VirGL requested but host server is not running; using llvmpipe.\n' >&2
                selected=software
            fi ;;
        software|llvmpipe|off) selected=software ;;
        *) printf '[uDroid GPU] Unknown UDROID_GPU=%s (use auto, virgl, or software).\n' "$requested" >&2; return 2 ;;
    esac
    unset MESA_LOADER_DRIVER_OVERRIDE FD_FORCE_KGSL TURNIP_KMD
    unset VK_ICD_FILENAMES VK_DRIVER_FILES VK_ADD_DRIVER_FILES VK_INSTANCE_LAYERS VK_LAYER_PATH
    unset LIBGL_DRIVERS_PATH EGL_DRIVERS_PATH __EGL_VENDOR_LIBRARY_FILENAMES
    if [[ "$selected" == virgl ]]; then
        unset LIBGL_ALWAYS_SOFTWARE
        export GALLIUM_DRIVER=virpipe MESA_GL_VERSION_OVERRIDE=4.3COMPAT
        export MESA_GLES_VERSION_OVERRIDE=3.2 MESA_NO_ERROR=1 LIBGL_DRI3_DISABLE=1
    else
        export LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=llvmpipe
        unset MESA_GL_VERSION_OVERRIDE MESA_GLES_VERSION_OVERRIDE MESA_NO_ERROR LIBGL_DRI3_DISABLE
    fi
    export UDROID_GPU_SELECTED="$selected"
    printf '[uDroid GPU] Backend: %s\n' "$selected" >&2
}

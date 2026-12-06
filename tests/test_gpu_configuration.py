import os
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
GPU_LIBRARY = ROOT / "shared/gpu/udroid-gpu.sh"
GPU_CLI = ROOT / "shared/gpu/udroid-gpu"
HOST_HELPER = ROOT / "tools/termux/udroid-gpu-host"


class GPUConfigurationTest(unittest.TestCase):
    def configure(self, running, mode="auto", extra=""):
        source = (
            'set -e\n'
            f'source "{GPU_LIBRARY}"\n'
            f'udroid_gpu_virgl_server_running() {{ return {running}; }}\n'
            f'UDROID_GPU="{mode}"\n{extra}\n'
            'udroid_gpu_configure\n'
            'printf "%s|%s|%s\\n" "$UDROID_GPU_SELECTED" "${GALLIUM_DRIVER:-}" "${LIBGL_ALWAYS_SOFTWARE:-}"\n'
        )
        return subprocess.run(["bash", "-c", source], capture_output=True, text=True,
                              env={**os.environ, "PATH": os.environ["PATH"]})

    def test_auto_selects_virgl_when_host_is_running(self):
        result = self.configure(0)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "virgl|virpipe|")

    def test_auto_falls_back_to_software(self):
        result = self.configure(1)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "software|llvmpipe|1")

    def test_explicit_virgl_attempts_backend_even_if_proc_scan_misses_host(self):
        result = self.configure(1, "virgl")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "virgl|virpipe|")
        self.assertIn("attempting VirGL anyway", result.stderr)

    def test_software_clears_android_driver_overrides(self):
        result = self.configure(0, "software",
                                "export FD_FORCE_KGSL=1 TURNIP_KMD=kgsl VK_ICD_FILENAMES=/tmp/driver.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "software|llvmpipe|1")

    def test_unknown_backend_is_rejected(self):
        result = self.configure(0, "turbo")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Unknown UDROID_GPU", result.stderr)

    def test_helper_and_modified_launcher_syntax(self):
        scripts = (
            GPU_LIBRARY, GPU_CLI, HOST_HELPER,
            ROOT / "suites/plucky/gnomeRaw/gnomeRaw.sh",
            ROOT / "suites/plucky/gnomeRaw/gnomeRaw-setup.sh",
            ROOT / "suites/plucky/gnomeRaw/gnomeRaw-fixes.sh",
            ROOT / "suites/noble/gnomeRaw/gnomeRaw.sh",
            ROOT / "suites/noble/gnomeRaw/gnome-fixes.sh",
            ROOT / "suites/noble/xfce4Raw/xfce4Raw.sh",
            ROOT / "suites/noble/xfce4Raw/xfce4-setup.sh",
            ROOT / "suites/noble/xfce4Raw/xfce4-fixes.sh",
            ROOT / "shared/plasma/build.sh",
            ROOT / "shared/plasma/plasma-overlay/usr/local/bin/udroid-plasma-session",
        )
        for path in scripts:
            with self.subTest(path=path):
                result = subprocess.run(["bash", "-n", str(path)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()

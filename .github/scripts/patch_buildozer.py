"""Avoid Buildozer 1.6.0 selecting Android SDK preview build-tools."""

import configparser
from pathlib import Path

import buildozer


spec = configparser.ConfigParser()
spec.read("buildozer.spec")
pin = spec.get("app", "android.build_tools_version", fallback="").strip()

if not pin:
    raise SystemExit("android.build_tools_version is not configured")

android_module = Path(buildozer.__file__).parent / "targets" / "android.py"
source = android_module.read_text()

start = source.index("    def _android_list_build_tools_versions(self):")
end = source.index("\n    def _android_update_sdk(", start)

replacement = '''    def _android_list_build_tools_versions(self):
        """Return stable available build-tools, optionally constrained by the spec."""
        available_packages = self._sdkmanager('--list')

        lines = available_packages[0].split('\\n')
        build_tools_versions = []

        for line in lines:
            if not line.strip().startswith('build-tools;'):
                continue
            package_name = line.strip().split(' ')[0]
            version = package_name.split(';')[1]
            parsed = parse(version)
            if getattr(parsed, "is_prerelease", False):
                continue
            if version != %r:
                continue
            build_tools_versions.append(parsed)

        if not build_tools_versions:
            build_tools_versions.append(parse(%r))

        return build_tools_versions
''' % (pin, pin)

android_module.write_text(source[:start] + replacement + source[end:])
print(f"Patched Buildozer Build Tools selection to {pin}")

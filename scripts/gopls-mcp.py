"""Run the optional Gopls stdio server in a verified, tracked Go module."""
import os
from pathlib import Path
import subprocess


def module_root(root, selected=None):
    root = root.resolve()
    tracked = subprocess.check_output(
        ["git", "-C", str(root), "ls-files", "-z", "go.mod", "**/go.mod"], text=True
    ).split("\0")
    modules = []
    for name in filter(None, tracked):
        path = root / name
        resolved = path.resolve()
        if path.is_symlink() or not resolved.is_relative_to(root) or not path.is_file():
            raise ValueError("Go module paths must be regular tracked files inside the checkout")
        modules.append(resolved.parent)
    if selected:
        candidate = (root / selected).resolve()
        if candidate not in modules:
            raise ValueError("PAAS_GO_MODULE must select a tracked Go module inside this checkout")
        return candidate
    if len(modules) != 1:
        raise ValueError("No unique tracked Go module; add authorized runtime code or set PAAS_GO_MODULE")
    return modules[0]


def main():
    root = Path(__file__).resolve().parents[1]
    module = module_root(root, os.environ.get("PAAS_GO_MODULE"))
    binary = root / ".tools" / "bin" / ("gopls.exe" if os.name == "nt" else "gopls")
    if not binary.is_file() or not os.access(binary, os.X_OK):
        raise ValueError("Gopls is optional and not installed; use make dev-tools or Go CLI fallbacks")
    os.chdir(module)
    os.execv(binary, [str(binary), "mcp"])


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        raise SystemExit(f"Gopls unavailable: {exc}") from exc

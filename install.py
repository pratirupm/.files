#!/usr/bin/env python3
"""Automate the Fedora Silverblue setup described in SILVERBLUE.md.

The script is deliberately split into two phases because rpm-ostree changes
only take effect after a reboot:

    python3 install.py --phase 1
    # reboot
    python3 install.py --phase 2

With no --phase argument the script detects which phase is needed and stops
after phase 1 with a reboot reminder.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import pwd
import shlex
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

REPO_ROOT = Path(__file__).resolve().parent
HOME = Path.home()
LOG_DIR = HOME / ".local/state/silverblue-setup"
LOG_FILE = LOG_DIR / "install.log"
OS_RELEASE = Path("/etc/os-release")

OPENCODE_INSTALL_URL = "https://opencode.ai/v2/install"
MITOS_INSTALL_URL = "https://mitos.computer/install.sh"
ANTIDOTE_REPO = "https://github.com/mattmc3/antidote.git"
ANTIDOTE_DIR = HOME / ".local/share/antidote"
UV_TOOLS = ("ty", "ruff")
HTML_CSS_PACKAGE = "vscode-langservers-extracted"

DESIRED_PACKAGES = [
    "zsh",
    "ghostty",
    "helium-bin",
    "stow",
    "git",
    "fzf",
    "lazygit",
    "nautilus-python",
    "gh",
    "uv",
    "eza",
    "starship",
    "bun",
]
FIREFOX_PACKAGES = ["firefox", "firefox-langpacks"]

PLAYWRIGHT_INSTALL = [
    "npx",
    "-y",
    "-p",
    "@playwright/mcp@latest",
    "playwright",
    "install",
    "chromium",
]


@dataclass(frozen=True)
class CoprRepo:
    owner: str
    project: str

    @property
    def filename(self) -> str:
        return f"_copr:copr.fedorainfracloud.org:{self.owner}:{self.project}.repo"

    def url(self, version: str) -> str:
        return (
            f"https://copr.fedorainfracloud.org/coprs/{self.owner}/{self.project}/repo/"
            f"fedora-{version}/{self.owner}-{self.project}-fedora-{version}.repo"
        )


COPR_REPOS = (
    CoprRepo("imput", "helium"),
    CoprRepo("scottames", "ghostty"),
    CoprRepo("atim", "starship"),
    CoprRepo("luqenov", "bun"),
)


class InstallError(RuntimeError):
    """A setup step failed in a way the user needs to fix."""


def log(message: str, *args: object) -> None:
    logging.info(message, *args)


def warn(message: str, *args: object) -> None:
    logging.warning(message, *args)


def die(message: str) -> None:
    raise InstallError(message)


def setup_logging(args: argparse.Namespace) -> None:
    handlers: list[logging.Handler] = [logging.StreamHandler()]
    if not args.dry_run:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(LOG_FILE, encoding="utf-8"))
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=handlers,
        force=True,
    )


def parse_os_release() -> dict[str, str]:
    if not OS_RELEASE.is_file():
        die("/etc/os-release is missing; this does not look like Fedora.")
    data: dict[str, str] = {}
    for line in OS_RELEASE.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        data[key] = value.strip().strip('"')
    return data


def fedora_version() -> str:
    version = parse_os_release().get("VERSION_ID", "")
    if not version:
        die("Could not read VERSION_ID from /etc/os-release.")
    return version


def require_silverblue() -> None:
    for command in ("rpm", "rpm-ostree", "curl", "sudo"):
        if not shutil.which(command):
            die(f"{command} is required. This setup targets Fedora Silverblue.")
    os_release = parse_os_release()
    if os_release.get("ID") != "fedora":
        die("This setup targets Fedora Silverblue; only Fedora is supported.")
    variant = os_release.get("VARIANT_ID", "")
    if variant and variant != "silverblue":
        warn(f"VARIANT_ID is {variant!r}; this setup is written for Silverblue.")


def read_cmd(
    cmd: Sequence[str],
    *,
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
    check: bool = True,
) -> str:
    full = [str(part) for part in cmd]
    logging.debug("$ %s", shlex.join(full))
    try:
        proc = subprocess.run(
            full,
            text=True,
            capture_output=True,
            cwd=cwd,
            env=env,
            check=False,
        )
    except FileNotFoundError:
        if check:
            die(f"Command not found: {full[0]}")
        return ""
    if check and proc.returncode != 0:
        die(f"Command failed ({proc.returncode}): {shlex.join(full)}\n{proc.stderr.strip()}")
    return proc.stdout


def run(
    cmd: Sequence[str],
    *,
    args: argparse.Namespace,
    sudo: bool = False,
    capture: bool = False,
    check: bool = True,
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
    input_text: str | None = None,
    timeout: int | None = None,
) -> subprocess.CompletedProcess[str]:
    full = [str(part) for part in cmd]
    if sudo:
        full.insert(0, "sudo")
    log("$ " + shlex.join(full))
    if args.dry_run:
        return subprocess.CompletedProcess(full, 0, "", "")
    try:
        proc = subprocess.run(
            full,
            text=True,
            capture_output=capture,
            cwd=cwd,
            env=env,
            input=input_text,
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError:
        if check:
            die(f"Command not found: {full[0]}")
        warn(f"Command not found: {full[0]}")
        return subprocess.CompletedProcess(full, 127, "", "")
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout or ""
        stderr = exc.stderr or ""
        if check:
            die(f"Timed out after {timeout}s: {shlex.join(full)}")
        warn(f"Timed out after {timeout}s: {shlex.join(full)}")
        return subprocess.CompletedProcess(full, 124, stdout, stderr)

    if capture and proc.stdout:
        for line in proc.stdout.rstrip().splitlines():
            log(f"  {line}")
    if capture and proc.stderr:
        for line in proc.stderr.rstrip().splitlines():
            log(f"  {line}")
    if check and proc.returncode != 0:
        die(f"Command failed ({proc.returncode}): {shlex.join(full)}")
    return proc


def rpm_installed(package: str) -> bool:
    return (
        subprocess.run(
            ["rpm", "-q", "--quiet", package],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        ).returncode
        == 0
    )


def ostree_status() -> dict:
    output = read_cmd(["rpm-ostree", "status", "--json"])
    try:
        return json.loads(output)
    except json.JSONDecodeError as exc:
        die(f"Could not parse rpm-ostree status: {exc}")


def booted_deployment(status: dict) -> dict:
    for deployment in status.get("deployments", []):
        if deployment.get("booted"):
            return deployment
    die("Could not find the booted rpm-ostree deployment.")


def base_removals(deployment: dict) -> set[str]:
    """Return the names of base packages the deployment overrides out.

    rpm-ostree reports each removal as a NEVRA field list with the package name
    in position 1 (older versions emitted plain strings).
    """
    names: set[str] = set()
    for entry in deployment.get("base-removals", []):
        if isinstance(entry, str):
            names.add(entry)
        elif isinstance(entry, (list, tuple)) and len(entry) > 1:
            names.add(str(entry[1]))
    return names


def pending_deployment(status: dict) -> bool:
    """Return True when the default deployment is not the booted one.

    Deployments are ordered by boot priority, so the first entry is the default
    for the next boot. Non-booted deployments after it are rollback targets,
    not pending changes.
    """
    deployments = status.get("deployments", [])
    if not deployments:
        return False
    default = deployments[0]
    return bool(default.get("staged")) or not default.get("booted", False)


def phase1_needed(args: argparse.Namespace) -> bool:
    status = ostree_status()
    if pending_deployment(status):
        if args.dry_run:
            warn("An rpm-ostree deployment is already pending; dry-run continues.")
        else:
            die("An rpm-ostree deployment is already pending. Reboot, then rerun.")
    booted = booted_deployment(status)
    removals = base_removals(booted)
    missing = [package for package in DESIRED_PACKAGES if not rpm_installed(package)]
    firefox = [
        package
        for package in FIREFOX_PACKAGES
        if rpm_installed(package) and package not in removals
    ]
    return bool(missing or firefox)


def ensure_sudo(args: argparse.Namespace) -> None:
    if args.dry_run:
        return
    proc = subprocess.run(["sudo", "-v"], check=False)
    if proc.returncode != 0:
        die("sudo authentication failed.")


def confirm(prompt: str, args: argparse.Namespace) -> bool:
    if args.yes:
        return True
    if not sys.stdin.isatty():
        die("No terminal available for confirmation; pass --yes.")
    answer = input(f"{prompt} [y/N] ").strip().lower()
    return answer in {"y", "yes"}


def fetch_text(url: str) -> str:
    proc = subprocess.run(
        ["curl", "-fsSL", "--retry", "3", "--connect-timeout", "15", "--max-time", "60", url],
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        die(f"Could not download {url}\n{proc.stderr.strip()}")
    return proc.stdout


def download_file(url: str, destination: Path, args: argparse.Namespace) -> None:
    run(
        [
            "curl",
            "-fsSL",
            "--retry",
            "3",
            "--connect-timeout",
            "15",
            "--max-time",
            "600",
            "-o",
            str(destination),
            url,
        ],
        args=args,
        timeout=600,
    )


def validate_repo_file(content: str, repo: CoprRepo) -> None:
    if not content.startswith("[copr:") or "baseurl=" not in content:
        die(f"Downloaded COPR repo file for {repo.owner}/{repo.project} looks invalid.")


def write_copr_repos(args: argparse.Namespace, version: str) -> bool:
    repo_dir = Path("/etc/yum.repos.d")
    changed = False
    for repo in COPR_REPOS:
        destination = repo_dir / repo.filename
        url = repo.url(version)
        if args.dry_run:
            log(f"[dry-run] would write {destination} from {url}")
            changed = True
            continue
        content = fetch_text(url)
        validate_repo_file(content, repo)
        if destination.is_file() and destination.read_text(encoding="utf-8") == content:
            log(f"{destination} is current")
            continue
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as handle:
            handle.write(content)
            temporary = Path(handle.name)
        try:
            run(["install", "-m", "0644", str(temporary), str(destination)], args=args, sudo=True)
        finally:
            temporary.unlink(missing_ok=True)
        changed = True
    return changed


def phase1(args: argparse.Namespace) -> bool:
    require_silverblue()
    version = fedora_version()
    if not args.dry_run:
        ensure_sudo(args)

    status = ostree_status()
    if pending_deployment(status):
        if args.dry_run:
            warn("An rpm-ostree deployment is already pending; dry-run continues.")
        else:
            die("An rpm-ostree deployment is already pending. Reboot, then rerun.")

    repos_changed = write_copr_repos(args, version)

    booted = booted_deployment(status)
    removals = base_removals(booted)
    firefox = [
        package
        for package in FIREFOX_PACKAGES
        if rpm_installed(package) and package not in removals
    ]
    missing = [package for package in DESIRED_PACKAGES if not rpm_installed(package)]

    if repos_changed or missing or firefox:
        run(["rpm-ostree", "refresh-md"], args=args, sudo=True)

    if not missing and not firefox:
        log("Phase 1 is already complete.")
        return False

    if firefox:
        transaction = ["rpm-ostree", "override", "remove", *firefox]
        for package in missing:
            transaction.append(f"--install={package}")
    else:
        transaction = ["rpm-ostree", "install", "-y", *missing]

    log("rpm-ostree transaction:")
    log("  install: " + (", ".join(missing) if missing else "(none)"))
    log("  remove from base: " + (", ".join(firefox) if firefox else "(none)"))
    if not args.dry_run and not confirm("Apply this rpm-ostree transaction?", args):
        die("Cancelled.")

    run(transaction, args=args, sudo=True)
    if args.dry_run:
        log("Dry run: the transaction was not applied; a reboot would be required.")
    else:
        log("The rpm-ostree transaction created a new deployment.")
        log("Reboot, then rerun `python3 install.py` to continue with phase 2.")
    return True


def build_env() -> dict[str, str]:
    env = os.environ.copy()
    env["PATH"] = os.pathsep.join(
        [
            str(HOME / ".local/bin"),
            str(HOME / ".opencode/bin"),
            "/usr/local/bin",
            "/usr/bin",
            "/usr/sbin",
            "/bin",
            "/sbin",
        ]
    )
    return env


def check_tool_shadows() -> None:
    shadows: list[tuple[str, str]] = []
    for tool in ("gh", "uv", "eza", "starship", "bun", "rg", "node", "npm"):
        path = shutil.which(tool)
        if path and not path.startswith(("/usr/bin/", "/usr/sbin/", "/bin/", "/sbin/")):
            shadows.append((tool, path))
    if shadows:
        warn("These tools resolve outside the system directories and will shadow rpm-ostree packages:")
        for tool, path in shadows:
            warn(f"  {tool} -> {path}")
        warn("Remove the old copies (`python3 install.py --cleanup`) or open a new shell before relying on them.")


def ensure_phase1_complete(args: argparse.Namespace) -> None:
    missing = [package for package in DESIRED_PACKAGES if not rpm_installed(package)]
    if missing:
        message = "Phase 1 is incomplete; missing: " + ", ".join(missing)
        if args.dry_run:
            warn(message + " (dry-run continues)")
        else:
            die(message + ". Run `python3 install.py --phase 1`, reboot, then rerun.")
    status = ostree_status()
    if pending_deployment(status):
        if args.dry_run:
            warn("An rpm-ostree deployment is pending; dry-run continues.")
        else:
            die("An rpm-ostree deployment is pending. Reboot, then rerun.")
    if rpm_installed("firefox"):
        warn("Firefox is still installed; phase 1 may not be fully applied.")


def set_login_shell(args: argparse.Namespace) -> None:
    system_zsh = Path("/usr/bin/zsh")
    if system_zsh.is_file():
        zsh = str(system_zsh)
    elif args.dry_run:
        zsh = str(system_zsh)
        log("[dry-run] /usr/bin/zsh is not installed yet; preview assumes phase 1 installs it")
    else:
        die("zsh is not installed at /usr/bin/zsh; phase 1 is incomplete.")

    shells = Path("/etc/shells")
    if args.dry_run:
        log(f"[dry-run] would add {zsh} to {shells} if missing")
    else:
        entries = shells.read_text(encoding="utf-8").splitlines()
        if zsh not in entries:
            ensure_sudo(args)
            run(
                ["tee", "-a", str(shells)],
                args=args,
                sudo=True,
                input_text=f"{zsh}\n",
            )

    current = pwd.getpwuid(os.getuid()).pw_shell
    if current == zsh:
        log("Login shell is already zsh.")
        return

    proc = run(["chsh", "-s", zsh], args=args, check=False)
    if proc.returncode != 0:
        warn(f"Could not change the login shell. Run `chsh -s {zsh}` manually.")


def install_opencode(args: argparse.Namespace) -> None:
    binary = HOME / ".opencode/bin/opencode"
    if binary.is_file():
        log(f"OpenCode is already installed at {binary}")
        return
    if args.dry_run:
        log(f"[dry-run] would download and run {OPENCODE_INSTALL_URL}")
        return

    with tempfile.NamedTemporaryFile("w", suffix=".sh", delete=False) as handle:
        temporary = Path(handle.name)
    try:
        download_file(OPENCODE_INSTALL_URL, temporary, args)
        if not temporary.read_text(encoding="utf-8", errors="replace").startswith("#!"):
            die("Downloaded OpenCode installer does not look like a shell script.")
        run(["bash", str(temporary), "--no-modify-path"], args=args)
    finally:
        temporary.unlink(missing_ok=True)

    if not binary.is_file():
        die(f"OpenCode installer did not create {binary}")


def install_playwright(args: argparse.Namespace, env: dict[str, str]) -> None:
    if not shutil.which("npx", path=env.get("PATH")):
        if args.dry_run:
            log("[dry-run] npx is not available on the system PATH; would skip the Playwright browser")
            return
        die("npx is required. Node/npm should come from the Silverblue base image.")
    run(PLAYWRIGHT_INSTALL, args=args, env=env, timeout=1800)
    if not args.dry_run:
        cache = HOME / ".cache/ms-playwright"
        if not any(cache.glob("chromium*")):
            warn(f"Playwright did not leave a Chromium build in {cache}.")


def remove_old_opencode_symlinks(args: argparse.Namespace) -> None:
    base = HOME / ".config/opencode"

    def old_link(path: Path) -> bool:
        if not path.is_symlink():
            return False
        try:
            return "/components/opencode/" in os.readlink(path)
        except OSError:
            return False

    if old_link(base):
        target = os.readlink(base)
        if args.dry_run:
            log(f"[dry-run] would remove old symlink {base} -> {target}")
        else:
            base.unlink()
            base.mkdir(parents=True, exist_ok=True)
            log(f"Removed old OpenCode symlink {base}")

    for path in (base / "themes", base / "opencode.json", base / "themes/vague.json"):
        if old_link(path):
            target = os.readlink(path)
            if args.dry_run:
                log(f"[dry-run] would remove old symlink {path} -> {target}")
            else:
                path.unlink()
                log(f"Removed old OpenCode symlink {path}")


def stow_configs(args: argparse.Namespace) -> None:
    if not shutil.which("stow"):
        if args.dry_run:
            log("[dry-run] stow is not installed; would skip stowing")
            return
        die("stow is not installed; phase 1 is incomplete.")

    remove_old_opencode_symlinks(args)
    directories = [
        HOME / ".config/mitos",
        HOME / ".config/opencode/themes",
        HOME / ".local/bin",
    ]
    if args.dry_run:
        for directory in directories:
            log(f"[dry-run] would create {directory}")
        log(f"[dry-run] would run stow -n -v -t {HOME} . in {REPO_ROOT}")
        log(f"[dry-run] would run stow -v -t {HOME} . in {REPO_ROOT}")
        return

    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
    preview = run(
        ["stow", "-n", "-v", "-t", str(HOME), "."],
        args=args,
        cwd=REPO_ROOT,
        capture=True,
        check=False,
    )
    combined = (preview.stdout or "") + (preview.stderr or "")
    conflicts = any(
        line.startswith(("CONFLICT", "WARNING!")) for line in combined.splitlines()
    )
    if preview.returncode != 0 or conflicts:
        log(combined.strip())
        die("stow reported conflicts. Move the conflicting files aside and rerun.")
    run(["stow", "-v", "-t", str(HOME), "."], args=args, cwd=REPO_ROOT)


def install_antidote(args: argparse.Namespace) -> None:
    marker = ANTIDOTE_DIR / "antidote.zsh"
    if marker.is_file():
        log("Antidote is already installed.")
        return
    if ANTIDOTE_DIR.exists() and (not ANTIDOTE_DIR.is_dir() or any(ANTIDOTE_DIR.iterdir())):
        die(f"{ANTIDOTE_DIR} exists but does not contain antidote.zsh; move it aside.")
    if args.dry_run:
        log(f"[dry-run] would clone {ANTIDOTE_REPO} to {ANTIDOTE_DIR}")
        return
    ANTIDOTE_DIR.parent.mkdir(parents=True, exist_ok=True)
    run(["git", "clone", "--depth=1", ANTIDOTE_REPO, str(ANTIDOTE_DIR)], args=args)


def install_mitos(args: argparse.Namespace) -> None:
    binary = HOME / ".local/bin/ms"
    if binary.exists():
        log(f"Mitos is already installed at {binary}")
        return
    if args.dry_run:
        log(f"[dry-run] would download and run {MITOS_INSTALL_URL}")
        return

    with tempfile.NamedTemporaryFile("w", suffix=".sh", delete=False) as handle:
        temporary = Path(handle.name)
    try:
        download_file(MITOS_INSTALL_URL, temporary, args)
        if not temporary.read_text(encoding="utf-8", errors="replace").startswith("#!"):
            die("Downloaded Mitos installer does not look like a shell script.")
        run(["sh", str(temporary)], args=args)
    finally:
        temporary.unlink(missing_ok=True)

    if not binary.exists():
        die(f"Mitos installer did not create {binary}")


def install_python_tools(args: argparse.Namespace) -> None:
    for tool in UV_TOOLS:
        run(["uv", "tool", "install", tool], args=args, timeout=600)


def install_html_css_tools(args: argparse.Namespace) -> None:
    if not shutil.which("npm"):
        if args.dry_run:
            log("[dry-run] npm is not available; would skip the HTML/CSS language servers")
        else:
            warn("npm is not available; skipping the HTML/CSS language servers.")
        return
    run(
        ["npm", "install", "-g", "--prefix", str(HOME / ".local"), HTML_CSS_PACKAGE],
        args=args,
        timeout=900,
    )


def validate_ghostty(args: argparse.Namespace) -> None:
    if not shutil.which("ghostty"):
        if args.dry_run:
            log("[dry-run] ghostty is not installed; would skip validation")
        else:
            warn("ghostty is not installed; skipping validation.")
        return

    proc = run(["ghostty", "+validate-config"], args=args, check=False)
    if proc.returncode != 0:
        warn("Ghostty config validation failed.")

    themes = run(
        ["ghostty", "+list-themes"],
        args=args,
        capture=True,
        check=False,
    )
    if not args.dry_run and "vague" not in ((themes.stdout or "") + (themes.stderr or "")).lower():
        warn("Ghostty theme list does not include vague.")


def refresh_fonts_and_desktop(args: argparse.Namespace) -> None:
    if shutil.which("fc-cache"):
        run(["fc-cache", "-f"], args=args, check=False)

    if args.no_desktop:
        log("Skipping desktop settings (--no-desktop).")
        return

    if not shutil.which("gsettings"):
        if args.dry_run:
            log("[dry-run] gsettings is not available; would skip desktop settings")
        else:
            warn("gsettings is not available; skipping desktop settings.")
        return

    desktop = os.environ.get("XDG_CURRENT_DESKTOP", "")
    if desktop and "GNOME" not in desktop.upper():
        warn(f"XDG_CURRENT_DESKTOP is {desktop!r}; skipping GNOME settings.")
        return

    settings = [
        ("org.gnome.desktop.interface", "font-name", "0xProto Nerd Font Mono 11"),
        ("org.gnome.desktop.interface", "document-font-name", "0xProto Nerd Font Mono 12"),
        ("org.gnome.desktop.interface", "monospace-font-name", "0xProto Nerd Font Mono 11"),
        ("org.gnome.desktop.wm.preferences", "titlebar-uses-system-font", "false"),
        ("org.gnome.desktop.wm.preferences", "titlebar-font", "0xProto Nerd Font Mono Bold 11"),
        ("org.gnome.desktop.wm.preferences", "button-layout", "appmenu:minimize,maximize,close"),
    ]
    for schema, key, value in settings:
        run(["gsettings", "set", schema, key, value], args=args, check=False)

    if shutil.which("nautilus"):
        run(["nautilus", "-q"], args=args, check=False)

    helium = Path("/usr/share/applications/helium.desktop")
    if helium.is_file() and shutil.which("xdg-settings"):
        run(
            ["xdg-settings", "set", "default-web-browser", "helium.desktop"],
            args=args,
            check=False,
        )
    elif not args.dry_run:
        warn("Helium desktop file not found; set the default browser manually.")


def restore_ssh_key(args: argparse.Namespace) -> None:
    if not args.ssh_key:
        log("Skipping SSH key restore (use --ssh-key PATH).")
        return
    source = Path(args.ssh_key).expanduser()
    if not source.is_file():
        die(f"SSH key not found: {source}")

    destination = HOME / ".ssh/id_ed25519"
    if destination.exists():
        warn(f"{destination} already exists; not overwriting.")
        return
    if destination.parent.exists() and not destination.parent.is_dir():
        die(f"{destination.parent} exists and is not a directory.")
    if args.dry_run:
        log(f"[dry-run] would copy {source} to {destination} and chmod 600")
        return

    destination.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    shutil.copyfile(source, destination)
    os.chmod(destination, 0o600)
    os.chmod(destination.parent, 0o700)
    log(f"Restored SSH key to {destination}")


def cleanup(args: argparse.Namespace) -> None:
    if not args.cleanup:
        log("Skipping cleanup (pass --cleanup to remove old user-level copies).")
        return
    if not args.dry_run and not confirm(
        "Remove old user-level gh/uv/starship, ~/.bun, and ~/.local/share/mise?", args
    ):
        warn("Cleanup cancelled.")
        return

    for path in (
        HOME / ".local/bin/gh",
        HOME / ".local/bin/uv",
        HOME / ".local/bin/starship",
    ):
        if path.is_file() or path.is_symlink():
            if args.dry_run:
                log(f"[dry-run] would remove {path}")
            else:
                try:
                    path.unlink()
                    log(f"Removed {path}")
                except OSError as exc:
                    warn(f"Could not remove {path}: {exc}")

    for path in (HOME / ".bun", HOME / ".local/share/mise"):
        if path.exists() or path.is_symlink():
            if args.dry_run:
                log(f"[dry-run] would remove {path}")
            elif path.is_symlink():
                try:
                    path.unlink()
                    log(f"Removed {path}")
                except OSError as exc:
                    warn(f"Could not remove {path}: {exc}")
            else:
                try:
                    shutil.rmtree(path)
                    log(f"Removed {path}")
                except OSError as exc:
                    warn(f"Could not remove {path}: {exc}")

    log("To remove old rpm-ostree layers, run and reboot:")
    log("  sudo rpm-ostree uninstall brave-browser go vala vim-enhanced")


def validate(args: argparse.Namespace, env: dict[str, str]) -> None:
    failures: list[str] = []

    def check(
        label: str,
        cmd: Sequence[str],
        *,
        cwd: Path | None = None,
        timeout: int | None = None,
        expect: Sequence[str] = (),
    ) -> None:
        proc = run(
            cmd,
            args=args,
            capture=True,
            check=False,
            cwd=cwd,
            env=env,
            timeout=timeout,
        )
        output = ((proc.stdout or "") + (proc.stderr or "")).lower()
        ok = proc.returncode == 0
        if ok and any(needle.lower() not in output for needle in expect):
            ok = False
        if ok and "conflict" in output:
            ok = False
        if ok:
            log(f"PASS: {label}")
        else:
            warn(f"FAIL: {label}")
            failures.append(label)

    check("uv", ["uv", "--version"])
    check("eza", ["eza", "--version"])
    check("starship", ["starship", "--version"])
    check("gh", ["gh", "--version"])
    check("bun", ["bun", "--version"])
    check("node", ["node", "--version"])
    check("npm", ["npm", "--version"])
    check("ripgrep", ["rg", "--version"])
    check("OpenCode", ["opencode", "--version"], timeout=60)
    check(
        "OpenCode Playwright MCP",
        ["opencode", "mcp", "list"],
        timeout=300,
        expect=("playwright", "connected"),
    )
    check("stow", ["stow", "-n", "-v", "-t", str(HOME), "."], cwd=REPO_ROOT, timeout=60)
    check(
        "zsh ZDOTDIR",
        ["zsh", "-c", 'printf %s "$ZDOTDIR"'],
        expect=(".config/zsh",),
        timeout=30,
    )
    check("Mitos", ["ms", "--version"], timeout=60)
    check("ty", ["ty", "--version"], timeout=60)
    check("ruff", ["ruff", "--version"], timeout=60)
    check(
        "Mitos Python",
        ["ms", "--health", "python", "--summary"],
        timeout=120,
        expect=("ty", "ruff", "formatter"),
    )
    check(
        "Mitos HTML",
        ["ms", "--health", "html", "--summary"],
        expect=("vscode-html-language-server",),
        timeout=120,
    )
    check(
        "Mitos CSS",
        ["ms", "--health", "css", "--summary"],
        expect=("vscode-css-language-server",),
        timeout=120,
    )
    check("Ghostty config", ["ghostty", "+validate-config"], timeout=60)
    check("Ghostty theme", ["ghostty", "+list-themes"], expect=("vague",), timeout=60)

    for relative in (
        ".config/mitos/config.toml",
        ".config/mitos/languages.toml",
        ".config/mitos/themes/vague.toml",
        ".config/opencode/opencode.json",
        ".config/opencode/cli.json",
        ".config/opencode/themes/vague.json",
    ):
        path = HOME / relative
        if path.is_file():
            log(f"PASS: {relative}")
        else:
            warn(f"FAIL: {relative} is missing")
            failures.append(relative)

    for relative in (
        ".config/opencode/opencode.json",
        ".config/opencode/cli.json",
        ".config/opencode/themes/vague.json",
    ):
        path = HOME / relative
        if not path.is_file():
            continue
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            warn(f"FAIL: {relative} is not valid JSON")
            failures.append(f"{relative} JSON")

    if failures:
        die("Validation failed: " + ", ".join(failures))
    log("Validation passed.")


def phase2(args: argparse.Namespace) -> None:
    require_silverblue()
    ensure_phase1_complete(args)
    check_tool_shadows()
    env = build_env()

    restore_ssh_key(args)
    set_login_shell(args)
    install_opencode(args)
    install_playwright(args, env)
    install_mitos(args)
    install_python_tools(args)
    install_html_css_tools(args)
    stow_configs(args)
    install_antidote(args)
    validate_ghostty(args)
    refresh_fonts_and_desktop(args)
    cleanup(args)

    if args.dry_run:
        log("Dry run complete; no changes were made.")
    else:
        validate(args, env)
        log("Phase 2 complete. Log out and back in for the shell change.")
        log("Run `opencode` and `/connect` to add a provider.")
        log("Run `gh auth login` once if you use GitHub from the CLI.")


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Automate the Fedora Silverblue setup from SILVERBLUE.md.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--phase",
        choices=("auto", "1", "2"),
        default="auto",
        help="Run one phase; auto stops after phase 1 so you can reboot.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print commands without downloading, writing, or changing the system.",
    )
    parser.add_argument("--yes", action="store_true", help="Do not prompt for confirmation.")
    parser.add_argument(
        "--cleanup",
        action="store_true",
        help="Remove old user-level gh/uv/starship, ~/.bun, and mise trees.",
    )
    parser.add_argument(
        "--no-desktop",
        action="store_true",
        dest="no_desktop",
        help="Skip GNOME font/window-button and Helium default-browser settings.",
    )
    parser.add_argument(
        "--ssh-key",
        metavar="PATH",
        help="Copy this private key to ~/.ssh/id_ed25519 with mode 600.",
    )
    parser.add_argument("--verbose", action="store_true", help="Enable debug logging.")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    if os.geteuid() == 0:
        print("Do not run install.py as root; it uses sudo for privileged steps.", file=sys.stderr)
        return 1

    setup_logging(args)
    log("Repo: %s", REPO_ROOT)
    try:
        require_silverblue()
        if args.phase == "auto":
            phase = 1 if phase1_needed(args) else 2
        else:
            phase = int(args.phase)

        if phase == 1:
            changed = phase1(args)
            if changed:
                log("Reboot required. After reboot, rerun `python3 install.py`.")
                return 0
            if args.phase == "1":
                log("Phase 1 is already complete.")
                return 0

        phase2(args)
        return 0
    except InstallError as exc:
        logging.error("%s", exc)
        return 1
    except KeyboardInterrupt:
        logging.error("Interrupted.")
        return 130


if __name__ == "__main__":
    raise SystemExit(main())

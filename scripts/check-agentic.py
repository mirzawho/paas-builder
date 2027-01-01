"""Validate the portable agent inventory, adapters, privacy rules and CI wiring."""
import ast
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tomllib

import yaml

ROOT = Path(__file__).resolve().parents[1]
ROLES = {"planner", "implementer", "reviewer", "verifier"}
SKILLS = {
    "api-design", "architecture", "code-review", "debugging", "github-task",
    "go-development", "kubernetes-operator", "readme-writing", "release",
    "security-review", "setup-tooling", "technical-writing", "testing",
}


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise ValueError(reason)


def frontmatter(path: Path) -> dict:
    text = path.read_text()
    require(text.startswith("---\n"), f"{path}: missing YAML frontmatter")
    parts = text.split("---", 2)
    require(len(parts) == 3, f"{path}: incomplete frontmatter")
    data = yaml.safe_load(parts[1])
    require(isinstance(data, dict), f"{path}: invalid frontmatter")
    return data


def check() -> None:
    os.chdir(ROOT)
    tracked = set(filter(None, subprocess.check_output(
        ["git", "ls-files", "-z"], text=True).split("\0")))
    require({p.stem for p in (ROOT / ".agents/roles").glob("*.md")} == ROLES,
            "canonical role inventory changed")
    actual_skills = {p.parent.name for p in (ROOT / ".agents/skills").glob("*/SKILL.md")}
    require(actual_skills == SKILLS, "canonical skill inventory changed")
    for name in sorted(SKILLS):
        path = ROOT / f".agents/skills/{name}/SKILL.md"
        data = frontmatter(path)
        require(data.get("name") == name and bool(data.get("description")), f"invalid skill {name}")
        require(path.relative_to(ROOT).as_posix() in tracked, f"untracked skill {name}")
        link = ROOT / f".claude/skills/{name}"
        require(link.is_symlink() and os.readlink(link) == f"../../.agents/skills/{name}"
                and link.resolve() == path.parent.resolve(), f"broken discovery link {name}")
        require(link.relative_to(ROOT).as_posix() in tracked, f"untracked discovery link {name}")
    for role in sorted(ROLES):
        for prefix, suffix in ((".claude", "md"), (".codex", "toml"), (".opencode", "md")):
            path = ROOT / f"{prefix}/agents/{role}.{suffix}"
            require(path.relative_to(ROOT).as_posix() in tracked, f"untracked adapter {path}")
            text = path.read_text()
            require("AGENTS.md" in text and f".agents/roles/{role}.md" in text,
                    f"adapter does not use canonical instructions: {path}")
            data = tomllib.loads(text) if suffix == "toml" else frontmatter(path)
            if prefix != ".opencode":
                require(data.get("name") == role, f"adapter identity differs: {path}")
            if prefix == ".claude" and role in {"planner", "reviewer", "verifier"}:
                tools = {tool.strip() for tool in data["tools"].split(",")}
                forbidden = {"Edit", "Write"} | ({"Bash"} if role != "verifier" else set())
                require(not (tools & forbidden), f"write tools in restricted role: {path}")
            if prefix == ".opencode":
                denied = {rule["action"] for rule in data["permissions"]
                          if rule.get("effect") == "deny" and rule.get("resource") == "*"}
                expected = {"subagent"}
                if role != "implementer":
                    expected.add("edit")
                if role in {"planner", "reviewer"}:
                    expected.add("shell")
                require(expected <= denied, f"missing native role restrictions: {path}")
    require((ROOT / "CLAUDE.md").read_text().strip() == "@AGENTS.md", "Claude import diverged")
    for name in tracked:
        path = ROOT / name
        if path.suffix in {".yml", ".yaml"}:
            yaml.safe_load(path.read_text())
        elif path.suffix == ".toml":
            tomllib.loads(path.read_text())
        elif path.suffix == ".py":
            ast.parse(path.read_text(), filename=name)
    private = [".agents/state/session.json", ".agents-private/authorization.md", ".codex/config.toml",
               ".claude/settings.local.json", ".opencode/local.json", "AGENTS.override.md",
               "CLAUDE.local.md", ".env", "kubeconfig", ".tools/bin/gopls", ".mcp.json"]
    ignored = subprocess.run(["git", "check-ignore", "--no-index", "--stdin"],
                             input="\n".join(private)+"\n", capture_output=True, text=True, check=False)
    require(ignored.returncode == 0 and set(ignored.stdout.splitlines()) == set(private),
            "private/session/tool files are not completely ignored")
    require(not (tracked & set(private)), "private state is tracked")
    require(not any(p.startswith("modules/operator/") for p in tracked), "Operator source imported")
    require(not any(p.startswith(".github/workflows/operator-") for p in tracked),
            "Operator publication workflow imported")
    for name in ["scripts/check-pr.py", ".agents/skills/github-task/SKILL.md"]:
        require("mirzawho/paas-engine" not in (ROOT/name).read_text(), f"upstream mutation target: {name}")
    config = (ROOT/"scripts/check-pr.py").read_text()
    digest = hashlib.sha256((ROOT/".github/workflows/ci.yml").read_bytes()).hexdigest()
    require(f'WORKFLOW_DIGEST = "{digest}"' in config, "CI bytes differ from the pinned PR check")
    require('REPO = "repos/mirzawho/paas-builder"' in config and 'REPOSITORY = 1519839337' in config,
            "wrong destination repository identity")
    workflow = yaml.safe_load((ROOT/".github/workflows/ci.yml").read_text())
    require(workflow["permissions"] == {"contents": "read"}, "CI must be read-only")
    events = workflow.get("on", workflow.get(True))
    require(isinstance(events, dict) and set(events) == {"pull_request"}, "unexpected CI trigger")
    for job in workflow["jobs"].values():
        for step in job["steps"]:
            if "uses" in step:
                require(bool(re.fullmatch(r"[^@]+@[0-9a-f]{40}", step["uses"])), "unpinned CI action")
    provenance = json.loads((ROOT/"scripts/agentic-upstream.json").read_text())
    require(provenance["repository"] == "mirzawho/paas-engine" and
            bool(re.fullmatch(r"[0-9a-f]{64}", provenance["revision"])), "invalid source provenance")
    for entry in provenance["files"]:
        require(entry["path"] in tracked, f"missing imported path: {entry['path']}")
        require(bool(re.fullmatch(r"[0-9a-f]{64}", entry["source_sha256"])), "invalid source checksum")
    print(f"Validated {len(SKILLS)} skills, {len(ROLES)} roles, 12 adapters, 13 symlinks, privacy and CI")


if __name__ == "__main__":
    try:
        check()
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as exc:
        raise SystemExit(f"Agentic validation failed: {exc}") from exc

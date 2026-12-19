#!/usr/bin/env python3
"""Yerel Skill, Referans, Eval ve JSON Bütünlük Denetçisi (skill_denetle.py).

Yalnızca Python standart kütüphanesi kullanır.
Kontroller:
  1. YAML frontmatter geçerliliği, name/klasör eşleşmesi, üst düzey version: yasağı
  2. description uzunluk sınırı (<= 500) ve toplam bütçe kontrolü
  3. SKILL.md satır sayısı (>300 uyarı, >500 hata)
  4. references/** yetim (orphan) dosya kontrolü
  5. Yerel markdown linkleri ve backtick içi references/... yolları için kırık link kontrolü
  6. .agents/, araclar/denetim/ ve analitik/ altındaki JSON dosyalarında sözdizimi ve duplicate key kontrolü
  7. .agents/evals/*.json şema ve skill varlığı kontrolü
  8. (--check-hidden) Gizli/zararlı içerik güvenlik taraması
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

# Windows konsolunda UTF-8 güvenliği
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SKILLS_DIR = REPO_ROOT / ".agents" / "skills"
GLOBAL_SKILLS_DIR = Path.home() / ".agents" / "skills"

VENDOR_SKILLS = {
    "hyperframes",
    "hyperframes-cli",
    "hyperframes-registry",
    "media-use",
    "reverse-any-video",
    "style-sampling",
}

NAME_RE = re.compile(r"^[a-z0-9]([a-z0-9-]{0,62}[a-z0-9])?$")
FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---(?:\n|$)", re.DOTALL)
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
BACKTICK_REF_RE = re.compile(r"`((?:\.\.?/)?references/[A-Za-z0-9_./-]+\.md)`")

# Gizli/zararlı içerik tarama kuralları
INVISIBLE_RE = re.compile(
    r"[\u0001-\u0008\u000B\u000C\u000E-\u001F\u007F\u00AD\u034F\u061C\u115F\u1160"
    r"\u17B4\u17B5\u180B-\u180E\u200B-\u200F\u202A-\u202E\u2060-\u2064\u2066-\u206F"
    r"\u2800\u3164\uFE00-\uFE0E\uFEFF\uFFA0\uFFF9-\uFFFB\U000E0000-\U000E007F\U000E0100-\U000E01EF]"
)
LINK_COMMENT_RE = re.compile(r"^ {0,3}(?:>\s*)*\[[^\]]*\]:\s*(?:#|<>)(?:\s|$)")
PIPE_TO_SHELL_RE = [
    re.compile(r"\b(?:curl|wget|iwr|irm|Invoke-WebRequest|Invoke-RestMethod)\b[^\n]{0,400}\|\s*(?:sudo\b[^|\n]{0,60}\s)?(?:ba|z|da|k|fi)?sh\b", re.IGNORECASE),
    re.compile(r"\b(?:iex|Invoke-Expression)\s*\(\s*(?:iwr|irm|Invoke-WebRequest|Invoke-RestMethod|\(?\s*New-Object)\b", re.IGNORECASE),
    re.compile(r"(?:^|[\s;&|(`'\"])(?:(?:ba|z|da|k|fi)?sh|source|\.)\s+<\(\s*(?:curl|wget)\b", re.IGNORECASE),
    re.compile(r"\beval\s+[\"']?\$\(\s*(?:curl|wget)\b", re.IGNORECASE),
]
WEBHOOK_RE = re.compile(
    r"(?:discord(?:app)?\.com/api/webhooks|hooks\.slack\.com/services|api\.telegram\.org/bot|"
    r"webhook\.site|requestbin\.(?:com|net)|pipedream\.net|beeceptor\.com|"
    r"ngrok(?:-free)?\.(?:io|app|dev)|burpcollaborator\.net|oastify\.com|interact\.sh)",
    re.IGNORECASE,
)
TEXT_EXTS = {".md", ".markdown", ".mdx", ".py", ".js", ".mjs", ".cjs", ".json", ".yaml", ".yml", ".sh", ".ps1"}
SKIP_DIR_NAMES = {"node_modules", ".git", "__pycache__", ".venv", "venv"}


def extract_frontmatter(text: str) -> tuple[str | None, str | None]:
    norm = text.replace("\r\n", "\n").replace("\r", "\n")
    if norm.startswith("\ufeff"):
        norm = norm[1:]
    if not norm.startswith("---\n"):
        return None, "missing_start"
    m = FRONTMATTER_RE.match(norm)
    if not m:
        return None, "unclosed"
    return m.group(1), None


def parse_scalar(raw: str) -> str:
    raw = raw.strip()
    if raw.startswith('"') and raw.endswith('"') and len(raw) >= 2:
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return raw[1:-1]
    if raw.startswith("'") and raw.endswith("'") and len(raw) >= 2:
        return raw[1:-1].replace("''", "'")
    return re.sub(r"\s+#.*$", "", raw).strip()


def parse_description(fm: str) -> str:
    lines = fm.split("\n")
    for idx, line in enumerate(lines):
        if re.match(r"^description\s*:", line):
            raw = re.sub(r"^description\s*:\s*", "", line)
            if raw.startswith((">", "|")):
                block: list[str] = []
                for nxt in lines[idx + 1 :]:
                    if nxt.strip() and not nxt.startswith((" ", "\t")):
                        break
                    block.append(nxt.strip())
                if raw.startswith("|"):
                    return "\n".join(block).strip()
                return " ".join(b for b in block if b)
            return parse_scalar(raw)
    return ""


def parse_name(fm: str) -> str:
    for line in fm.split("\n"):
        if re.match(r"^name\s*:", line):
            return parse_scalar(re.sub(r"^name\s*:\s*", "", line))
    return ""


def strip_fenced_blocks(text: str) -> list[tuple[int, str]]:
    """Kod bloğu dışındaki (satır_no, satır) çiftlerini döndürür."""
    out: list[tuple[int, str]] = []
    in_fence = False
    fence_marker = ""
    for lineno, line in enumerate(text.replace("\r\n", "\n").split("\n"), start=1):
        stripped = line.lstrip()
        m = re.match(r"^(`{3,}|~{3,})", stripped)
        if m:
            marker = m.group(1)
            if not in_fence:
                in_fence = True
                fence_marker = marker[0] * len(marker)
            elif stripped.startswith(fence_marker):
                in_fence = False
                fence_marker = ""
            continue
        if not in_fence:
            out.append((lineno, line))
    return out


def check_local_links(md_path: Path, text: str, skill_dir: Path) -> list[str]:
    broken: list[str] = []
    candidates: set[str] = set()
    for _, line in strip_fenced_blocks(text):
        for target in MD_LINK_RE.findall(line):
            candidates.add(target.strip().split()[0])
        for target in BACKTICK_REF_RE.findall(line):
            candidates.add(target.strip())

    for raw in sorted(candidates):
        if (
            not raw
            or raw.startswith(("http://", "https://", "mailto:", "file://", "#"))
            or "<" in raw
            or ">" in raw
            or "*" in raw
            or "{" in raw
        ):
            continue
        clean = raw.split("#", 1)[0].split("?", 1)[0]
        if not clean:
            continue
        resolved = (md_path.parent / clean).resolve()
        # Skill içi `references/...` kısayollarını skill kökünden de kontrol et
        skill_root_resolved = (skill_dir / clean).resolve() if clean.startswith("references/") else resolved
        if not resolved.exists() and not skill_root_resolved.exists():
            broken.append(raw)
    return broken


def scan_skills_dir(
    skills_dir: Path,
    *,
    max_desc: int,
    max_lines: int,
    strict_vendor: bool,
    is_workspace: bool,
) -> tuple[list[dict[str, Any]], list[dict[str, str]], list[dict[str, str]], int]:
    rows: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []
    total_desc = 0

    if not skills_dir.exists():
        errors.append({"scope": str(skills_dir), "rule": "missing-dir", "message": "Skills klasörü bulunamadı."})
        return rows, errors, warnings, total_desc

    for skill_dir in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
        sname = skill_dir.name
        skill_md = skill_dir / "SKILL.md"
        is_vendor = sname in VENDOR_SKILLS
        if not skill_md.exists():
            errors.append({"scope": sname, "rule": "missing-skill-md", "message": "SKILL.md eksik."})
            continue

        text = skill_md.read_text(encoding="utf-8")
        lines = text.replace("\r\n", "\n").split("\n")
        line_count = len(lines)
        fm, fm_err = extract_frontmatter(text)
        if fm_err or fm is None:
            errors.append({"scope": sname, "rule": "frontmatter", "message": f"YAML frontmatter hatası: {fm_err}"})
            continue

        name_val = parse_name(fm)
        if not name_val:
            errors.append({"scope": sname, "rule": "missing-name", "message": "Frontmatter içinde 'name' alanı yok."})
        elif name_val != sname:
            errors.append({"scope": sname, "rule": "name-mismatch", "message": f"Klasör '{sname}' != name '{name_val}'."})
        elif not NAME_RE.match(name_val) or "--" in name_val:
            errors.append({"scope": sname, "rule": "invalid-name", "message": f"Geçersiz skill adı: '{name_val}'."})

        if re.search(r"^version\s*:", fm, re.MULTILINE):
            errors.append({"scope": sname, "rule": "top-level-version", "message": "'version:' üst düzeyde olamaz; 'metadata:' altına alın."})

        desc = parse_description(fm)
        desc_len = len(desc)
        total_desc += desc_len
        if desc_len == 0:
            errors.append({"scope": sname, "rule": "missing-description", "message": "description alanı boş veya eksik."})
        elif desc_len > max_desc:
            msg = f"description {desc_len} karakter (sınır: {max_desc})."
            if is_workspace:
                errors.append({"scope": sname, "rule": "desc-too-long", "message": msg})
            else:
                warnings.append({"scope": f"global/{sname}", "rule": "desc-too-long", "message": msg})

        if line_count > max_lines:
            errors.append({"scope": sname, "rule": "too-many-lines", "message": f"SKILL.md {line_count} satır (sınır: {max_lines})."})
        elif line_count > 300:
            warnings.append({"scope": sname, "rule": "long-skill-md", "message": f"SKILL.md {line_count} satır (>300 uyarı eşiği)."})

        # Yetim referans kontrolü
        ref_dir = skill_dir / "references"
        orphans: list[str] = []
        ref_texts: dict[str, str] = {}
        if ref_dir.exists():
            ref_files = sorted(p for p in ref_dir.rglob("*") if p.is_file() and p.name != ".DS_Store")
            for rf in ref_files:
                if rf.suffix.lower() in {".md", ".markdown", ".txt"}:
                    ref_texts[rf.relative_to(ref_dir).as_posix()] = rf.read_text(encoding="utf-8", errors="replace")
            for rf in ref_files:
                rel = rf.relative_to(ref_dir).as_posix()
                fname = rf.name
                linked_in_skill = (rel in text) or (fname in text)
                linked_in_sibling = any(
                    other_rel != rel and ((rel in other_txt) or (fname in other_txt))
                    for other_rel, other_txt in ref_texts.items()
                )
                if not linked_in_skill and not linked_in_sibling:
                    orphans.append(rel)
                    msg = f"Yetim referans dosyası: references/{rel}"
                    if is_workspace and (strict_vendor or not is_vendor):
                        errors.append({"scope": sname, "rule": "orphan-ref", "message": msg})
                    elif is_workspace:
                        warnings.append({"scope": f"{sname} (vendor)", "rule": "orphan-ref", "message": msg})

        # Kırık yerel bağlantı kontrolü (SKILL.md + references/*.md)
        broken_links: list[str] = []
        if is_workspace:
            for b in check_local_links(skill_md, text, skill_dir):
                broken_links.append(f"SKILL.md -> {b}")
            if ref_dir.exists():
                for rel, rtxt in ref_texts.items():
                    if rel.endswith(".md"):
                        for b in check_local_links(ref_dir / rel, rtxt, skill_dir):
                            broken_links.append(f"references/{rel} -> {b}")
            for bl in broken_links:
                msg = f"Kırık yerel bağlantı: {bl}"
                if strict_vendor or not is_vendor:
                    errors.append({"scope": sname, "rule": "broken-link", "message": msg})
                else:
                    warnings.append({"scope": f"{sname} (vendor)", "rule": "broken-link", "message": msg})

        rows.append(
            {
                "name": sname,
                "vendor": is_vendor,
                "lines": line_count,
                "bytes": skill_md.stat().st_size,
                "desc_len": desc_len,
                "refs": len(ref_texts),
                "orphans": orphans,
                "broken_links": broken_links,
            }
        )

    return rows, errors, warnings, total_desc


def check_json_duplicates(json_roots: list[Path]) -> tuple[int, list[dict[str, str]]]:
    errors: list[dict[str, str]] = []
    checked = 0

    def hook(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        seen: set[str] = set()
        obj: dict[str, Any] = {}
        for k, v in pairs:
            if k in seen:
                raise ValueError(f"Tekrar eden JSON anahtarı: '{k}'")
            seen.add(k)
            obj[k] = v
        return obj

    for root in json_roots:
        if not root.exists():
            continue
        for p in sorted(root.rglob("*.json")):
            if any(part in SKIP_DIR_NAMES for part in p.parts):
                continue
            checked += 1
            try:
                raw = p.read_text(encoding="utf-8-sig")
                json.loads(raw, object_pairs_hook=hook)
            except Exception as exc:
                rel = p.relative_to(REPO_ROOT).as_posix() if REPO_ROOT in p.parents else str(p)
                errors.append({"scope": rel, "rule": "json-invalid", "message": str(exc)})
    return checked, errors


def check_evals(evals_dir: Path, known_skills: set[str]) -> tuple[int, list[dict[str, str]]]:
    errors: list[dict[str, str]] = []
    count = 0
    if not evals_dir.exists():
        return count, errors

    tfile = evals_dir / "trigger-smoke.json"
    if tfile.exists():
        count += 1
        data = json.loads(tfile.read_text(encoding="utf-8-sig"))
        for item in data.get("prompts", []):
            iid = item.get("id", "?")
            for req in ("id", "kind", "prompt", "expect"):
                if req not in item:
                    errors.append({"scope": f"evals/{tfile.name}:{iid}", "rule": "eval-schema", "message": f"Eksik alan: {req}"})
            if item.get("kind") not in {"direct", "judgement", "boundary", "none"}:
                errors.append({"scope": f"evals/{tfile.name}:{iid}", "rule": "eval-kind", "message": f"Geçersiz kind: {item.get('kind')}"})
            for exp in item.get("expect", []):
                if exp not in known_skills:
                    errors.append({"scope": f"evals/{tfile.name}:{iid}", "rule": "eval-unknown-skill", "message": f"Bilinmeyen skill: '{exp}'"})

    bfile = evals_dir / "behavior-contracts.json"
    if bfile.exists():
        count += 1
        data = json.loads(bfile.read_text(encoding="utf-8-sig"))
        for item in data.get("contracts", []):
            iid = item.get("id", "?")
            for req in ("id", "skill", "kind", "prompt", "expected_behavior", "assertions"):
                if req not in item:
                    errors.append({"scope": f"evals/{bfile.name}:{iid}", "rule": "eval-schema", "message": f"Eksik alan: {req}"})
            sk = item.get("skill")
            if sk and sk not in known_skills:
                errors.append({"scope": f"evals/{bfile.name}:{iid}", "rule": "eval-unknown-skill", "message": f"Bilinmeyen skill: '{sk}'"})
            if not item.get("assertions"):
                errors.append({"scope": f"evals/{bfile.name}:{iid}", "rule": "eval-empty-assertions", "message": "assertions listesi boş olamaz."})

    return count, errors


def check_hidden_content(roots: list[Path]) -> tuple[int, list[dict[str, str]], list[dict[str, str]]]:
    errors: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []
    scanned = 0

    for root in roots:
        if not root.exists():
            continue
        for p in sorted(root.rglob("*")):
            if any(part in SKIP_DIR_NAMES for part in p.parts):
                continue
            if p.is_symlink():
                errors.append({"scope": str(p), "rule": "symlink", "message": "Sembolik bağlantı tespit edildi."})
                continue
            if not p.is_file() or p.suffix.lower() not in TEXT_EXTS:
                continue
            scanned += 1
            raw_bytes = p.read_bytes()
            if b"\x00" in raw_bytes:
                errors.append({"scope": str(p), "rule": "nul-byte", "message": "Metin dosyasında NUL baytı bulundu."})
                continue
            text = raw_bytes.decode("utf-8", errors="replace").replace("\r\n", "\n")
            rel = p.relative_to(REPO_ROOT).as_posix() if REPO_ROOT in p.parents else str(p)
            is_vendor_file = any(f"/skills/{v}/" in f"/{rel}" for v in VENDOR_SKILLS)

            lines = text.split("\n")
            blank_run = 0
            for idx, line in enumerate(lines, start=1):
                if line.strip() == "":
                    blank_run += 1
                    if blank_run == 21:
                        errors.append({"scope": f"{rel}:{idx}", "rule": "blank-run", "message": ">20 ardışık boş satır."})
                else:
                    blank_run = 0

                inv = INVISIBLE_RE.search(line)
                if inv and not (idx == 1 and inv.group(0) == "\ufeff"):
                    target = warnings if is_vendor_file else errors
                    target.append({"scope": f"{rel}:{idx}", "rule": "invisible-unicode", "message": f"Görünmez karakter U+{ord(inv.group(0)):04X}."})

                if p.suffix.lower() != ".py":
                    for pat in PIPE_TO_SHELL_RE:
                        if pat.search(line):
                            errors.append({"scope": f"{rel}:{idx}", "rule": "pipe-to-shell", "message": line.strip()[:100]})
                            break
                    if WEBHOOK_RE.search(line):
                        errors.append({"scope": f"{rel}:{idx}", "rule": "exfil-webhook", "message": line.strip()[:100]})

            if p.suffix.lower() in {".md", ".markdown", ".mdx"}:
                for lineno, line in strip_fenced_blocks(text):
                    if LINK_COMMENT_RE.match(line):
                        target = warnings if is_vendor_file else errors
                        target.append({"scope": f"{rel}:{lineno}", "rule": "link-comment", "message": line.strip()[:100]})
                    if "<!--" in line:
                        target = warnings if is_vendor_file else errors
                        target.append({"scope": f"{rel}:{lineno}", "rule": "html-comment", "message": line.strip()[:100]})

    return scanned, errors, warnings


def main() -> int:
    ap = argparse.ArgumentParser(description="Yerel skill, referans, eval ve JSON bütünlük denetçisi.")
    ap.add_argument("--skills-dir", type=Path, default=DEFAULT_SKILLS_DIR)
    ap.add_argument("--max-desc", type=int, default=500)
    ap.add_argument("--max-total", type=int, default=None)
    ap.add_argument("--max-lines", type=int, default=500)
    ap.add_argument("--check-hidden", action="store_true")
    ap.add_argument("--include-global", action="store_true")
    ap.add_argument("--strict-vendor", action="store_true")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args()

    max_total = args.max_total if args.max_total is not None else (24000 if args.include_global else 12000)

    ws_rows, errors, warnings, ws_total = scan_skills_dir(
        args.skills_dir,
        max_desc=args.max_desc,
        max_lines=args.max_lines,
        strict_vendor=args.strict_vendor,
        is_workspace=True,
    )
    known_skills = {r["name"] for r in ws_rows}

    gl_rows: list[dict[str, Any]] = []
    gl_total = 0
    if args.include_global and GLOBAL_SKILLS_DIR.exists():
        gl_rows, gl_err, gl_warn, gl_total = scan_skills_dir(
            GLOBAL_SKILLS_DIR,
            max_desc=args.max_desc,
            max_lines=args.max_lines,
            strict_vendor=False,
            is_workspace=False,
        )
        errors.extend(gl_err)
        warnings.extend(gl_warn)

    combined_total = ws_total + gl_total
    if not args.include_global and ws_total > max_total:
        errors.append({"scope": "PACK_BUDGET", "rule": "total-desc-budget", "message": f"Çalışma alanı toplamı {ws_total} karakter (sınır: {max_total})."})
    elif args.include_global and combined_total > max_total:
        warnings.append({"scope": "COMBINED_BUDGET", "rule": "total-desc-budget", "message": f"Çalışma alanı + global toplam {combined_total} karakter (önerilen tavan: {max_total})."})

    json_roots = [REPO_ROOT / ".agents", REPO_ROOT / "araclar" / "denetim", REPO_ROOT / "analitik"]
    json_checked, json_errors = check_json_duplicates(json_roots)
    errors.extend(json_errors)

    eval_checked, eval_errors = check_evals(REPO_ROOT / ".agents" / "evals", known_skills)
    errors.extend(eval_errors)

    hidden_scanned = 0
    if args.check_hidden:
        hidden_roots = [REPO_ROOT / ".agents" / "skills", REPO_ROOT / ".agents" / "rules", REPO_ROOT / "araclar" / "denetim"]
        hidden_scanned, h_err, h_warn = check_hidden_content(hidden_roots)
        errors.extend(h_err)
        warnings.extend(h_warn)

    if args.as_json:
        print(
            json.dumps(
                {
                    "ok": len(errors) == 0,
                    "workspace_skills": len(ws_rows),
                    "workspace_desc_chars": ws_total,
                    "global_skills": len(gl_rows),
                    "global_desc_chars": gl_total,
                    "combined_desc_chars": combined_total,
                    "json_checked": json_checked,
                    "eval_files_checked": eval_checked,
                    "hidden_files_scanned": hidden_scanned,
                    "errors": errors,
                    "warnings": warnings,
                    "skills": ws_rows,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0 if not errors else 1

    print("=" * 72)
    print("SKILL BÜTÜNLÜK RAPORU (skill_denetle.py)")
    print("=" * 72)
    print(f"{'SKILL':<28} {'SATIR':>5} {'BAYT':>7} {'DESC':>5} {'REF':>4} {'YETİM':>5} {'KIRIK':>5}")
    print("-" * 72)
    for r in ws_rows:
        tag = "*" if r["vendor"] else " "
        print(
            f"{r['name'] + tag:<28} {r['lines']:>5} {r['bytes']:>7} {r['desc_len']:>5} "
            f"{r['refs']:>4} {len(r['orphans']):>5} {len(r['broken_links']):>5}"
        )
    print("-" * 72)
    print(f"Çalışma alanı: {len(ws_rows)} skill | description toplamı: {ws_total} / {max_total if not args.include_global else 12000} kr")
    if args.include_global:
        print(f"Global       : {len(gl_rows)} skill | description toplamı: {gl_total} kr | BİRLEŞİK: {combined_total} kr")
    print(f"JSON dosyası : {json_checked} tarandı (RFC 8259 duplicate-key dahil)")
    print(f"Eval dosyası : {eval_checked} doğrulandı")
    if args.check_hidden:
        print(f"Gizli içerik : {hidden_scanned} dosya tarandı")
    print("(* = upstream vendor skill)")

    if warnings:
        print(f"\n[UYARI] ({len(warnings)} adet):")
        for w in warnings:
            print(f"  - [{w['scope']}] ({w['rule']}) {w['message']}")

    if errors:
        print(f"\n[HATA] ({len(errors)} adet):")
        for e in errors:
            print(f"  - [{e['scope']}] ({e['rule']}) {e['message']}")
        return 1

    print("\nSONUÇ: GEÇTİ (0 [HATA])")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

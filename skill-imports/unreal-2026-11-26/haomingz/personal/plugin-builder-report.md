# Plugin Builder Report (external repo → Kimi plugins → personal market)

- Source: https://github.com/haomingz/kimi-skills
- Market: personal
- Total plugins: 1
- Converted and truly usable (validate 0 errors + dependency check passed): 0
- Converted but dependencies unavailable (missing tool/script/service; reasons below): 0
- Converted but validate reported errors: 0
- Conversion failed: 1
- Registration plan (registration_plan, the input of register_converted.py): registerable 0, hold - rights review 0, hold - hooks/setup.sh 0, hold - dependencies unavailable 0, hold - validate errors 0, failed 1

Usability is judged by the personal-tab install path: structural validation (validate_plugin.py, aligned with kernel parseManifest and the daimon registration gate) + dependency check (check_plugin_deps.py, against this project's runtime built-in toolset, verifying that MCP server commands/packages/URLs, hook-referenced scripts, and MCP servers referenced by SKILL.md actually exist and are installable). The mcpServers restriction of the client's "install from file" (sideloading) is a constraint of sideloading itself and does not count against usability. Rights scan (rights_scan.py): plugins hitting license-context rights-restriction phrases (severity=high) or vendor/platform signals (severity=notice) go to the hold bucket; review this report and release them with register_converted.py --only. Suspected credential/secret files and out-of-bounds symlinks are skipped/rejected by source_guard.py before packaging.

## Registration results

Not run — this section is filled automatically after step 2, `register_converted.py <this directory>`: registration outcomes, failure reasons, registry reconciliation and plugin links.

## Global notes

- the repo has no recognizable plugin manifest, but the root has SKILL.md/skills/; wrapping the whole repo as a skill-only plugin

## Converted and usable


## Conversion failed

- **github-com-haomingz-kimi-skills**: source directory failed the source guard check: a single file exceeds 50MB; refusing to package: \\?\C:\Users\5B3B~1\AppData\Local\Temp\codex-plugin-convert-rtlm8hlx\github.com--haomingz--kimi-skills\skills\xlsx\scripts\Xlsx

---

Machine-readable details (same directory, for tools and agents, not a conversation deliverable): `conversion-report.json` (conversion data and registration_plan), `registration-report.json` (registration results and full links), `marketplace.orig` (static snapshot of the source market, frozen once generated).

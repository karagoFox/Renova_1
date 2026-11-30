# Plugin Builder Report (external repo → Kimi plugins → personal market)

- Source: https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin
- Market: personal
- Total plugins: 1
- Converted and truly usable (validate 0 errors + dependency check passed): 1
- Converted but dependencies unavailable (missing tool/script/service; reasons below): 0
- Converted but validate reported errors: 0
- Conversion failed: 0
- Registration plan (registration_plan, the input of register_converted.py): registerable 0, hold - rights review 0, hold - hooks/setup.sh 1, hold - dependencies unavailable 0, hold - validate errors 0, failed 0

Usability is judged by the personal-tab install path: structural validation (validate_plugin.py, aligned with kernel parseManifest and the daimon registration gate) + dependency check (check_plugin_deps.py, against this project's runtime built-in toolset, verifying that MCP server commands/packages/URLs, hook-referenced scripts, and MCP servers referenced by SKILL.md actually exist and are installable). The mcpServers restriction of the client's "install from file" (sideloading) is a constraint of sideloading itself and does not count against usability. Rights scan (rights_scan.py): plugins hitting license-context rights-restriction phrases (severity=high) or vendor/platform signals (severity=notice) go to the hold bucket; review this report and release them with register_converted.py --only. Suspected credential/secret files and out-of-bounds symlinks are skipped/rejected by source_guard.py before packaging.

## Registration results

- Registered at: 2026-11-26T23:52:22+0300
- Registration targets: 1
- Registered: 1
- Registration failed: 0
- hold - rights review (registered only after user review): 0
- hold - hooks/setup.sh (registered only after user review): 0
- hold - dependencies unavailable: 0
- Registry reconciliation: E:\Kimi-projects\daimon-share\daimon\plugin-market\personal now has 2 entries (1 registered this run, 1 pre-existing; marketplace.orig is not an entry)
- Plugin links: all 1 in registration-report.json next to this report under registered[].link; examples:
  - [unreal-engine-skills-for-claude-code](kimi-work://plugin?id=unreal-engine-skills-for-claude-code)

## Converted and usable

- **unreal-engine-skills-for-claude-code** ← repo-scan | components: skills, hooks | source dialect: claude | license: MIT
  - hook (auto-executed on session events): SessionStart → `bash ${CLAUDE_PLUGIN_ROOT}/hooks/unreal-context.sh`
  - added skills field ./skills/
  - hooks inlined from ./hooks/hooks.json
  - hooks not declared; inlined from ./hooks/hooks.json per the Claude convention

---

Machine-readable details (same directory, for tools and agents, not a conversation deliverable): `conversion-report.json` (conversion data and registration_plan), `registration-report.json` (registration results and full links), `marketplace.orig` (static snapshot of the source market, frozen once generated).

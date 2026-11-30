# Plugin Builder Report (external repo → Kimi plugins → personal market)

- Source: https://github.com/kevinpbuckley/unreal-engine-skills
- Market: personal
- Total plugins: 1
- Converted and truly usable (validate 0 errors + dependency check passed): 1
- Converted but dependencies unavailable (missing tool/script/service; reasons below): 0
- Converted but validate reported errors: 0
- Conversion failed: 0
- Registration plan (registration_plan, the input of register_converted.py): registerable 1, hold - rights review 0, hold - hooks/setup.sh 0, hold - dependencies unavailable 0, hold - validate errors 0, failed 0

Usability is judged by the personal-tab install path: structural validation (validate_plugin.py, aligned with kernel parseManifest and the daimon registration gate) + dependency check (check_plugin_deps.py, against this project's runtime built-in toolset, verifying that MCP server commands/packages/URLs, hook-referenced scripts, and MCP servers referenced by SKILL.md actually exist and are installable). The mcpServers restriction of the client's "install from file" (sideloading) is a constraint of sideloading itself and does not count against usability. Rights scan (rights_scan.py): plugins hitting license-context rights-restriction phrases (severity=high) or vendor/platform signals (severity=notice) go to the hold bucket; review this report and release them with register_converted.py --only. Suspected credential/secret files and out-of-bounds symlinks are skipped/rejected by source_guard.py before packaging.

## Registration results

- Registered at: 2026-11-26T23:34:42+0300
- Registration targets: 1
- Registered: 1
- Registration failed: 0
- hold - rights review (registered only after user review): 0
- hold - hooks/setup.sh (registered only after user review): 0
- hold - dependencies unavailable: 0
- Registry reconciliation: E:\Kimi-projects\daimon-share\daimon\plugin-market\personal now has 1 entries (1 registered this run, 0 pre-existing; marketplace.orig is not an entry)
- Plugin links: all 1 in registration-report.json next to this report under registered[].link; examples:
  - [github-com-kevinpbuckley-unreal-engine-skills](kimi-work://plugin?id=github-com-kevinpbuckley-unreal-engine-skills)

## Global notes

- the repo has no recognizable plugin manifest, but the root has SKILL.md/skills/; wrapping the whole repo as a skill-only plugin

## Converted and usable

- **github-com-kevinpbuckley-unreal-engine-skills** ← skill-only-fallback | components: skills | source dialect: skill-only | license: UNKNOWN | warnings: 1
  - no plugin manifest; wrapping with the skill-only fallback
  - name 'github.com--kevinpbuckley--unreal-engine-skills' normalized to 'github-com-kevinpbuckley-unreal-engine-skills'
  - manifest does not declare a license; labeled per LICENSE file detection: UNKNOWN (marked UNKNOWN when nothing is extractable; never defaults to MIT)
  - added skills field ./skills/
  - warning: skills\core\ue-ai-and-navigation\references\behavior-tree-deep-dive.md mentions the tool Task (the Kimi equivalent is Agent; the name difference does not affect usage)

---

Machine-readable details (same directory, for tools and agents, not a conversation deliverable): `conversion-report.json` (conversion data and registration_plan), `registration-report.json` (registration results and full links), `marketplace.orig` (static snapshot of the source market, frozen once generated).

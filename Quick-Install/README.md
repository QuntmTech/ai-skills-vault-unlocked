# Install and update the December skill pack

**[Download all 80 ZIPs](https://raw.githubusercontent.com/QuntmTech/ai-skills-vault-unlocked/main/Quick-Install/Skill-Pack.zip)** · **[Choose individual ZIPs and see requirements](https://github.com/QuntmTech/ai-skills-vault-unlocked/blob/main/Quick-Install/CATALOG.md)**

## Copywriting and CRO

[Download only these 15 skills](https://raw.githubusercontent.com/QuntmTech/ai-skills-vault-unlocked/main/Quick-Install/Copywriting-CRO.zip) · [See the guide](Copywriting-CRO.md)

From the updated repository root, run `python3 Quick-Install/install.py both --group 13`. This selects only the new marketing skills.

## Web apps

1. Extract **Skill-Pack.zip** once. Inside **Upload**, open a topic folder. Keep each smaller ZIP intact.
2. Upload one ZIP per skill. Start with **01 → better-interface.zip** and its seven other `better-*` specialists for detailed reviews. Use **02 → vault-ui-ux-pro-max.zip** to replace the earlier vault edition.
3. Open a new chat and ask it to use the skill by name. Test with a screenshot or sample data first. A green upload check does not grant access to your browser, Apple account or local tools.

| App | Steps |
| --- | --- |
| [Claude Web](https://support.claude.com/en/articles/12512180-use-skills-in-claude) | Enable code execution and file creation. Under Plugins use Add → Upload plugin. In the older layout use Customize → Skills → + → Create skill → Upload a skill. Select one inner ZIP. |
| [ChatGPT Web](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) | Plugins → Skills → Add → Upload from your computer. Use a single skill package. If the picker requests a folder, extract that inner ZIP and select its named folder. Access depends on plan and workspace settings. |
| [Gemini Web](https://support.google.com/gemini/answer/17094296?hl=en) | Skills → Create → Upload. Select one inner ZIP or its extracted folder. Scripts that need the internet cannot run there. |
| No skill uploader | Open **Text**, pick the matching Markdown file and attach it as project context. Text lacks scripts and companion files. It cannot install a tool. |

For web updates, replace the matching name where offered. Otherwise keep a copy of your previous version and remove or disable it before importing the replacement. Avoid a second upload from the full library. The same names already appear there. If an upload is flagged for review, inspect the package and the platform’s message before proceeding.

## Mac and VS Code

Use the terminal in VS Code on the Mac where the extensions run. Git and Python 3.10+ are enough. This public repo needs no personal access token. Run the clone once on a new computer.

```bash
mkdir -p "$HOME/Developer"
git clone --depth 1 https://github.com/QuntmTech/ai-skills-vault-unlocked.git "$HOME/Developer/ai-skills-vault-unlocked"
```

If you already have a clone elsewhere, use its path in the cd command. Preview the changes, then install. Choose **one** option.

```bash
cd "$HOME/Developer/ai-skills-vault-unlocked"
python3 Quick-Install/install.py both --upgrade-ui --preview
python3 Quick-Install/install.py both --upgrade-ui
```

For one editor or a smaller selection, use one line instead of the last command above.

```bash
python3 Quick-Install/install.py claude --upgrade-ui
python3 Quick-Install/install.py codex --upgrade-ui
python3 Quick-Install/install.py both --group 01 --group 02 --upgrade-ui
python3 Quick-Install/install.py both --only better-ui better-colors better-typography
```

[Claude Code](https://code.claude.com/docs/en/skills) reads `~/.claude/skills`. [Codex](https://developers.openai.com/codex/skills/) reads `~/.agents/skills`. The second folder is shared with other compatible agents. Use **Developer: Reload Window** in VS Code and start a new conversation. Try `/better-interface` in Claude Code or `$better-interface` in Codex. Ask for three issues in a screenshot without changes. If an item is missing, check for disabled skills and conflicting project or plugin names.

**UI UX Pro Max.** The bundle keeps the name `vault-ui-ux-pro-max`. The separate official Claude Code plugin may offer a second version plus six other skills. Use the vault name explicitly. To keep the plugin’s other skills, update that plugin independently. Disable it only if you want its entire set off.

```bash
claude plugin update ui-ux-pro-max@ui-ux-pro-max-skill
```

## Update later

From the same repository root, pull reviewed vault changes and repeat the same selection. To update just design skills, repeat the group flags. A pull refreshes this vault snapshot. It never pulls every upstream project automatically.

```bash
git pull --ff-only && python3 Quick-Install/install.py both --upgrade-ui
```

The installer checks ZIP hashes before copying. It skips matching files, existing unmanaged folders, links and edited installs. The optional `--upgrade-ui` also recognizes the old September vault entrypoint and backs up the entire folder before replacement. Omit the flag if you customized its supporting files. Updates print backup locations under `~/.local/state/ai-skills-vault`. To restore, move the current skill folder aside and put the printed backup folder back in the original location. A future update will skip a restored version if it differs from the recorded copy.

## What is included

- **01** All 17 Jakub Krehel skills. Start with the eight names beginning with `better-`. AFK and other manual workflows require an explicit request.
- **02** UI UX Pro Max, Extract DESIGN.md, Antialgorithm and Rea-Video. The video guide focuses on analysis and leaves out sponsor installers.
- **03** QMD, seven Obsidian skills and Session Recall. The latter uses supplied text in place of redistributing [CASS](https://github.com/Dicklesworthstone/coding_agent_session_search/blob/main/LICENSE).
- **04** Usage, skill management and testing. ccusage, RTK, Context Mode and Cisco scanning are independent guides for external tools.
- **05** Coding, reviews, documentation and website checks.
- **06** Apple, Expo and device testing. Keep account changes, simulator launches and release actions separate from status checks.
- **07** Reports and experiments.
- **08** Google Ads, local profiles, sales tracking, paywalls and cancellations.
- **13** Copywriting and CRO. Write sales pages, improve emails and forms, research buyers and plan tests.

**80 unique names.** The two lists share QMD, ccusage, Cisco scanning, Promptfoo, submission health and churn prevention. The pack includes each once. It expands the Obsidian and Agent Device collections into separate skills. UI UX Pro Max keeps its existing vault ID. Original source links, commit hashes and notices are included. No live account imports or app tests have been performed.

## Optional helper software

These examples install separate tools on macOS. Choose only what you need. Each line is independent. Review sources first. The skill installer never runs these commands, registers MCPs, grants permissions, or modifies hooks.

```bash
npm install -g ccusage
npm install -g @tobilu/qmd
npm install -g @avifen/agnix
uv tool install cisco-ai-skill-scanner
uv tool install code-review-graph
brew install rtk
brew install revylai/tap/greenlight
npm install -g mobilebuildmcp
npm install -g agent-device
```

Use `ccusage daily --offline` for a first local report. For account-dependent workflows check the pinned source in the catalog for current setup and authentication. Do not add real keys or private notes to this public repo. If using Skillshare, choose one owner per folder so two installers cannot overwrite each other.

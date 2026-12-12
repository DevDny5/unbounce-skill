# unbounce-lp-builder (Claude skill)

Builds importable Unbounce Classic `.unbounce` landing pages from desktop+mobile designs.

## Install
- **Claude.ai (Pro/Max/Team/Enterprise):** Settings > Capabilities (turn on Skills and Code execution), then Skills > Upload skill and choose `unbounce-lp-builder.zip` (zip contains the folder `unbounce-lp-builder/` with `SKILL.md` at its root).
- **Claude Code:** copy the folder to `~/.claude/skills/unbounce-lp-builder/` (personal) or `<project>/.claude/skills/unbounce-lp-builder/` (shared with the repo).
- **Anyone:** put the folder in a public GitHub repo; others `git clone` it into their skills folder, or download the release zip and upload it in Claude.ai.

## Use
Say "Build an Unbounce landing page" and attach: desktop design, mobile design, assets folder, and a reference `.unbounce` export from the same account.

## Update
Edit `references/lessons.md`, `references/element-shapes.md` and `references/forms.md`, bump `CHANGELOG.md`, re-zip, re-upload (Claude.ai) or `git pull` (Claude Code).

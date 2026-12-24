# service-studio-ui

A Claude Code skill for driving the OutSystems Service Studio 11 desktop UI: in the background first (`scripts/ss_bg.py`, your mouse and keyboard stay free), through the windows-mcp tools when that gets stuck. It covers Manage Dependencies and creating applications and modules. Opening, closing and publishing go through the servicestudio MCP. `SKILL.md` holds the rules; `references/` has one file per job.

## Install

1. Copy the `service-studio-ui` folder into `%USERPROFILE%\.claude\skills\`.
2. Set up the prerequisites listed in `service-studio-ui/SKILL.md` (Python with Pillow for the background script, windows-mcp, and optionally the servicestudio MCP).
3. Start a new Claude Code session.

Optional: add `service-studio-ui/references/local-setup.md` with your own monitor layout, click positions and environment details to make it faster. Don't commit that file; it's in `.gitignore`.

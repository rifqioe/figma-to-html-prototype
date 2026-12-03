# figma-to-html-prototype

A skill for AI coding agents that turns Figma frames into an interactive, animated, single-file HTML prototype: a phone or laptop frame, an autoplay demo with typing and taps, and a free mode where viewers click and type themselves.

It is written in the [Agent Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) format (`SKILL.md` with YAML frontmatter), so Claude loads it natively. Other agents can use the same file as plain instructions.

## What it does

1. Maps the requested flow to Figma frames and asks once for exports (PNG 2x), font, missing steps and shell. Screenshots are a last resort.
2. Plans which parts stay as images and which become live HTML (typed text, bubbles, results).
3. Builds one self-contained HTML file from `templates/phone.html`, with assets inlined.
4. Plays the demo in Playwright and checks every step before delivering.
5. Reports plainly which parts are example content or not in Figma.

## Contents

```
figma-to-html-prototype/
├── SKILL.md              # instructions the agent follows
├── templates/phone.html  # phone shell, demo runner, step markers
└── scripts/
    ├── inline.py         # {{name.webp}} -> base64 data URI
    ├── bbox.py           # element boxes from a 2x frame, in design points
    └── check.py          # play the demo, screenshot each step marker
```

Requirements for the scripts: Python 3.9+, `pillow`, `numpy`, `opencv-python-headless` (for inpainting), `playwright` (for `check.py`, then `playwright install chromium`).

```bash
pip install pillow numpy opencv-python-headless playwright
playwright install chromium
```

## Install

### From the marketplace (recommended)

This skill is in the [claude-skills](https://github.com/rifqioe/claude-skills) marketplace.

From a terminal (PowerShell, Terminal, bash), for Claude Code and the desktop app's Code tab:

```bash
claude plugin marketplace add rifqioe/claude-skills
claude plugin install figma-to-html-prototype@claude-skills
```

On Windows, if `claude` is not recognized, use `& "$HOME\.local\bin\claude.exe"` instead of `claude`. Inside a Claude Code session in the terminal, the same works as `/plugin marketplace add rifqioe/claude-skills` and `/plugin install figma-to-html-prototype@claude-skills` (not in PowerShell, and not in the desktop app, where `/plugin` opens only the official marketplace). More detail: [claude-skills install guide](https://github.com/rifqioe/claude-skills#install).

Claude apps (claude.ai, desktop): Customize > Plugins > Add > Add marketplace, enter `rifqioe/claude-skills`, then install `figma-to-html-prototype`.

### Manual

#### Claude Code

Personal (all projects):

```bash
git clone https://github.com/rifqioe/figma-to-html-prototype ~/.claude/skills/figma-to-html-prototype
```

One project only:

```bash
git clone https://github.com/rifqioe/figma-to-html-prototype .claude/skills/figma-to-html-prototype
```

Restart Claude Code. Ask for a prototype from a Figma link, or call it with `/figma-to-html-prototype`.

[product-story-deck](https://github.com/rifqioe/product-story-deck) calls this skill to put prototypes in slide decks, and installs it as a dependency.

#### Claude apps (claude.ai, desktop, mobile)

1. Download this repo as a ZIP (Code > Download ZIP), or zip the `figma-to-html-prototype` folder yourself so `SKILL.md` sits at the top level of the folder.
2. In Claude, open Settings > Capabilities and make sure Skills are enabled.
3. Upload the ZIP under Skills.

Team and Enterprise owners can share it with the organization from the same place.

#### Claude API / Agent SDK

Upload the folder as a custom skill with the Skills API, or place it under `.claude/skills/` in the working directory of an Agent SDK app. See the [Agent Skills docs](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview).

### Other AI agents

The instructions are plain Markdown, so most agents can follow them:

| Agent | How |
| --- | --- |
| OpenAI Codex CLI | Copy the folder into the repo and add to `AGENTS.md`: "For Figma prototype requests, follow `figma-to-html-prototype/SKILL.md`." |
| Cursor | Save `SKILL.md` as `.cursor/rules/figma-to-html-prototype.mdc` (keep the scripts folder in the repo). |
| Gemini CLI | Reference it from `GEMINI.md` the same way as `AGENTS.md`. |
| GitHub Copilot | Add the instruction line to `.github/copilot-instructions.md`. |
| Any chat AI | Paste `SKILL.md` at the start of the conversation, then attach the Figma exports. |

Agents without a browser or Figma connection simply skip those rungs; exporting frames from Figma and attaching them works everywhere.

## Usage examples

- "Make a search prototype from this Figma frame: type a query with a typo, then show the results."
- "Make a clickable phone prototype of the checkout flow from these exports, with autoplay."
- "Add scenario 2: from the search results, tap Ask to open the chat."

Best results: export every screen state you want shown as PNG at 2x and attach them.

## License

MIT

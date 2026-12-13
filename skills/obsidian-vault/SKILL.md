---
name: obsidian-vault
description: Search, create, and manage notes in the user's Obsidian vault ({{SECOND_BRAIN}}, an LLM wiki). Use when the user wants to find, create, ingest, or organize notes in Obsidian or their second brain.
---

# Obsidian vault

The user's vault is `{{SECOND_BRAIN}}`, an **LLM wiki**. Its own `CLAUDE.md` (and `AGENTS.md`, which points to it) holds the schema, frontmatter rules, linking conventions, and the ingest / query / lint workflows. Read it before writing anything, and follow it over this file.

## Layout in brief

- `raw/` holds immutable sources (articles, papers, YouTube transcripts). Only add, never edit.
- `wiki/` holds the distilled pages: `concepts/`, `entities/`, `sources/`, `youtube/`, `skills/`, `comparisons/`, plus `index.md`, `log.md`, `overview.md`.

## Find notes

Start at `wiki/index.md`, a one-line catalog of every page, then read only the pages you need. For anything else, search the folder with Grep or Glob. Obsidian does not need to be open.

## Tools

- Note syntax (wikilinks, embeds, callouts, properties): the `obsidian-markdown` skill.
- When Obsidian is open: the `obsidian-cli` skill (`obsidian vault="Second Brain" search query="..."`).
- `.base` and `.canvas` files: the `obsidian-bases` and `json-canvas` skills.

# Contributing

Thanks for helping improve Agent Skills by Gautix. The most useful contributions come from trying a skill on a real task.

## Report what happened

Open an issue with:

- the skill you used and the AI assistant you used it with (for example Codex, Gemini CLI, Copilot or Cursor)
- a short description of the task, with private details removed
- what was useful, what was wrong or missing, and what you expected instead

## Request a new skill

Use the **Skill request** issue form. Describe the job, who does it, how often, and what a good result looks like. A specific, repeated job is far more likely to become a skill than a broad topic.

## Add or change a skill

1. One job per skill. Put it in the matching domain folder under `skills/`, or propose a new domain in an issue first.
2. Folder name and `name` in the frontmatter must match, in lowercase with hyphens.
3. The `description` says what the skill does and when to use it ("Use when ..."), in at most 1024 characters, without `: ` or ` #`.
4. Write the body in this order: purpose, inputs and privacy, workflow, output, boundaries, example request. State what the skill will not do.
5. Scripts go in `scripts/`, use the standard library where possible, never change source files, and come with `test_*.py` unit tests. CI runs every test file it finds.
6. Example outputs go in `references/` and must be fictional.
7. Add the skill to the main `README.md` table and its domain `README.md`.
8. Run `python scripts/validate.py` and the tests before opening a pull request.

## Safety rules for security and IT skills

- Defensive and authorised use only: hardening, auditing your own systems, monitoring, detection, and response.
- No exploit code, credential harvesting, evasion, or instructions for accessing systems without permission.
- Skills never ask for passwords, private keys, one-time codes or payment details, and they hand destructive changes back to a person.
- No real customer, employer or personal data in examples.

By contributing you agree that your contribution is released under the [MIT License](LICENSE).

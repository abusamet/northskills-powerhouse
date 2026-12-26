# Skill authoring prompt

Write one original agent skill as a single JSON registry entry with fields:
slug (kebab-case), name, category, tags, trigger ("Use when..."), description
(40+ chars), workflow (3-7 verifiable steps), inputs, outputs, guardrails
(at least: never invent facts; ask before irreversible actions; protect
personal data), example_prompt, safety_status, version.

Rules: one job per skill; distinct from existing slugs; no copied text from
other libraries; no dangerous instructions; sample data must be fictional.
Scaffold with: `northskills new "My Skill" --category productivity --description "..."`
then append the JSON line to skills/registry/<category>.jsonl and validate.

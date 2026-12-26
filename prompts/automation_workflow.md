# Automation workflow — keep the library healthy

Weekly (or on every contribution):

1. `northskills validate --strict` — must exit 0; fix every error first.
2. `northskills stats` — record total and per-category counts.
3. `northskills export --format md --out CATALOG.md` — refresh the catalog.
4. `northskills dashboard --out dashboard.html` — refresh the offline dashboard.
5. Bundle release packs: `northskills bundle --category agentic --out agentic.zip`.
6. Review new community skills with prompts/safety_review.md before merging.
7. Tag a release only when tests pass and the validator score is 100.

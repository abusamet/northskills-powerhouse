# Contributing

Thanks for helping NorthSkills Powerhouse grow — by reviewed quality, not volume.

1. Scaffold: `PYTHONPATH=src python3 -m northskills_powerhouse new "My Skill" --category productivity --description "..."`
2. Append the JSON line to `skills/registry/<category>.jsonl` (one skill per PR).
3. Original wording only; never copy another library's skills, text or assets.
4. Run `PYTHONPATH=src python3 -m northskills_powerhouse validate --strict` and `PYTHONPATH=src python3 -m unittest discover -s tests`.
5. In the PR, explain the real use case and paste validator/test results.

See `prompts/curation_guide.md` and `prompts/safety_review.md`.

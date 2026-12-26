# Safety review

Every registry entry passes `northskills validate --strict`: required fields, kebab-case unique slugs, description/workflow/guardrail minimums, dangerous-instruction scan (credential theft, malware, spam, phishing, bypasses, fake reviews, impersonation), secret scan, and placeholder scan. Negated guardrails ("never share passwords") are allowed; instructions to do harm are not. Community submissions additionally get human review per `prompts/safety_review.md` and `prompts/curation_guide.md`.

# Safety review prompt

Review this skill entry like a strict safety reviewer. Reject it if it:
- instructs credential theft, malware, spam, phishing, bypassing CAPTCHA,
  paywalls or authentication, fake reviews, or impersonation;
- contains secrets, tokens, real personal data, or placeholder text;
- invents prices, approvals, statistics or legal/medical/financial certainty;
- lacks guardrails, a clear trigger, or a verifiable workflow;
- duplicates an existing slug or is a near-identical clone.

Approve only with: verdict, evidence per check, and required fixes if any.
Automated gate: `northskills validate --strict` must pass before human review.

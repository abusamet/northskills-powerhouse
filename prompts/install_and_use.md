# Install and use guide (prompt form)

Tell your agent: "Search NorthSkills for <task>, install the best skill, and
follow its workflow." Manual route:

    northskills search "cod profit"
    northskills show business-fcommerce-cod-operations-report
    northskills install business-fcommerce-cod-operations-report --target ./my-skills
    northskills install --category agentic --target ./my-skills
    northskills bundle --category coding --out coding-skills.zip

Copy installed <slug>/SKILL.md folders into your agent's skills directory, or
paste a SKILL.md into chat and ask the agent to remember and follow it.

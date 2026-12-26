#!/bin/sh
# NorthSkills Powerhouse quickstart (run from repo root)
export PYTHONPATH=src
python3 -m northskills_powerhouse stats
python3 -m northskills_powerhouse search "agent planning" --limit 5
python3 -m northskills_powerhouse install agentic-task-planning-design --target ./my-skills
python3 -m northskills_powerhouse validate --strict
python3 -m northskills_powerhouse dashboard --out dashboard.html

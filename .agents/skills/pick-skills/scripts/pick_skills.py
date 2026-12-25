"""List every installed Claude Code skill with its description, or (--hook) have a new session ask the user about it.

  python pick_skills.py           writes the list to a text file and prints its path
  python pick_skills.py --hook    for the SessionStart hook: adds the question to the session

Standard library only.
"""
import json
import os
import re
import sys
import tempfile

LONGEST = 300  # characters kept per description: enough to choose by, and the file stays small

QUESTION = (
    "The user has several hundred skills, and this session's list shows most of them by name only, to save tokens. "
    "They asked to be asked about it at the start of every session. "
    "So the first time they ask for work in this session, the first step, before other skills and before starting, is one question with AskUserQuestion (or in plain text where that tool is missing): "
    "\"Shall I go through all your skills and pick the ones this work needs?\" with the options \"Yes, pick them\" and \"No, just start\". "
    "After a yes, the `pick-skills` skill says how. After a no, start the work and don't ask again. "
    "The question isn't needed for a quick question or chat, or when the user already named the skills to use or answered this."
)


def skill_folders():
    home = os.path.join(os.path.expanduser('~'), '.claude')
    yield '', os.path.join(home, 'skills')
    yield '', os.path.join(os.getcwd(), '.claude', 'skills')
    try:
        with open(os.path.join(home, 'plugins', 'installed_plugins.json'), encoding='utf-8') as f:
            plugins = json.load(f).get('plugins', {})
    except FileNotFoundError:
        plugins = {}
    for name, installs in plugins.items():
        for install in installs if isinstance(installs, list) else [installs]:
            yield name.split('@')[0] + ':', os.path.join(install.get('installPath', ''), 'skills')


def description(path):
    with open(path, encoding='utf-8', errors='replace') as f:
        head = re.match(r'---\s*\n(.*?)\n---', f.read().replace('\r\n', '\n'), re.S)
    found = re.search(r'^description:[ \t]*(.*?)(?=\n[A-Za-z_-]+:|\Z)', head[1], re.S | re.M) if head else None
    text = re.sub(r'\s+', ' ', re.sub(r'^[>|][+-]?\s*\n', '', found[1])).strip().strip('"\'') if found else ''
    return text if len(text) <= LONGEST else text[:LONGEST].rsplit(' ', 1)[0] + ' ...'


def write_list():
    skills = {}
    for prefix, base in skill_folders():
        if os.path.isdir(base):
            for name in os.listdir(base):
                path = os.path.join(base, name, 'SKILL.md')
                if os.path.isfile(path):
                    skills.setdefault(prefix + name, description(path))
    if not skills:
        sys.exit('No skills found in ~/.claude/skills or in the installed plugins.')
    out = os.path.join(tempfile.gettempdir(), 'claude-skill-list.txt')
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.writelines(f'{name}: {skills[name] or "(no description)"}\n' for name in sorted(skills))
    print(out.replace(os.sep, '/'))
    print(f'{len(skills)} skills, {os.path.getsize(out) // 1000} KB')


if '--hook' in sys.argv:
    # Scripted runs (claude -p, the SDK) have nobody to answer.
    if not os.environ.get('CLAUDE_CODE_ENTRYPOINT', 'cli').startswith('sdk') or '--always' in sys.argv:
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext': QUESTION}}))
else:
    write_list()

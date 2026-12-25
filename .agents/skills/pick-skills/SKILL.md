---
name: pick-skills
description: "Use when the user agrees to have skills picked at the start of a session, asks which skills fit a project or task, or types /pick-skills."
---

# Pick skills

A session's own list hides most skill descriptions to save tokens. This reads all of them outside the main chat and brings back only the few that fit.

1. **Know the work.** Use the user's message. If it doesn't say what the project is, look at its README and file names. Ask only if it's still unclear.
2. **Make the list** (Claude Code; in OpenCode skip to the OpenCode part of step 3). It prints the path of a text file with every installed skill, one per line:

```
python <this skill>/scripts/pick_skills.py
```

3. **Let one helper read it.** Start one subagent: type `Explore`, model `haiku`, with this prompt:

```
Read all of <path>, every page. Each line is a skill: name, then when to use it.
The work: <two or three sentences: project, what the user wants now, tools it uses>.
Return at most 8 skills that would clearly help with this work, most useful first, as: name | why, in under 12 words.
Copy the names exactly. Leave out weak matches; fewer is better. Don't open any other file.
```

   **OpenCode:** no file is needed. Start one subagent: agent `general`, no `model` set, with this prompt. Its first word must be `pick-skills:`, because the `pick-skills` plugin gives the descriptions only to a helper that starts that way:

```
pick-skills: your own list of available skills shows every skill as "name: when to use it". Read all of it.
The work: <two or three sentences: project, what the user wants now, tools it uses>.
Return at most 8 skills that would clearly help with this work, most useful first, as: name | why, in under 12 words.
Copy the names exactly. Leave out weak matches; fewer is better. Don't load a skill, open a file or run a command.
```

   No subagents here? Search the file for the work's main words instead of reading it all.

4. **Tell the user** the picked skills in a short list, then start. Don't ask again.
5. **Load a skill when its step comes**, not all at once: each one costs tokens. If the work changes a lot later, offer to pick again.

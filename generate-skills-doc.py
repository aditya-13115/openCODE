"""Regenerate docs/SKILLS.md from each skill's SKILL.md frontmatter. Usage (repo root): python generate-skills-doc.py ."""
import json, os, re, sys

root = sys.argv[1]
lock = json.load(open(os.path.join(root, 'skills-lock.json'), encoding='utf-8'))['skills']

# Skipped/shadowed in Claude Code by setup-claude-code.ps1
skip_claude = {('anthropics/skills', n) for n in ['claude-api', 'docx', 'pdf', 'pptx', 'xlsx', 'skill-creator']}
skip_claude.add(('mattpocock/skills', 'code-review'))  # would shadow the built-in /code-review


def frontmatter(path):
    text = open(path, encoding='utf-8').read()
    m = re.match(r'^---\s*\n(.*?)\n---', text, re.S)
    fm = m.group(1) if m else ''
    name = re.search(r'^name:\s*(.+)$', fm, re.M)
    d = re.search(r'^description:\s*(.*?)(?=^\S[\w-]*:|\Z)', fm, re.M | re.S)
    desc = d.group(1).strip() if d else ''
    if desc[:2] in ('>-', '|-') or desc[:1] in ('>', '|'):
        desc = desc.lstrip('>|-').strip()
    desc = ' '.join(desc.split()).strip('"\'')
    return (name.group(1).strip().strip('"\'') if name else None), desc


def short(desc, limit=220):
    parts = re.split(r'(?<!e\.g\.)(?<!i\.e\.)(?<=[.!?])\s', desc, maxsplit=2)
    first = parts[0] if len(parts[0]) >= 60 or len(parts) == 1 else ' '.join(parts[:2])
    s = first if len(first) <= limit else first[:limit].rsplit(' ', 1)[0] + '…'
    return s.replace('|', '\\|')


groups = {}
# 1. .agents/skills, tracked in skills-lock.json
for name, v in lock.items():
    p = os.path.join(root, '.agents', 'skills', name, 'SKILL.md')
    if not os.path.exists(p):
        continue
    _, desc = frontmatter(p)
    sp = v.get('skillPath', '')
    url = f"https://github.com/{v['source']}" + (f"/tree/HEAD/{os.path.dirname(sp)}" if os.path.dirname(sp) else '')
    groups.setdefault(v['source'], []).append((name, url, desc, f'.agents/skills/{name}'))
# 1b. .agents/skills folders copied by hand (not in skills-lock.json): name -> (source repo, path in it)
MANUAL = {d: ('figma/mcp-server-guide', f'skills/{d}') for d in os.listdir(os.path.join(root, '.agents', 'skills')) if d.startswith('figma-')}
MANUAL.update({d: ('figma/mcp-server-guide', f'workflow-skills/{d}') for d in ['generate-project-plan', 'video-interaction-mapper']})
MANUAL['emil-prototype'] = ('emilkowalski/skills', 'skills/prototype')  # renamed copy; mattpocock's `prototype` keeps the name
# google-labs-code/stitch-skills: `stitch::x` names saved as `stitch-x` (":" is not allowed in Windows folder names)
STITCH = {'stitch-build': ['react-components', 'react-native', 'react-vite-dashboard', 'remotion', 'shadcn-ui'],
          'stitch-design': ['code-to-design', 'extract-design-md', 'extract-static-html', 'generate-design', 'manage-design-system', 'upload-to-stitch'],
          'stitch-utilities': ['design-md', 'enhance-prompt', 'site-md', 'stitch-loop', 'taste-design']}
PREFIXED = {'react-components', 'react-native', 'code-to-design', 'extract-design-md', 'extract-static-html', 'generate-design', 'manage-design-system', 'upload-to-stitch'}
for plugin, skills in STITCH.items():
    for s in skills:
        MANUAL['stitch-' + s if s in PREFIXED else s] = ('google-labs-code/stitch-skills', f'plugins/{plugin}/skills/{s}')
MANUAL['ui-libraries-start-here'] = ('aditya-13115/openCODE', '.agents/skills/ui-libraries-start-here')  # written for this workspace
# sound design: copied by hand from Clipwing/skills @ edbefcb and Leonxlnx/earshot @ 7a7f7c5 (not in skills-lock.json)
MANUAL['real-sfx'] = ('Clipwing/skills', 'skills/real-sfx')
MANUAL['earshot'] = ('Leonxlnx/earshot', 'skills/earshot')
MANUAL['real-sound'] = ('Leonxlnx/earshot', 'skills/real-sound')
MANUAL['video-sound-design'] = ('aditya-13115/openCODE', '.agents/skills/video-sound-design')  # written for this workspace
MANUAL['lessons-learned'] = ('aditya-13115/openCODE', '.agents/skills/lessons-learned')  # written for this workspace
MANUAL['cold-outreach-pitch'] = ('aditya-13115/openCODE', '.agents/skills/cold-outreach-pitch')  # added from the user's .skill file
MANUAL['3d-property-site'] = ('aditya-13115/openCODE', '.agents/skills/3d-property-site')  # written for this workspace
# 3D and design tools: how to use each outside project, written for this workspace
for s in ('sculta', 'craft-anything', 'claude-3d-builds', 'awesome-design-md', 'llm-jailbreak-testing',
          'map-anything', 'mcp-for-blender', 'hunyuan3d', 'poly-haven', 'saved-for-later', 'pick-skills', 'production-ready'):
    MANUAL[s] = ('aditya-13115/openCODE', f'.agents/skills/{s}')
# whole packs copied and adapted by import-skill-packs.py: skill-packs.json has each skill's source and folder
PACKS = json.load(open(os.path.join(root, 'skill-packs.json'), encoding='utf-8'))
MANUAL.update({name: (v['source'], v['path']) for name, v in PACKS['skills'].items()})
for name, (repo, sub) in MANUAL.items():
    p = os.path.join(root, '.agents', 'skills', name, 'SKILL.md')
    if os.path.exists(p) and name not in lock:
        _, desc = frontmatter(p)
        groups.setdefault(repo, []).append((name, f'https://github.com/{repo}/tree/HEAD/{sub}', desc, f'.agents/skills/{name}'))
# 2. cloned sources
for folder, repo, sub, ref in [('addyosmani-agent-skills/skills', 'addyosmani/agent-skills', 'skills/', 'HEAD'),
                               ('mlflow-skills', 'mlflow/skills', '', 'HEAD'),
                               ('anthropic-skills/skills', 'anthropics/skills', 'skills/', 'HEAD')]:
    base = os.path.join(root, folder)
    for d in sorted(os.listdir(base)):
        p = os.path.join(base, d, 'SKILL.md')
        if os.path.exists(p):
            name, desc = frontmatter(p)
            groups.setdefault(repo, []).append((name or d, f'https://github.com/{repo}/tree/{ref}/{sub}{d}', desc, f'{folder}/{d}'))

order = ['mattpocock/skills', 'huggingface/skills', 'addyosmani/agent-skills', 'mlflow/skills', 'anthropics/skills',
         'vercel-labs/agent-browser', 'blader/humanizer', 'JuliusBrussee/caveman', 'coreyhaines31/marketingskills', 'aditya-13115/openCODE', 'elayadesign/ai-design-skills', 'emilkowalski/skills',
         'nextlevelbuilder/ui-ux-pro-max-skill', 'pbakaus/impeccable', 'Nutlope/hallmark', 'google-labs-code/stitch-skills', 'viettranx/3dviz-pro-max',
         'EL4CTEO/blender-skills', 'alirezarezvani/claude-skills', 'mchine-ltda/claude-brand-kit', 'fatihaydost/brand-identity-skill', 'ArnavPuri/designskills',
         'ashleahwilson/ai-marketing-bench', 'BrianRWagner/ai-marketing-claude-code-skills', 'Jakeschincariol/founder-skill', 'Jakeschincariol/instagram-agent-skill', 'lemomo-ai/lemo-opuscar',
         'TiElixir/blender-anything', 'DanteboIz420/immersive-section-skill', 'doorlessai/explainer-video', 'xikhar/pixelcore', 'multica-ai/andrej-karpathy-skills']
order += [s for s in groups if s not in order]
total = sum(len(v) for v in groups.values())

out = []
w = out.append
w('# Skills catalogue\n')
w(f'Every skill this workspace provides: **{total} skills from {len(groups)} sources**. '
  'Generated by `generate-skills-doc.py` from each skill\'s `SKILL.md` frontmatter; the description shown is its first sentence. '
  'Open the linked folder (or the local path) for the full instructions.\n')
w('## How to use a skill\n')
w('Skills load on demand. The agent reads every skill\'s `description` and loads the full `SKILL.md` when a request matches it, so most of the time you just describe the task ("price my coffee subscription", "make a watercolor film about…").\n')
w('| | Claude Code | OpenCode |')
w('|---|---|---|')
w('| Where it finds them | Junctions in `~/.claude/skills/` (made by `setup-claude-code.ps1`) | The `skills` array in `~/.config/opencode/opencode.jsonc` (from `opencode.jsonc.example`) |')
w('| Run one by name | Type `/<skill-name>`, e.g. `/founder-board` | Ask for it by name, e.g. "use the founder-board skill"; the agent loads it with its skill tool |')
w('| Let the agent pick | Describe the task; matching skills load automatically | Same |')
w('| See what is installed | `/skills` | Ask the agent to list its skills |')
w('')
w('After adding or removing skills, restart Claude Code / OpenCode. New `.agents/skills` folders also need a junction for Claude Code: rerun `setup-claude-code.ps1` (it skips links that already exist).\n')
w('**Adding a skill pack:** `npx skills add <owner>/<repo> --skill \'*\' --agent opencode -y` from the repo root, then `setup-claude-code.ps1`. **Updating:** `npx skills update` for `.agents/skills`; `git pull` inside the cloned source folders.\n')
w('Some skills run scripts, call external services or need extra tools (CLIs, API keys, Python packages). Notes for those are under each source below; check a skill\'s `SKILL.md` before relying on it.\n')

notes = {
    'mlflow/skills': 'Needs MLflow and usually a reachable tracking server. `mlflow-agent` is a router for the others. Updated to upstream commit `5ca5553` (2026-12-24). Upstream merged its 13 skills into these 10 on 2026-10-26. `mlflow-agent` routes requests: tracing → `mlflow-trace-instrumentation`, debugging a trace or chat → `mlflow-trace-analysis`, searching traces → `mlflow-trace-retrieval`, metrics and costs → `mlflow-trace-metrics`, evaluation → `mlflow-evaluation`, fixing agent behaviour → `mlflow-agent-improvement`. `mlflow-sagemaker` and `mlflow-trace-metrics` include Python scripts; `mlflow-trace-analysis` includes shell scripts. The upstream hook (`hooks/mlflow-suggest-hook.py`) only runs when installed as a plugin, which this workspace does not do.',
    'huggingface/skills': 'Most need the `hf` CLI and `hf auth login`; training/deployment skills need paid compute or cloud permissions.',
    'anthropics/skills': '`claude-api`, `docx`, `pdf`, `pptx`, `xlsx` and `skill-creator` are not linked into Claude Code, because the account already has them as `anthropic-skills:*`. Asked for an agent, `claude-api` now builds it on Anthropic\'s hosted Managed Agents (beta, costs extra for running time); say that you want to host it yourself if you don\'t want that. Review each skill\'s own licence before redistributing.',
    'vercel-labs/agent-browser': 'Instructions only. Install the CLI separately: `npm install -g agent-browser`, then `agent-browser install`.',
    'JuliusBrussee/caveman': '`ultracave` and `megacave` only start when typed. `caveman-compress` sends a file to a model provider and overwrites it (with a backup). The tooling skills need the caveman CLI or Caveman Cloud.',
    'coreyhaines31/marketingskills': 'Several generic names (`image`, `video`, `ads`, `schema`, `launch`, `pricing`, `events`, `social`) can match broadly.',
    'elayadesign/ai-design-skills': "Markdown only, no scripts. Both apply one designer's fixed visual system (Tailwind type and radius scale, spacing tokens, two-layer colour tokens). `landing-page-design` describes itself as applying to *any* landing page, web UI, section or component, so it can load for most front-end work and its rules will override other design skills such as `frontend-design`; say \"don't use landing-page-design\" when you want a different look. `figma-designer` works through the Figma MCP (`use_figma`) and expects the Figma skills `figma-generate-design` / `figma-generate-library`, which are not part of this workspace. Example: *\"Build a landing page for my coffee subscription\"* or *\"Design a pricing page in Figma: <figma.com link>\"*.",
    'figma/mcp-server-guide': "Copied by hand from Figma's official repo (commit `e72fb1f`, no `.git`, not in `skills-lock.json`; update by copying the folders again): 17 of the 18 skills in its `skills/` folder (`figma-add-prototyping` is newer and not added) plus the 2 in `workflow-skills/`. Generating images or vectors in Figma uses your Figma AI credits. The upstream `skills-figquery/` folder (alternate versions with the same names) was left out to avoid clashes. The upstream repo has **no licence file**. **All of them need the Figma MCP server** (`figma`, `https://mcp.figma.com/mcp`), configured in `opencode.jsonc.example` and by `setup-claude-code.ps1`; sign in once (Claude Code: `/mcp` → figma → Authenticate; OpenCode: `opencode mcp auth figma`). Load `figma-use` before any `use_figma` call; several skills (`figma-design-to-code`, `figma-create-new-file`, `figma-generate-diagram`, `figma-shaders`, `figma-generative-plugins`) are mandatory before their matching MCP tool. `video-interaction-mapper` runs local Python scripts that call `ffmpeg`/`ffprobe`. Pairs with `figma-designer` above. Example: *\"Build the pricing page from this repo in Figma: <figma.com link>\"*, *\"Implement this Figma frame in React: <link>\"*.",
    'aditya-13115/openCODE': "Written for this workspace. **3D and design tools**: `sculta`, `craft-anything`, `claude-3d-builds`, `awesome-design-md`, `llm-jailbreak-testing`, `map-anything`, `mcp-for-blender`, `hunyuan3d` and `poly-haven` each explain one outside project (the README's '3D and design tools' section says which to pick, what it needs and its licence). **`saved-for-later`** lists tools that are saved but not installed; agents may suggest one and use it only after a yes. **`pick-skills`** reads every skill description outside the chat and brings back the few that fit; in OpenCode its plugin also keeps the skill list short. **`production-ready`** sorts everything an app might need into now, before launch, at a measured number, or skip, with a proof for each item; it uses `ship-gate`'s scanner and `ai-slop-guard`'s cards. **`cold-outreach-pitch`** came as a `.skill` file without an author: a four-part structure for a first message to a founder, recruiter or client (for sales email sequences use `cold-email`). **Read `ui-libraries-start-here` first for any UI work**: it maps each task to a library (shadcn/ui, Base UI, Radix, Sonner, Vaul, cmdk, NumberFlow, Tailwind, Lucide, Leonardo, DESIGN.md, Magic UI, Aceternity, 21st.dev, Excalidraw, tldraw, Rough.js, WebGL Fluid, rembg) with links, install commands and licences, and says which design skill to use when several overlap. **`video-sound-design`** is the sound-design workflow for videos: it asks for the music track and use case first, cuts to the beat, backs every claim about a sound with an Earshot reading and delivers MP4 + SFX WAV + a cue report. Its scripts grow the CC0/CC-BY library at `D:/Sounds/CC0-Library` from the Openverse API (`openverse_fetch.py`, standard library) and vet each file with Earshot (`vet_with_earshot.py`, run with the earshot uv tool's Python). **`lessons-learned`** holds the fixes, conventions and decisions verified with the user across all projects; agents read it before planning work and add to it when a new fix is verified and agreed (AGENTS.md section 14).",
    'alirezarezvani/claude-skills': "MIT, commit `40b19f3`. Added by `import-skill-packs.py` (settings in `skill-packs.json`), not in `skills-lock.json`. 390 of its 407 different skills: 16 do the same job as a skill of the same name already here, and one is a test sample inside `skill-tester`. **26 have another name than upstream**, because the author's names clash or say too little without their plugin: `pw-*` (Playwright: `pw-fix`, `pw-generate`…), `si-*` (agent memory), `hub-*` (AgentHub), `ar-setup`, `c-level-*` (brief, decide, execute, freeze, onboard, chief-of-staff), `agent-launch-interview`, `agent-launch-wrap-up`, `brand-guidelines-builder`, `md-design-system`, `research-router`. **Not added:** the plugins' hooks, personas (`cs-*`) and slash commands, so `agent-memory`, `security-guidance` and `skillopt-sleep` only work when asked, not by themselves. In a skill's text, `<this skill>` is that skill's own folder. `*-skills`, `pw`, `research-router` and `founder-mode` send a request to the right skill of their group. The compliance, legal, medical and finance skills are aids, not professional advice.",
    'mchine-ltda/claude-brand-kit': "MIT, commit `462d5e9`, by `import-skill-packs.py`. Start with `/brand-identity` for a new brand (interview, strategy, 3 directions, 4 logo ideas), or `/brand-kit`, `/moodboard`, `/logo` and `/merch-mockup` for one part. Needs Node 18+ and, once per computer, `npm install --omit=dev --prefix .agents/skills/brand-kit`. It draws with Microsoft Edge here (two lines added to `render.mjs` and `capture.mjs`); `CHROME_PATH` picks another browser.",
    'fatihaydost/brand-identity-skill': "MIT, commit `4639362`, by `import-skill-packs.py`. Saved as `brand-identity-visual`, because `brand-identity` is the one from claude-brand-kit. Visual side only: 3-4 measured identity sets, with contrast and colour-blindness checks. Its Python packages run through `uv`, and it finds Edge by itself; `python .agents/skills/brand-identity-visual/scripts/brand.py check` tells whether it's ready.",
    'ArnavPuri/designskills': "MIT, commit `a2196ab`, by `import-skill-packs.py`. Only `image-generation` was added. **Needs a paid key** for the service you use (Gemini, OpenAI, FLUX or Recraft); `--dry-run` shows the request without sending it. The other design skills its text mentions are not here.",
    'ashleahwilson/ai-marketing-bench': "MIT, commit `242158f`, by `import-skill-packs.py`. The six skills of its `outbound` plugin: `icp` → `build-list` → `map-contacts` → `reach-out` → `handle-reply`, plus `competitor-intel`. They draft and check, and never send. They read a `brand/` folder in the project when there is one.",
    'BrianRWagner/ai-marketing-claude-code-skills': "MIT, commit `4925f84`, by `import-skill-packs.py`. All 20 skills, nearly all Markdown only. Start with `positioning-basics`, then `voice-extractor`, `cold-outreach-sequence` or `linkedin-authority-builder`. No key needed.",
    'EL4CTEO/blender-skills': "MIT, commit `04fbfe6` (v2.1.2). All 28 skills, installed with `npx skills add`: modelling, materials, light, rigging, animation, clothing, hair, simulation, weather, geometry nodes, splats, compositing, video, export and checks. Start with `blender-core`. **Needs Blender 5.2 or newer** (`BLENDER_EXE` picks the program). Its scripts start Blender and write files, and use no internet. Read and scanned here, not yet run.",
    'Clipwing/skills': "Commit `edbefcb`, copied by hand (not in `skills-lock.json`; update by copying `skills/real-sfx` again). The upstream repo has **no licence file**. Needs Python 3.9+ (`python` here is uv's 3.12 in `~/.local/bin`) and FFmpeg; `scripts/listen.py install --yes` was run once (its own `vendor/venv` with onnxruntime + numpy, and `yamnet.onnx`, ~45 MB). It writes `config.json`, `library_index.json`, taste files and the venv into its own folder; those are git-ignored. The library is `D:/Sounds/CC0-Library` (`catalog.csv` gives each sound its type). Its description is 1240 characters, over the 1024 the skills spec recommends, so Claude Code may list it by its heading only; `video-sound-design` triggers it.",
    'Leonxlnx/earshot': "MIT, commit `7a7f7c5`. The two skills are copied by hand from `skills/` (not in `skills-lock.json`). The tool itself is a uv tool: `uv tool install --python 3.12 \"earshot[listen,mcp,measure,images] @ git+https://github.com/Leonxlnx/earshot@7a7f7c5\"`, then `earshot doctor --fetch` (CLAP + AST listening models, ~1.1 GB download into `~/.cache/earshot`). The `earshot` MCP server (`earshot mcp`, `EARSHOT_THREADS=3`) is in `opencode.jsonc.example` and `setup-claude-code.ps1`. `real-sound`'s scripts need a Python with earshot importable: `%APPDATA%/uv/tools/earshot/Scripts/python.exe`. The optional `llm` critique uploads audio to Gemini only with your key and `--yes-upload`.",
    'nextlevelbuilder/ui-ux-pro-max-skill': "MIT, commit `320c80e`. All 7 skills from the upstream `.claude/skills/` folder, installed with `npx skills add`. `ui-ux-pro-max`, `ui-styling`, `design-system`, `brand` and `design` run Python 3 scripts over local data. `design`'s logo and icon generation calls Gemini, Atlas Cloud, MuAPI, MartLLM (key `UBERLLM_API_KEY`) or WorldRouter, and only with an API key you set (`GEMINI_API_KEY` etc.). `design`, `brand` and `slides` have broad names; for .pptx files use `pptx`. Example: *\"/ui-ux-pro-max pick a style and palette for a fintech dashboard\"*.",
    'pbakaus/impeccable': "Apache-2.0, commit `baf94cc`. The single `impeccable` skill, installed with `npx skills add` (upstream path `.agents/skills/impeccable`). The first use after an update downloads the author's helper program into `~/.impeccable` and checks its checksum. Its optional design hook and `npx impeccable detect` CLI are not installed. Its description matches almost any frontend work; best for critique, audit and polish of an existing UI.",
    'Nutlope/hallmark': "MIT, commit `04977e1`, installed with `npx skills add`. For new pages and sites; it only touches an existing design when you name it (`/hallmark redesign <path>`). Node 18+. `scripts/imagegen.mjs` generates images through Together AI and needs `TOGETHER_API_KEY`; the browser checks (`sloplint --render`, screenshots) also need `npm i -g puppeteer-core` and Chrome; without them the static checks still run.",
    'google-labs-code/stitch-skills': "Apache-2.0, commit `5f0a59a`, copied by hand from the three plugins (not in `skills-lock.json`; update by copying again, then put the renames and the \"Local rule\" line of `remotion` back). Upstream names like `stitch::generate-design` are saved as `stitch-generate-design` (folder and `name:`), with their `stitch::` cross-references and links to each other rewritten to match; the other 8 keep their upstream names because other skills refer to them. **15 of the 16 need the Stitch MCP server**, (`stitch`, `https://stitch.googleapis.com/mcp`), configured by `opencode.jsonc.example` and `setup-claude-code.ps1`. It reads your key from the `STITCH_API_KEY` environment variable: create a key in your Stitch account settings, save it as a user environment variable, then restart both tools (the README's Stitch MCP section has the command). `shadcn-ui` works without it. Some scripts download Stitch assets with `curl`.",
    'viettranx/3dviz-pro-max': "MIT, commit `d077e0e`, installed with `npx skills add` (the whole `skills/3dviz-pro-max/` folder, 12 MB). Builds 3D scenes with Three.js or Blender. Its helpers are local Python 3 scripts (`search.py`, `host-probe.py`, `capture.py`). Example: *\"Build an interactive 3D model of a heart with labelled chambers\"*.",
    'emilkowalski/skills': "Emil Kowalski's UI, animation and design-engineering skills (MIT, commit `82d613b`). Markdown only, no scripts. All 23 of the author's skills. 22 were installed with `npx skills add emilkowalski/skills --skill <names> --agent opencode -y` and are in `skills-lock.json`. Upstream `prototype` clashes with mattpocock's `prototype`, so it was copied by hand as **`emil-prototype`** (only its `name:` line changed, not in `skills-lock.json`; `npx skills update` won't refresh it). `ask-emil` still says `/prototype`; use `/emil-prototype` for Emil's version. `ask-emil`, `pick-ui-library`, `emil-prototype`, `learn-taste` and `review-animations` set `disable-model-invocation: true`, so they only run when you type them. Example: *\"/pick-ui-library I need toasts and a command menu\"*, *\"/review-animations on this diff\"*, *\"break-ui the user card\"*.",
    'Jakeschincariol/instagram-agent-skill': "MIT, commit `d03c56b`, installed with `npx skills add`. They write and score text; none logs in, posts or sends. Start with `ig-reel`, `ig-caption` or `ig-plan`. Their notes live in `~/.claude/instagram/` (`voice.md`, `swipe.md`, `log.md`). The six Python scripts use only the standard library and stay offline; the lines marked `Local fix` (UTF-8 on Windows, joiners kept for Hindi, Persian and emoji) must be put back after an update.",
    'TiElixir/blender-anything': "MIT, commit `6b7f379`, installed with `npx skills add`. Needs Blender, ffmpeg, Python 3.10+ and one known size in the room. The author asks for Blender 5; the sample scene also works in 4.5.10. It works on this computer; the agent does look at frames of the video. Mirrors, glass and trees work badly. Example: *\"Rebuild this room from living-room.mp4. The floor tiles are 60 cm.\"*",
    'DanteboIz420/immersive-section-skill': "**Not open source:** its own licence, commit `ff352f7`, installed with `npx skills add`. Free for client work, and what you build is yours. It may be shared only free of charge, with its `LICENSE` and a link to [the original](https://github.com/DanteboIz420/immersive-section-skill), and never sold or put in a paid product.",
    'multica-ai/andrej-karpathy-skills': "MIT by its README (no licence file), commit `2c60614`. The skill was installed with `npx skills add`; `EXAMPLES.md`, `CLAUDE.md`, both READMEs, `CURSOR.md` and the Cursor rule were copied by hand. The four rules are also in `AGENTS.md`, section 16, so they are always on. To use them in another project, copy its `CLAUDE.md` there.",
    'doorlessai/explainer-video': "MIT, commit `e01d841`, installed with `npx skills add`. Only the entry point is stored here; the engine with the 133 styles (about 520 MB) is a clone in `~/.cache/doorlessai/explainer-video`, set up as the README says. The `Local note` in its `SKILL.md` names Edge and the Python with the voice package. The free voice sends the narration to Microsoft's speech service.",
    'xikhar/pixelcore': "MIT, commit `8c77ab4`, installed with `npx skills add` (17 MB, mostly example pictures). Node 22+ and Edge, nothing else to install. Two lines in `scripts/harness.mjs` marked `Local fix` find Edge and use Vulkan. It plans 45 minutes for a still and 90 for a loop or game unless you name a time.",
    'Jakeschincariol/founder-skill': 'Run in order for a new business idea: `founder-board` → `founder-competitors` → `founder-consumer` → `founder-pricing` → `founder-offer` → `founder-cfo` → `founder-marketing` → `founder-plan` (upstream order), with `founder-brand`, `founder-ops` and `founder-launch` whenever you need them before the plan. They write into a `founder/` folder in the current directory. The Python helpers (`founder-cfo`, `founder-consumer`, `founder-pricing`, `founder-plan`) use only the standard library and local files; `founder-plan/compile.py` imports `../founder-cfo/unit_economics.py`, so keep the folders side by side.',
}

LEMO = '''Makes a short film entirely in code (drawing, score, voice, mix, MP4) in one of 99 styles. Start it with `/lemo-opuscar` alone to get the guided menu, or ask directly: *"Make a 45-second Watercolor Brush film about my family's coffee farm."* Browse the styles in the [gallery](https://lemomo-ai.github.io/lemo-opuscar/). Films go in a `<name>/` folder where you started the agent.

**About `scripts/setup.sh`:** only the 17 KB skill (`SKILL.md` + `scripts/setup.sh`) is stored here. The agent runs the script itself; you don't need to run it, but you can (in Git Bash):

| Command | What it does |
|---|---|
| `sh .agents/skills/lemo-opuscar/scripts/setup.sh` | First run: sparse-clones the style library (guides, `core/` tools, every `STYLE.md`, no demo films) into `~/lemo-opuscar`. Later runs update it. Reports missing system tools and prints `LIB=<path>`. |
| `… setup.sh deps` | Installs the core packages inside the library: npm packages, Playwright's headless Chromium and a Python `.venv`. A few minutes the first time. |
| `… setup.sh deps voice music` | Adds text-to-speech (plus its voice model) and the music tier, only when a film needs them. |
| `… setup.sh demo <slug>` | Adds one style's demo source and poster, for reference. |

- Set `LEMO_OPUSCAR_HOME` to keep the library somewhere other than `~/lemo-opuscar`. Your own styles live in `~/lemo-my-styles/` and survive updates.
- Needs Node 20+, ffmpeg 7+ and Python 3.11+ (or `uv`); the script reports these but never installs system software. Styles marked ✦ also need an image generator.
- The script downloads from GitHub, npm, PyPI and Playwright; `edge-tts` Chinese narration sends text to Microsoft and is only used if you agree.
- Uninstall: delete `.agents/skills/lemo-opuscar`, the `~/.claude/skills/lemo-opuscar` junction and `~/lemo-opuscar`.
- Licence: code MIT, Markdown (including `SKILL.md`) CC BY-NC 4.0, i.e. non-commercial.
- **Not installed:** upstream also has `tools/directory/SKILL.md`, a second skill with the same name. It is the source of the Claude plugin-directory edition, which bundles the library in a `library/` folder instead of downloading it. In the repository it is an unbuilt template (`{STYLES}` / `{VERSION}` placeholders, no `library/`), so it would not work here, and two skills with one name would clash. Use this one, or install the full plugin instead (`claude plugin marketplace add lemomo-ai/lemo-opuscar`, then `claude plugin install lemo-opuscar@lemolab`), not both.
'''

for src in order:
    if src not in groups:
        continue
    items = sorted(groups[src])
    w(f'## [{src}](https://github.com/{src}) ({len(items)})\n')
    if src in notes:
        w(notes[src] + '\n')
    if src == 'lemomo-ai/lemo-opuscar':
        w(LEMO)
    w('| Skill | What it does | Local path |')
    w('|---|---|---|')
    for name, url, desc, path in items:
        flag = ' *(not linked in Claude Code)*' if (src, name) in skip_claude else ''
        w(f'| [`{name}`]({url}){flag} | {short(desc)} | `{path}` |')
    w('')

open(os.path.join(root, 'docs', 'SKILLS.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
print(total, {k: len(v) for k, v in groups.items()})

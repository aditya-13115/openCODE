"""Copy the skill packs named in skill-packs.json into .agents/skills, one flat folder per skill.

  python import-skill-packs.py            add the skills that are missing
  python import-skill-packs.py --update   also write the pinned version over the skills added by this script
  python import-skill-packs.py --check    change nothing, only report
  --clones DIR                            use clones already in DIR/<repository name>

These packs are built as plugins, with skills nested in folders that point at each other. OpenCode and
Claude Code read one flat folder here, so on the way in this script:
  - keeps one copy of a skill the pack holds twice, and leaves out the names under "skip";
  - renames what would clash or be too general without its plugin's name ("rename");
  - points every path that leaves a skill's folder at the flat neighbour, a copied file or the page on GitHub;
  - leaves out plugin files (.claude-plugin, .mcp.json), so no hook or server of a pack is ever switched on.
It never touches a skill folder it did not add, and never deletes a file. Standard library and Git only.
"""
import collections
import json
import os
import posixpath
import re
import subprocess
import sys
import tempfile

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ROOT = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.join(ROOT, '.agents', 'skills')
CONFIG = os.path.join(ROOT, 'skill-packs.json')
CODE = ('.py', '.sh', '.js', '.mjs', '.json')  # commands and the "replace" rules only; their paths are never guessed at
TEXT = (*CODE, '.md', '.yaml', '.yml', '.txt', '.template', '.html', '')
PLUGIN_FILES = re.compile(r'(^|/)(\.claude-plugin|\.codex-plugin|\.cursor-plugin|\.antigravity-plugin)/|(^|/)\.mcp\.json$')
PATH = re.compile(r'(?<![\w./}-])(?:\$\{CLAUDE_PLUGIN_ROOT\}|\$CLAUDE_PLUGIN_ROOT|\.\.)(?:/[\w.@-]+)+/?')
ROOTED = re.compile(r'(?<![\w./<>}-])[a-z][\w-]*(?:/[\w.@-]+)+/?')  # written from the top of the pack, or of its plugin
COMMAND = re.compile(r'(?<![\w/:.])/([a-z][\w-]*):([a-z][\w-]*)')


def git(folder, *args):
    return subprocess.run(['git', '-C', folder, *args], check=True, capture_output=True, text=True, encoding='utf-8').stdout


def clone(source, commit, clones):
    """A checkout of exactly this commit, with the author's line endings."""
    folder = os.path.join(clones, source.split('/')[1])
    if not os.path.isdir(folder):
        os.makedirs(folder)
        git(folder, 'init', '-q')
        for key, value in (('core.autocrlf', 'false'), ('core.symlinks', 'false'), ('core.longpaths', 'true')):
            git(folder, 'config', key, value)
        git(folder, 'fetch', '-q', '--depth', '1', f'https://github.com/{source}.git', commit)
        git(folder, 'checkout', '-q', 'FETCH_HEAD')
    if git(folder, 'rev-parse', 'HEAD').strip() != commit:
        sys.exit(f'{folder} is not at {commit}')
    return folder


class Pack:
    def __init__(self, source, conf, folder):
        self.source, self.conf, self.folder = source, conf, folder
        self.rename, self.skip = conf.get('rename', {}), conf.get('skip', {})
        self.files, self.links = {}, {}
        for line in git(folder, 'ls-files', '-s').splitlines():
            mode, path = line.split()[0], line.split('\t', 1)[1]
            (self.links if mode == '120000' else self.files)[path] = mode
        self.links = {p: posixpath.normpath(posixpath.join(posixpath.dirname(p), self.read(p).decode().strip())) for p in self.links}
        self.folders = {posixpath.dirname(p) for p in self.files} | {''}
        for f in list(self.folders):
            while f:
                f = posixpath.dirname(f)
                self.folders.add(f)
        self.owner, self.home = {}, {}
        found = collections.defaultdict(list)
        only = conf.get('only')
        for p in self.files:
            if posixpath.basename(p) == 'SKILL.md' and posixpath.dirname(p) and not p.startswith('.') and not re.match(conf.get('ignore', r'(?!)'), p):
                d = posixpath.dirname(p)
                if only is None or posixpath.basename(d) in only:
                    found[posixpath.basename(d)].append(d)
        for name, places in found.items():
            for d in places:
                self.owner[d] = name
            # held twice: the copy in the shared <area>/skills folder, whose neighbours are the other skills
            self.home[name] = sorted(places, key=lambda d: (d.count('/'), d))[0]

    def read(self, path):
        with open(os.path.join(self.folder, path), 'rb') as f:
            return f.read()

    def plugin(self, d):
        """The plugin folder around a skill folder."""
        while d and f'{d}/.claude-plugin/plugin.json' not in self.files:
            d = posixpath.dirname(d)
        return d

    def real(self, path):
        """Normal path in the repository, through its links; None when there is no such file or folder."""
        path = posixpath.normpath(path)
        for link, target in self.links.items():
            if path == link or path.startswith(link + '/'):
                path = target + path[len(link):]
        return path if path in self.files or path in self.folders else None

    def skill_at(self, path):
        """(skill, rest of the path) for a path in a skill, or for a plugin folder named after its only skill."""
        d = path
        while d:
            if d in self.owner:
                return self.owner[d], path[len(d):].lstrip('/')
            d = posixpath.dirname(d)
        name = posixpath.basename(path)
        return (name, '') if self.owner.get(f'{path}/skills/{name}') else (None, '')

    def final(self, name):
        return self.rename.get(name, name)

    def github(self, path):
        kind = 'blob' if path in self.files else 'tree'
        return f'https://github.com/{self.source}/{kind}/{self.conf["commit"]}/{path}'


def convert(pack, name):
    """{path in the new folder: bytes} for one skill, and the places that need a look."""
    home, new, plugin = pack.home[name], pack.final(name), pack.plugin(pack.home[name])
    shared = [re.compile(p) for p in pack.conf.get('shared', [])]
    todo = [(p, p[len(home) + 1:]) for p in pack.files if p.startswith(home + '/') and not PLUGIN_FILES.search(p[len(home):])]
    for source, target in pack.conf.get('extra', {}).get(name, {}).items():
        todo += [(p, target + p[len(source):]) for p in pack.files if p == source or p.startswith(source + '/')]
    if plugin and plugin != home:
        todo += [(p, posixpath.basename(p)) for p in pack.files if re.fullmatch(re.escape(plugin) + r'/LICENSE(\.\w+)?', p)]
    placed = {}
    for source, target in todo:
        placed.setdefault(source, target)
    out, notes = {}, []
    self_folder = os.path.join(pack.folder, home)

    def locate(path):
        """Where a file of the pack is after the import: ('here'|'near', path from this skill) or ('web', url)."""
        if path in placed:
            return 'here', placed[path]
        if path == home or path.startswith(home + '/'):
            return 'here', path[len(home) + 1:]
        for source, target in pack.conf.get('extra', {}).get(name, {}).items():
            if path == source or path.startswith(source + '/'):
                return 'here', target + path[len(source):]
        if any(p.match(path) for p in shared):
            for p in pack.files:
                if (p == path or p.startswith(path + '/')) and p not in placed:
                    placed[p] = 'shared/' + p[len(plugin) + 1:]
                    todo.append((p, placed[p]))
            return 'here', 'shared/' + path[len(plugin) + 1:]
        if path == posixpath.dirname(home):
            return 'near', '..'
        owner, rest = pack.skill_at(path)
        if owner:
            neighbour = pack.final(owner)
            if owner not in pack.skip or os.path.exists(os.path.join(SKILLS, neighbour, rest)):
                return 'near', posixpath.join('..', neighbour, rest).rstrip('/')
        return 'web', pack.github(path)

    def rewrite(text, source, target):
        # data whose paths are run from one place: written from the skills folder instead of this skill
        flat = any(re.match(p, source) for p in pack.conf.get('from_skills_folder', []))

        def path(m):
            token = m[0].rstrip('.')
            tail = m[0][len(token):]
            if token.startswith('$'):
                tries = [posixpath.join(plugin, token.split('/', 1)[1])]
            else:
                tries = [posixpath.join(posixpath.dirname(source), token), posixpath.join(home, token)]
            for i, attempt in enumerate(tries):
                hit = pack.real(attempt)
                if not hit:
                    continue
                kind, place = locate(hit)
                if kind == 'web':
                    return m[0] if token.startswith('$') else place + tail
                base = posixpath.dirname(target) if i == 0 and not token.startswith('$') else ''
                slash = '/' if token.endswith('/') and place else ''
                if not token.startswith('$') and posixpath.normpath(posixpath.join(base, token)) == posixpath.normpath(place or '.'):
                    return m[0]
                return written(m, place) + slash + tail
            return m[0]

        def written(m, place):
            if flat:
                return posixpath.normpath(posixpath.join(new, place))
            if m.string[max(0, m.start() - 2):m.start()] == '](':
                return posixpath.relpath(place or '.', posixpath.dirname(target) or '.')
            return f'<this skill>/{place}'.rstrip('/')

        def rooted(m):
            token = m[0].rstrip('./')
            tail = m[0][len(token):]
            if os.path.exists(os.path.join(self_folder, *token.split('/'))):  # already right inside this skill
                return m[0]
            for start in ('', plugin) if token.startswith('skills/') else ('',):
                hit = pack.real(posixpath.join(start, token))
                if hit and (hit in pack.files or pack.skill_at(hit)[0]):
                    kind, place = locate(hit)
                    return (place if kind == 'web' else written(m, place)) + tail
            return m[0]

        def command(m):
            prefix, word = m[1], m[2]
            area = pack.conf.get('commands', {}).get(prefix)
            for old in (word, f'{prefix}-{word}'):
                if area and pack.home.get(old, '').startswith(area + '/'):
                    return '/' + pack.final(old)
            return m[0]

        text = COMMAND.sub(command, text)
        if posixpath.splitext(target)[1].lower() not in CODE:
            text = ROOTED.sub(rooted, PATH.sub(path, text))
        elif flat:
            text = ROOTED.sub(rooted, text)
        for rule in pack.conf.get('replace', []):
            if re.match(rule['in'], source):
                text = re.sub(rule['find'], rule['with'], text)
        return text

    i = 0
    while i < len(todo):  # shared files found on the way are added to the end
        source, target = todo[i]
        i += 1
        data = pack.read(source)
        if posixpath.splitext(target)[1].lower() in TEXT and b'\0' not in data[:8000]:
            try:
                text = data.decode('utf-8')
            except UnicodeDecodeError:
                notes.append(f'{new}/{target}: not UTF-8, copied as it is')
            else:
                changed = rewrite(text, source, target)
                if target == 'SKILL.md':
                    named = re.search(r'(?m)^name:[ \t]*(.*?)[ \t]*\r?$', changed)
                    if not named:
                        notes.append(f'{new}: no name in its header')
                    elif named[1].strip('"\'') != new:
                        changed = changed[:named.start(1)] + new + changed[named.end(1):]
                    said = re.search(r'(?m)^description:[ \t]+([^\s"\'>|\[{].*: .*?)[ \t]*$', changed.split('\n---', 1)[0])
                    if said:  # an unquoted ": " is not valid YAML, and a strict reader drops the skill
                        changed = changed[:said.start(1)] + json.dumps(said[1], ensure_ascii=False) + changed[said.end(1):]
                for patch in pack.conf.get('patches', []):
                    if patch['file'] == f'{new}/{target}':
                        if changed.count(patch['find']) != 1:
                            sys.exit(f'Patch for {patch["file"]} no longer fits; nothing written for this skill.')
                        changed = changed.replace(patch['find'], patch['with'])
                data = changed.encode('utf-8')
                if '${CLAUDE_PLUGIN_ROOT}' in changed:
                    notes.append(f'{new}/{target}: still names CLAUDE_PLUGIN_ROOT')
        if target in out and out[target] != data:
            sys.exit(f'{new}: two different files want the name {target}')
        out[target] = data
    return out, notes


def main():
    check, update = '--check' in sys.argv, '--update' in sys.argv
    with open(CONFIG, encoding='utf-8') as f:
        config = json.load(f)
    ours = config.setdefault('skills', {})
    clones = sys.argv[sys.argv.index('--clones') + 1] if '--clones' in sys.argv else tempfile.mkdtemp(prefix='skill-packs-')
    plan, count = {}, collections.Counter()
    for source, conf in config['packs'].items():
        pack = Pack(source, conf, clone(source, conf['commit'], clones))
        for word in [*pack.rename, *pack.skip, *conf.get('only', [])]:
            if word not in pack.home:
                sys.exit(f'{source} has no skill named {word}')
        for name in sorted(pack.home):
            if name in pack.skip:
                count['skipped'] += 1
                continue
            new = pack.final(name)
            if new in plan:
                sys.exit(f'{new} is wanted by {plan[new][0].source} and {source}')
            if os.path.exists(os.path.join(SKILLS, new)) and ours.get(new, {}).get('source') != source:
                sys.exit(f'{new} already exists and was not added by this script; add it to "skip" or "rename" for {source}')
            plan[new] = (pack, name)
    for new, (pack, name) in sorted(plan.items()):
        folder = os.path.join(SKILLS, new)
        there = os.path.exists(folder)
        files, notes = convert(pack, name)
        for note in notes:
            print('  look at', note)
        count['files'] += len(files)
        if there and not update:
            count['already there'] += 1
            continue
        count['written' if not check else 'would write'] += 1
        if check:
            continue
        for target, data in files.items():
            path = os.path.join(folder, *target.split('/'))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'wb') as f:
                f.write(data)
        if there:
            for dp, _, names in os.walk(folder):
                for n in names:
                    rel = os.path.relpath(os.path.join(dp, n), folder).replace(os.sep, '/')
                    if rel not in files and 'node_modules/' not in rel and '__pycache__/' not in rel:
                        print(f'  no longer in the pack, left in place: {new}/{rel}')
        ours[new] = {'source': pack.source, 'path': pack.home[name]}
    if not check:
        config['skills'] = dict(sorted(ours.items()))
        text = json.dumps(config, indent=2, ensure_ascii=False) + '\n'
        with open(CONFIG, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
    print(dict(count), '| clones in', clones)


main()

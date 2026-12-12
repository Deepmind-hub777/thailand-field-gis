"""Generate one offline HTML distribution from named public inputs only."""
import argparse
import json
import re
from validate import check, load, read, require, ROOT

SCRIPTS = (
    'map/geography', 'analysis/indicators', 'interface/study',
    'interface/state', 'interface/compare', 'interface/controls',
    'map/render', 'interface/details', 'interface/events',
)


def source(path):
    p = ROOT / 'src' / path
    require(not p.is_symlink() and p.resolve().is_relative_to(ROOT / 'src'), 'Unexpected source')
    return p.read_text(encoding='utf8')


def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(',', ':')).replace('<', r'\u003c')


def build():
    db = check(load())
    languages = {lang: read('i18n/' + lang + '.json') for lang in ['en', 'zh']}
    scripts = '\n'.join(source(part + '.js') for part in SCRIPTS)
    keys = set(re.findall(r"""\btr\(["'](\w+)["']\)""", scripts))
    for messages in languages.values():
        require(set(messages) == keys, 'Translation key mismatch')
        for key, text in messages.items():
            require(type(text) in (list, str), 'Message type')
            for line in text if isinstance(text, list) else [text]:
                require(isinstance(line, str) and not re.search(r'[<>"@]|https?://',line), 'Unsafe translation: ' + key)
    for key, en in languages['en'].items():
        zh = languages['zh'][key]
        require(type(zh) is type(en) and (type(en) != list or len(zh) == len(en)), 'Language parity')
    shell = source('interface/shell.html')
    css = source('interface/style.css')
    bundle = 'const db=' + encode(db) + ';\nconst messages=' + encode(languages) + ';\n' + scripts
    require('</script' not in bundle.lower() and '</style' not in css.lower(), 'Unexpected markup')
    return shell.replace('/*CSS*/', css).replace('/*APP*/', bundle).encode('utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='fail if the tracked distribution differs')
    opts = parser.parse_args()
    result = build()
    target = ROOT / 'index.html'
    require(not target.is_symlink(), 'Unexpected destination')
    if opts.check:
        require(target.read_bytes() == result, 'Rebuild index.html')
    else:
        target.write_bytes(result)
    print('Offline distribution:', len(result), 'bytes')

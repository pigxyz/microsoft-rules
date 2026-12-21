"""Generate ordered classical rules with no network access."""
import argparse
import re
from pathlib import Path

root = Path(__file__).resolve().parent
groups = {}
seen = set()
for line in (root / 'domains.txt').read_text().splitlines():
    if re.fullmatch(r'\[[A-Za-z-]+\]', line):
        name = line[1:-1]
        if name in groups:
            raise ValueError(name)
        groups[name] = []
        continue
    host = line.lstrip('=')
    if not re.fullmatch(r'=?([a-z0-9-]+\.)+[a-z]+', line) or line in seen:
        raise ValueError(line)
    if host in {'live.com','microsoft.com','windows.net','akamaihd.net','cloud.microsoft','azureedge.net'}:
        raise ValueError(host)
    seen.add(line)
    groups[name].append(('DOMAIN' if line.startswith('=') else 'DOMAIN-SUFFIX') + ',' + host)

def match(host):
    for group, rules in groups.items():
        for rule in rules:
            kind, target = rule.split(',')
            if host == target or (kind == 'DOMAIN-SUFFIX' and host.endswith('.' + target)):
                return group

if groups['OneDrive-Web'] != ['DOMAIN,onedrive.live.com'] or match('onedrive.live.com') != 'OneDrive-Web':
    raise ValueError('Unexpected web scope')
for host in ['a.b.onedrive.live.com','a.files.1drv.com','d.docs.live.net','storage.live.com','a.livefilestore.com']:
    if match(host) != 'OneDrive-Storage':
        raise ValueError(host)
for host in ['unrelated.live.com','other.microsoft.com','onedrive.live.com.example.org']:
    if match(host):
        raise ValueError(host)
parser = argparse.ArgumentParser()
parser.add_argument('--check', action='store_true')
for_check = parser.parse_args().check
for name, rules in groups.items():
    files = {'Surge/'+name+'.list': ''.join(r+'\n' for r in rules),
             'Mihomo/'+name+'.yaml': 'payload:\n'+''.join("  - '"+r+"'\n" for r in rules)}
    for key, data in files.items():
        dest = root / 'rule' / key
        if for_check:
            if dest.read_bytes() != data.encode():
                raise SystemExit(key)
        else:
            dest.parent.mkdir(exist_ok=True, parents=True)
            dest.write_bytes(data.encode())
print(len(groups), 'groups,', len(seen), 'rules')

"""Build a local V6.8.5 / V6.8.6 Noble selector without touching the game."""
import csv
import json
import os
import shutil
import tempfile
from pathlib import Path

from kit683 import BUILD, SRC, digest

TRUSTED = 'E136C7453F47F0D9148036BA16D0205D61341B952060B135CF3EBC1100DDD2F9'
FIXED = {'01_Materials': '67', '02_Outfit': '84', '03_Face': '85', '04_Hair': '82'}
EXT = ('pak', 'ucas', 'utoc')


def verify_reports(noble):
    def report(folder, file):
        return json.loads((BUILD / folder / file).read_text(encoding='utf-8-sig'))

    front = report('Front686', 'front.json')
    tail = report('Flux686', 'tail-rest-Flux686/tail.json')
    elbow = report('Collision686', 'elbow686.json')
    fall = report('Flux686', 'queda.json')
    run = report('Flux686', 'running.json')
    baseline = report('Flux686', 'control685/running.json')
    tag = 'DragonD_05_Noble_P.ucas'
    current = digest(noble / tag).lower()
    old = digest(BUILD / 'Teste-V6.8.5/dados/85' / tag).lower()
    if any(h.lower() != current for h in (front['hair_sha256'], elbow['sha256']['hair'],
            tail['sha256']['hair'], fall['686']['hair'], run['hair'])):
        raise ValueError('Stale V6.8.6 test report')
    if old != baseline['hair'].lower() or old != fall['685']['hair'].lower():
        raise ValueError('Unexpected V6.8.5 control')
    if len(front['poses']) != 13 or front['eye_rays_per_pose'] < 252 or any(
            p['eyes_hit'] or p['hits'] for p in front['poses']):
        raise ValueError('Fringe clearance')
    nape = report('Standard686', 'nape.json')
    def coverage(key, expected):
        data = nape['versions'][key]
        if data['ucas_sha256'].lower() != expected or data['short_islands'] != [94, 51]:
            raise ValueError('Unexpected nape input')
        rows = [dict(zip(nape['columns'], row)) for row in data['rows'] if 147 <= row[0] <= 151]
        if len(rows) != 5 or any(row['miss'] for row in rows):
            raise ValueError('Nape coverage gap')
        return sum(row['closest_DLayer0'] for row in rows)
    if coverage('686', current) <= coverage('685', old):
        raise ValueError('Nape join still covered by short ends')
    if not tail['clear_all'] or not elbow['passed']:
        raise ValueError('Arm or tail clearance')
    if not 0 < fall['686']['width_cm']['85'] < fall['685']['width_cm']['85']:
        raise ValueError('Settled width')
    def widths(r):
        if r['frames'] != 120 or r['fps'] != 60:
            raise ValueError('Movement duration')
        return {(row['pitch'], row['flex'], row['name']): row['steady_width_cm'] for row in r['results']}
    a, b = widths(baseline), widths(run)
    if len(b) != 9 or a.keys() != b.keys() or any(not 0 < b[k] < a[k] for k in b):
        raise ValueError('Lower section must fan less in all nine comparisons')
    if any(row['above_pivot'] or row['tip_median_max_displacement_cm'] <= 0 for row in run['results']):
        raise ValueError('Strand movement')


def prepare(out, previous, noble, *, fixture_digest=None):
    """Preserve the previous manifest's fixed hashes and archive both Noble trios."""
    manifest = previous / 'hashes.csv'
    if digest(manifest) != (TRUSTED if fixture_digest is None else fixture_digest):
        raise ValueError('Unexpected V6.8.5 manifest')
    with manifest.open(encoding='ascii', newline='') as stream:
        old = {r['Id']: r['Hash'] for r in csv.DictReader(stream)}
    hashes = {}
    for module, version in FIXED.items():
        for ext in EXT:
            key = f'{version}/DragonD_{module}_P.{ext}'
            hashes[key] = old[key]

    data = out / 'dados'
    for version, source in (('85', previous / '85'), ('86', noble)):
        if source.resolve(strict=True) != source.absolute():
            raise ValueError(f'Unexpected source link {source}')
        folder = data / version
        folder.mkdir(parents=True)
        for ext in EXT:
            name = f'DragonD_05_Noble_P.{ext}'
            key = f'{version}/{name}'
            sha = digest(source / name)
            if version == '85' and sha != old[key]:
                raise ValueError(f'Changed V6.8.5 archive {key}')
            if version == '86' and ext == 'ucas' and sha == old[f'85/{name}']:
                raise ValueError('Unchanged Noble content')
            shutil.copyfile(source / name, folder / name)
            if digest(folder / name) != sha:
                raise ValueError(f'Copy failed for {key}')
            hashes[key] = sha

    manifest = data / 'hashes.csv'
    with manifest.open('x', encoding='ascii', newline='') as stream:
        csv.writer(stream).writerows([('Id', 'Hash'), *sorted(hashes.items())])
    launcher = (SRC / 'trocar686.ps1').read_text(encoding='utf-8-sig')
    if launcher.count('@DIGEST@') != 1 or launcher.count('@FIXTURE@') != 1:
        raise ValueError('Expected Noble selector template')
    launcher = launcher.replace('@DIGEST@', digest(manifest))
    launcher = launcher.replace('@FIXTURE@', 'yes' if fixture_digest is not None else 'no')
    (out / 'Trocar.ps1').write_text(launcher, encoding='utf-8-sig')
    for name, mode in [('Escolher', 'Menu'), ('1-Testar-V6.8.6', 'Teste'), ('4-Voltar-V6.8.5', 'Voltar')]:
        (out / (name + '.cmd')).write_text(
            '@echo off\n"%SystemRoot%\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -NoProfile -File '
            f'"%~dp0Trocar.ps1" -Modo {mode}\n'
            'if errorlevel 1 echo Troca interrompida. Confira a mensagem acima.\npause\n', encoding='ascii')
    (out / 'LEIA-ME.txt').write_text("""D  /  V6.8.6    •    Cabelo Noble

Feche Stellar Blade antes da troca e deixe o kit na unidade E, fora da pasta do jogo.
Abra Escolher.cmd ou use um dos dois atalhos numerados.

1    Ativa o Noble Elegance da V6.8.6.
4    Restaura o Noble Elegance da V6.8.5.
0    Fecha o menu sem trocar arquivos.

No salão, escolha Noble Elegance. Para avaliar o contato com os braços, use Planet Diving Suit (7th).
O seletor confere os cinco módulos da D e troca apenas o 05. O rosto V6.8.5, a roupa V6.8.4,
o cabelo base e os materiais compartilhados permanecem instalados.

Preserve a pasta dados e as cópias em copias. Antes de usar o seletor da V6.8.5, escolha 4 aqui.
""", encoding='utf-8-sig')


if __name__ == '__main__':
    kit = BUILD / 'Teste-V6.8.6'
    if kit.exists():
        raise FileExistsError(kit)
    verify_reports(BUILD / 'Flux686/DragonD_Noble_Experimental')
    with tempfile.TemporaryDirectory(prefix='stage-686-', dir=BUILD) as stage:
        out = Path(stage) / kit.name
        out.mkdir()
        prepare(out, BUILD / 'Teste-V6.8.5/dados', BUILD / 'Flux686/DragonD_Noble_Experimental')
        os.rename(out, kit)
    print('Checked 18 file digests. Only module 05 can switch.', kit)

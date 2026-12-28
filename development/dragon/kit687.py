"""Build a local V6.8.6 / V6.8.7 Noble selector without touching the game."""
import csv
import json
import os
import shutil
import tempfile
from pathlib import Path

from kit683 import BUILD, SRC, digest

TRUSTED = 'CC4061129276FB95C5365D3E96A7942F8967C36D7A327F69598BBC71226E3434'
FIXED = {'01_Materials': '67', '02_Outfit': '84', '03_Face': '85', '04_Hair': '82'}
EXT = ('pak', 'ucas', 'utoc')


def verify_reports(noble, *, root=BUILD):
    def report(path):
        return json.loads((root / path).read_text(encoding='utf-8-sig'))

    front = report('Front687/front.json')
    tail = report('Flux687/tail-rest-Flux687/tail.json')
    elbow = report('Collision687/elbow687.json')
    pitch = report('Rear687/pitch-Flux687/pitch.json')
    run = report('Flux687/running.json')
    current = digest(noble / 'DragonD_05_Noble_P.ucas')
    for name, sha in (('front', front['hair_sha256']), ('tail', tail['sha256']['hair']),
                      ('pitch', pitch['sha256']['hair']), ('elbow', elbow['sha256']['hair']), ('run', run['hair'])):
        if sha.upper() != current:
            raise ValueError(f'Stale V6.8.7 test report: {name}')
    poses = front['poses']
    if len(poses) != 13 or front['eye_rays_per_pose'] < 252 or any(
            p['eyes_hit'] or p['hits'] for p in poses):
        raise ValueError('Fringe clearance')
    if not tail['clear_all']:
        raise ValueError('Tail clearance')
    if (not pitch['clear_all'] or pitch['samples'] != 121 or pitch['pitch_degrees'] != 15
            or set(pitch['layers']) != {f'DLayer{i}' for i in range(3)}):
        raise ValueError('Pitch clearance')
    for layer in pitch['layers'].values():
        m = layer['mobility']
        if not m['last_10cm']['peak_departure_median_cm'] > m['middle']['peak_departure_median_cm']:
            raise ValueError('Tip mobility under pitch')
    if not elbow['passed'] or len(elbow['cases']) != 18:
        raise ValueError('Arm clearance')
    cases = {(pitch, flex, f'DLayer{layer}') for pitch, flex in ((25, 0), (30, 15), (35, 30))
             for layer in range(3)}
    rows = run['results']
    if (run['frames'] != 120 or run['fps'] != 60 or len(rows) != len(cases)
            or {(r['pitch'], r['flex'], r['name']) for r in rows} != cases):
        raise ValueError('Incomplete movement report')
    if any(r['above_pivot'] or not r['tip_median_max_displacement_cm'] > 0 for r in rows):
        raise ValueError('Strand movement')


def prepare(out, previous, noble, *, fixture_digest=None):
    """Preserve the previous manifest's fixed hashes and archive both Noble trios."""
    manifest = previous / 'hashes.csv'
    if digest(manifest) != (TRUSTED if fixture_digest is None else fixture_digest):
        raise ValueError('Unexpected V6.8.6 manifest')
    with manifest.open(encoding='ascii', newline='') as stream:
        old = {r['Id']: r['Hash'] for r in csv.DictReader(stream)}
    hashes = {}
    for module, version in FIXED.items():
        for ext in EXT:
            key = f'{version}/DragonD_{module}_P.{ext}'
            hashes[key] = old[key]

    data = out / 'dados'
    for version, source in (('86', previous / '86'), ('87', noble)):
        if source.resolve(strict=True) != source.absolute():
            raise ValueError(f'Unexpected source link {source}')
        folder = data / version
        folder.mkdir(parents=True)
        for ext in EXT:
            name = f'DragonD_05_Noble_P.{ext}'
            key = f'{version}/{name}'
            sha = digest(source / name)
            if version == '86' and sha != old[key]:
                raise ValueError(f'Changed V6.8.6 archive {key}')
            if version == '87' and ext == 'ucas' and sha == old[f'86/{name}']:
                raise ValueError('Unchanged Noble content')
            shutil.copyfile(source / name, folder / name)
            if digest(folder / name) != sha:
                raise ValueError(f'Copy failed for {key}')
            hashes[key] = sha

    manifest = data / 'hashes.csv'
    with manifest.open('x', encoding='ascii', newline='') as stream:
        csv.writer(stream).writerows([('Id', 'Hash'), *sorted(hashes.items())])
    launcher = (SRC / 'trocar687.ps1').read_text(encoding='utf-8-sig')
    if launcher.count('@DIGEST@') != 1 or launcher.count('@FIXTURE@') != 1:
        raise ValueError('Expected Noble selector template')
    launcher = launcher.replace('@DIGEST@', digest(manifest))
    launcher = launcher.replace('@FIXTURE@', 'yes' if fixture_digest is not None else 'no')
    (out / 'Trocar.ps1').write_text(launcher, encoding='utf-8-sig')
    for name, mode in [('Escolher', 'Menu'), ('1-Testar-V6.8.7', 'Teste'), ('4-Voltar-V6.8.6', 'Voltar')]:
        (out / (name + '.cmd')).write_text(
            '@echo off\n"%SystemRoot%\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -NoProfile -File '
            f'"%~dp0Trocar.ps1" -Modo {mode}\n'
            'if errorlevel 1 echo Troca interrompida. Confira a mensagem acima.\npause\n', encoding='ascii')
    (out / 'LEIA-ME.txt').write_text("""D  /  V6.8.7    •    Cabelo Noble

Feche Stellar Blade antes da troca e deixe o kit na unidade E, fora da pasta do jogo.
Abra Escolher.cmd ou use um dos dois atalhos numerados.

1    Ativa o Noble Elegance da V6.8.7.
4    Restaura o Noble Elegance da V6.8.6.
0    Fecha o menu sem trocar arquivos.

No salão, escolha Noble Elegance. Para avaliar o contato com os braços, use Planet Diving Suit (7th).
O seletor confere os cinco módulos da D e troca apenas o 05. O rosto V6.8.5, a roupa V6.8.4,
o cabelo base e os materiais compartilhados permanecem instalados.

Preserve a pasta dados e as cópias em copias. Antes de usar o seletor da V6.8.6, escolha 4 aqui.
""", encoding='utf-8-sig')


if __name__ == '__main__':
    kit = BUILD / 'Teste-V6.8.7'
    if kit.exists():
        raise FileExistsError(kit)
    with tempfile.TemporaryDirectory(prefix='stage-687-', dir=BUILD) as stage:
        out = Path(stage) / kit.name
        out.mkdir()
        prepare(out, BUILD / 'Teste-V6.8.6/dados', BUILD / 'Flux687/DragonD_Noble_Experimental')
        # Verify the staged copy before making the selector available.
        verify_reports(out / 'dados/87')
        os.rename(out, kit)
    print('Checked 18 file digests. Only module 05 can switch.', kit)

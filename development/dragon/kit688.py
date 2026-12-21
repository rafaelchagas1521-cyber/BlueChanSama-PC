"""Build a local V6.8.7 / V6.8.8 Noble selector without touching the game."""
import csv
import json
import os
import shutil
import tempfile
from pathlib import Path

from kit683 import BUILD, SRC, digest

TRUSTED = '8095270E0DCD32CF708ADE1E569DFBE4051CAB36498A6E3CDEB9B724D5EFA752'
FIXED = {'01_Materials': '67', '02_Outfit': '84', '03_Face': '85', '04_Hair': '82'}
EXT = ('pak', 'ucas', 'utoc')


def verify_reports(noble, *, previous=None, root=BUILD):
    """The accepted V6.8.7 rear must be unchanged in this fringe-only update."""
    def report(name):
        return json.loads((root / 'Front688' / name).read_text(encoding='utf-8-sig'))

    if previous is None:
        previous = root / 'Teste-V6.8.7/dados/87'
    front = report('front.json')
    rear = report('rear.json')
    file = 'DragonD_05_Noble_P.ucas'
    current = digest(noble / file)
    for name, data in (('front', front), ('rear', rear)):
        if data['hair_sha256'].upper() != current:
            raise ValueError(f'Stale V6.8.8 test report: {name}')
    if rear['previous_sha256'].upper() != digest(previous / file):
        raise ValueError('Stale V6.8.7 rear reference')
    if rear['identical'] is not True:
        raise ValueError('Rear geometry or physics changed')
    poses = front['poses']
    if any(front.get('profile_688', {}).get(key) != 0
           for key in ('exposed_cap_samples', 'exposed_bun_samples')):
        raise ValueError('Crown coverage')
    if len(poses) < 19 or front['eye_rays_per_pose'] < 252 or any(
            p['eyes_hit'] != [] or p['hits'] != {} for p in poses):
        raise ValueError('Fringe clearance')


def prepare(out, previous, noble, *, fixture_digest=None):
    """Preserve the previous manifest's fixed hashes and archive both Noble trios."""
    manifest = previous / 'hashes.csv'
    if digest(manifest) != (TRUSTED if fixture_digest is None else fixture_digest):
        raise ValueError('Unexpected V6.8.7 manifest')
    with manifest.open(encoding='ascii', newline='') as stream:
        old = {r['Id']: r['Hash'] for r in csv.DictReader(stream)}
    hashes = {}
    for module, version in FIXED.items():
        for ext in EXT:
            key = f'{version}/DragonD_{module}_P.{ext}'
            hashes[key] = old[key]

    data = out / 'dados'
    for version, source in (('87', previous / '87'), ('88', noble)):
        if source.resolve(strict=True) != source.absolute():
            raise ValueError(f'Unexpected source link {source}')
        folder = data / version
        folder.mkdir(parents=True)
        for ext in EXT:
            name = f'DragonD_05_Noble_P.{ext}'
            key = f'{version}/{name}'
            sha = digest(source / name)
            if version == '87' and sha != old[key]:
                raise ValueError(f'Changed V6.8.7 archive {key}')
            if version == '88' and ext == 'ucas' and sha == old[f'87/{name}']:
                raise ValueError('Unchanged Noble content')
            shutil.copyfile(source / name, folder / name)
            if digest(folder / name) != sha:
                raise ValueError(f'Copy failed for {key}')
            hashes[key] = sha

    manifest = data / 'hashes.csv'
    with manifest.open('x', encoding='ascii', newline='') as stream:
        csv.writer(stream).writerows([('Id', 'Hash'), *sorted(hashes.items())])
    launcher = (SRC / 'trocar688.ps1').read_text(encoding='utf-8-sig')
    if launcher.count('@DIGEST@') != 1 or launcher.count('@FIXTURE@') != 1:
        raise ValueError('Expected Noble selector template')
    launcher = launcher.replace('@DIGEST@', digest(manifest))
    launcher = launcher.replace('@FIXTURE@', 'yes' if fixture_digest is not None else 'no')
    (out / 'Trocar.ps1').write_text(launcher, encoding='utf-8-sig')
    for name, mode in [('Escolher', 'Menu'), ('1-Testar-V6.8.8', 'Teste'), ('4-Voltar-V6.8.7', 'Voltar')]:
        (out / (name + '.cmd')).write_text(
            '@echo off\n"%SystemRoot%\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -NoProfile -File '
            f'"%~dp0Trocar.ps1" -Modo {mode}\n'
            'if errorlevel 1 echo Troca interrompida. Confira a mensagem acima.\npause\n', encoding='ascii')
    (out / 'LEIA-ME.txt').write_text("""D  /  V6.8.8    •    Cabelo Noble

Feche Stellar Blade antes da troca e deixe o kit na unidade E, fora da pasta do jogo.
Abra Escolher.cmd ou use um dos dois atalhos numerados.

1    Ativa o Noble Elegance da V6.8.8.
4    Restaura o Noble Elegance da V6.8.7.
0    Fecha o menu sem trocar arquivos.

No salão, escolha Noble Elegance. Confira a franja de frente e de perfil, em repouso e em movimento.
O seletor confere os cinco módulos da D e troca apenas o 05. O rosto V6.8.5, a roupa V6.8.4,
o cabelo base e os materiais compartilhados permanecem instalados.

Preserve a pasta dados e as cópias em copias. Antes de usar o seletor da V6.8.7, escolha 4 aqui.
""", encoding='utf-8-sig')


if __name__ == '__main__':
    kit = BUILD / 'Teste-V6.8.8'
    if kit.exists():
        raise FileExistsError(kit)
    with tempfile.TemporaryDirectory(prefix='stage-688-', dir=BUILD) as stage:
        out = Path(stage) / kit.name
        out.mkdir()
        prepare(out, BUILD / 'Teste-V6.8.7/dados', BUILD / 'Flux688/DragonD_Noble_Experimental')
        # Verify the staged copy before making the selector available.
        verify_reports(out / 'dados/88', previous=out / 'dados/87')
        os.rename(out, kit)
    print('Checked 18 file digests. Only module 05 can switch.', kit)

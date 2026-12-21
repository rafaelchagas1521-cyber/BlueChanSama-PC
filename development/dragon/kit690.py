"""Build a reversible outfit-only selector over D's V6.8.9 installation."""
import csv
import json
import os
import shutil
import tempfile
from pathlib import Path

from kit683 import BUILD, SRC, digest

TRUSTED = '8A0C91D0F183797D59B68D03E899F0285CAFAF8684DB4FD53D51EF077C631CD0'
FIXED = {'01_Materials': '67', '03_Face': '85', '04_Hair': '82', '05_Noble': '88'}
EXT = ('pak', 'ucas', 'utoc')


def verify_reports(outfit, *, root=BUILD):
    """Tie the body, grip, coverage and outfit checks to the staged package."""
    data = json.loads((root / 'Outfit690/approved.json').read_text(encoding='utf-8-sig'))
    if data.get('outfit_sha256', '').upper() != digest(outfit / 'DragonD_02_Outfit_P.ucas'):
        raise ValueError('Stale V6.9.0 outfit report')
    if type(data.get('variants')) is not int or data['variants'] != 2:
        raise ValueError('Missing outfit variants')
    if type(data.get('hand_poses')) is not int or data['hand_poses'] < 51:
        raise ValueError('Incomplete hand poses')
    for key in ('joint_check', 'clothing_check', 'hair_preserved', 'coverage_check', 'boots_check'):
        if data.get(key) is not True:
            raise ValueError(f'Missing approval for {key}')


def prepare(out, previous, baseline, outfit, *, fixture_digest=None):
    """Verify the previous outfit against the V6.8.9 manifest. Copy only the two 02 trios."""
    manifest = previous / 'hashes.csv'
    if digest(manifest) != (TRUSTED if fixture_digest is None else fixture_digest):
        raise ValueError('Unexpected V6.8.9 manifest')
    with manifest.open(encoding='ascii', newline='') as stream:
        old = {r['Id']: r['Hash'] for r in csv.DictReader(stream)}
    hashes = {}
    for module, version in FIXED.items():
        for ext in EXT:
            key = f'{version}/DragonD_{module}_P.{ext}'
            hashes[key] = old[key]

    data = out / 'dados'
    for version, source in (('89', baseline), ('90', outfit)):
        if source.resolve(strict=True) != source.absolute():
            raise ValueError(f'Unexpected source link {source}')
        folder = data / version
        folder.mkdir(parents=True)
        for ext in EXT:
            name = f'DragonD_02_Outfit_P.{ext}'
            key = f'{version}/{name}'
            sha = digest(source / name)
            if version == '89' and sha != old[key]:
                raise ValueError(f'Changed V6.8.9 archive {key}')
            if version == '90' and ext == 'ucas' and sha == old[f'89/{name}']:
                raise ValueError('Unchanged outfit content')
            shutil.copyfile(source / name, folder / name)
            if digest(folder / name) != sha:
                raise ValueError(f'Copy failed for {key}')
            hashes[key] = sha

    manifest = data / 'hashes.csv'
    with manifest.open('x', encoding='ascii', newline='') as stream:
        csv.writer(stream).writerows([('Id', 'Hash'), *sorted(hashes.items())])
    launcher = (SRC / 'trocar690.ps1').read_text(encoding='utf-8-sig')
    if launcher.count('@DIGEST@') != 1 or launcher.count('@FIXTURE@') != 1:
        raise ValueError('Expected outfit selector template')
    launcher = launcher.replace('@DIGEST@', digest(manifest))
    launcher = launcher.replace('@FIXTURE@', 'yes' if fixture_digest is not None else 'no')
    (out / 'Trocar.ps1').write_text(launcher, encoding='utf-8-sig')
    for name, mode in [('Escolher', 'Menu'), ('1-Testar-V6.9.0', 'Teste'), ('4-Voltar-V6.8.9', 'Voltar')]:
        (out / (name + '.cmd')).write_text(
            '@echo off\n"%SystemRoot%\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -NoProfile -File '
            f'"%~dp0Trocar.ps1" -Modo {mode}\n'
            'if errorlevel 1 echo Troca interrompida. Confira a mensagem acima.\npause\n', encoding='ascii')
    (out / 'LEIA-ME.txt').write_text("""D  /  V6.9.0    •    Corpo e roupa

Feche Stellar Blade antes da troca e deixe o kit na unidade E, fora da pasta do jogo.
Abra Escolher.cmd ou use um dos dois atalhos numerados.

1    Ativa o corpo e a roupa da V6.9.0.
4    Restaura o corpo e a roupa da V6.8.9.
0    Fecha o menu sem trocar arquivos.

Escolha Planet Diving Suit (7th) e Noble Elegance. Confira de frente e de perfil
a gola, as tiras e o caimento do espartilho. Ao andar e girar a câmera, confira
o encaixe da saia na cintura, o forro, as meias e os cadarços das botas.

O seletor confere os cinco módulos da D e troca apenas o 02. As duas opções mantêm
o cabelo Noble V6.8.8, o cabelo base V6.8.2, o rosto V6.8.5 e os materiais V6.7.

Preserve dados e as cópias em copias. Antes de usar o seletor da V6.8.9, escolha 4 aqui.
""", encoding='utf-8-sig')


if __name__ == '__main__':
    kit = BUILD / 'Teste-V6.9.0'
    if kit.exists():
        raise FileExistsError(kit)
    with tempfile.TemporaryDirectory(prefix='stage-690-', dir=BUILD) as stage:
        out = Path(stage) / kit.name
        out.mkdir()
        prepare(out, BUILD / 'Teste-V6.8.9/dados', BUILD / 'Teste-V6.8.9/dados/89',
                BUILD / 'Outfit690/DragonD_Experimental')
        verify_reports(out / 'dados/90')
        os.rename(out, kit)
    print('Checked 18 file digests. Only module 02 can switch.', kit)

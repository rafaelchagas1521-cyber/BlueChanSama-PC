"""Build a reversible outfit-only selector over D's approved V6.8.8 installation."""
import csv
import json
import os
import shutil
import tempfile
from pathlib import Path

from kit683 import BUILD, SRC, digest

TRUSTED = 'BEAD09CC4627EB63782770D31E7F17F73925646D89BE5A558FC2E017B5C116BD'
FIXED = {'01_Materials': '67', '03_Face': '85', '04_Hair': '82', '05_Noble': '88'}
EXT = ('pak', 'ucas', 'utoc')


def verify_reports(outfit, *, root=BUILD):
    """Tie the body, grip and outfit checks to the staged package."""
    data = json.loads((root / 'Outfit689/approved.json').read_text(encoding='utf-8-sig'))
    if data.get('outfit_sha256', '').upper() != digest(outfit / 'DragonD_02_Outfit_P.ucas'):
        raise ValueError('Stale V6.8.9 outfit report')
    if type(data.get('variants')) is not int or data['variants'] != 2:
        raise ValueError('Missing outfit variants')
    if type(data.get('hand_poses')) is not int or data['hand_poses'] < 27:
        raise ValueError('Incomplete hand poses')
    for key in ('joint_check', 'clothing_check', 'hair_preserved'):
        if data.get(key) is not True:
            raise ValueError(f'Missing approval for {key}')


def prepare(out, previous, baseline, outfit, *, fixture_digest=None):
    """Verify V6.8.4 against the V6.8.8 manifest. Copy only the two 02 trios."""
    manifest = previous / 'hashes.csv'
    if digest(manifest) != (TRUSTED if fixture_digest is None else fixture_digest):
        raise ValueError('Unexpected V6.8.8 manifest')
    with manifest.open(encoding='ascii', newline='') as stream:
        old = {r['Id']: r['Hash'] for r in csv.DictReader(stream)}
    hashes = {}
    for module, version in FIXED.items():
        for ext in EXT:
            key = f'{version}/DragonD_{module}_P.{ext}'
            hashes[key] = old[key]

    data = out / 'dados'
    for version, source in (('84', baseline), ('89', outfit)):
        if source.resolve(strict=True) != source.absolute():
            raise ValueError(f'Unexpected source link {source}')
        folder = data / version
        folder.mkdir(parents=True)
        for ext in EXT:
            name = f'DragonD_02_Outfit_P.{ext}'
            key = f'{version}/{name}'
            sha = digest(source / name)
            if version == '84' and sha != old[key]:
                raise ValueError(f'Changed V6.8.4 archive {key}')
            if version == '89' and ext == 'ucas' and sha == old[f'84/{name}']:
                raise ValueError('Unchanged outfit content')
            shutil.copyfile(source / name, folder / name)
            if digest(folder / name) != sha:
                raise ValueError(f'Copy failed for {key}')
            hashes[key] = sha

    manifest = data / 'hashes.csv'
    with manifest.open('x', encoding='ascii', newline='') as stream:
        csv.writer(stream).writerows([('Id', 'Hash'), *sorted(hashes.items())])
    launcher = (SRC / 'trocar689.ps1').read_text(encoding='utf-8-sig')
    if launcher.count('@DIGEST@') != 1 or launcher.count('@FIXTURE@') != 1:
        raise ValueError('Expected outfit selector template')
    launcher = launcher.replace('@DIGEST@', digest(manifest))
    launcher = launcher.replace('@FIXTURE@', 'yes' if fixture_digest is not None else 'no')
    (out / 'Trocar.ps1').write_text(launcher, encoding='utf-8-sig')
    for name, mode in [('Escolher', 'Menu'), ('1-Testar-V6.8.9', 'Teste'), ('4-Voltar-V6.8.8', 'Voltar')]:
        (out / (name + '.cmd')).write_text(
            '@echo off\n"%SystemRoot%\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -NoProfile -File '
            f'"%~dp0Trocar.ps1" -Modo {mode}\n'
            'if errorlevel 1 echo Troca interrompida. Confira a mensagem acima.\npause\n', encoding='ascii')
    (out / 'LEIA-ME.txt').write_text("""D  /  V6.8.9    •    Corpo e roupa

Feche Stellar Blade antes da troca e deixe o kit na unidade E, fora da pasta do jogo.
Abra Escolher.cmd ou use um dos dois atalhos numerados.

1    Ativa o corpo e a roupa da V6.8.9.
4    Restaura o conjunto aprovado V6.8.8 com corpo e roupa da V6.8.4.
0    Fecha o menu sem trocar arquivos.

Escolha Planet Diving Suit (7th) e Noble Elegance. Confira dedos, punhos, mangas
e o encaixe do corpete em repouso e ao empunhar a arma.

O seletor confere os cinco módulos da D e troca apenas o 02. As duas opções mantêm
o cabelo Noble V6.8.8, o cabelo base V6.8.2, o rosto V6.8.5 e os materiais V6.7.

Preserve dados e as cópias em copias. Antes de usar o seletor da V6.8.8, escolha 4 aqui.
""", encoding='utf-8-sig')


if __name__ == '__main__':
    kit = BUILD / 'Teste-V6.8.9'
    if kit.exists():
        raise FileExistsError(kit)
    with tempfile.TemporaryDirectory(prefix='stage-689-', dir=BUILD) as stage:
        out = Path(stage) / kit.name
        out.mkdir()
        prepare(out, BUILD / 'Teste-V6.8.8/dados', BUILD / 'Teste-V6.8.4/dados/84',
                BUILD / 'Outfit689/DragonD_Experimental')
        verify_reports(out / 'dados/89')
        os.rename(out, kit)
    print('Checked 18 file digests. Only module 02 can switch.', kit)

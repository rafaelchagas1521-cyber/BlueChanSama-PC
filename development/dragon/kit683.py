"""Prepare the local D Noble and costume switcher. Never write to the game."""
import csv
import hashlib
import os
from pathlib import Path
import shutil
import tempfile

SRC = Path(__file__).resolve().parent
BUILD = SRC.parent / 'build'
OLD_DIGEST = 'D4C6F13B7C0A2D729DDEF2724FBE28E94D37EF1C3D453829686CF7BAC989E08B'
REFIT_DIGEST = '67E9237DF2D28DF8EE0683B1F8A23E59D53438A5422C69280CA8BCF22B2CCCE0'
MODULES = {'67': ('01_Materials', '03_Face'), '68': ('02_Outfit',),
           '82': ('04_Hair', '05_Noble'), '83': ('02_Outfit', '05_Noble')}
PREVIOUS = {'02_Outfit': '68', '05_Noble': '82'}
REFIT_MODULES = {'67': ('01_Materials', '03_Face'), '82': ('04_Hair',),
                 '83': ('02_Outfit', '05_Noble'), '84': ('02_Outfit', '05_Noble')}


def digest(path):
    if path.is_symlink() or not path.is_file() or not path.stat().st_size:
        raise ValueError(f'Invalid source {path}')
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest().upper()


def prepare(out, previous, outfit, noble, old_digest=None, *, refit=False):
    trusted = REFIT_DIGEST if refit else OLD_DIGEST
    current, prior = ('84', '83') if refit else ('83', '82')
    before = dict.fromkeys(PREVIOUS, '83') if refit else PREVIOUS
    new, old_name = 'V6.8.' + current[-1], 'V6.8.' + prior[-1]
    modes = [('Escolher', 'Menu'), ('1-Testar-' + new, 'Teste'), ('2-So-cabelo', 'Cabelo'),
             ('3-So-roupa', 'Roupa'), ('4-Voltar-' + old_name, 'Voltar')]
    # 01 and 03 exist only in the trusted manifest. Keep 04 fixed to its verified 82 trio.
    manifest = previous / 'hashes.csv'
    if digest(manifest) != (trusted if old_digest is None else old_digest):
        raise ValueError(f'Unexpected {old_name} manifest')
    with manifest.open(encoding='ascii', newline='') as stream:
        old = {r['Id']: r['Hash'] for r in csv.DictReader(stream)}
    data = out / 'dados'
    data.mkdir()
    hashes = {}
    for version, modules in (REFIT_MODULES if refit else MODULES).items():
        folder = data / version
        for module in modules:
            source = previous / version if version != current else {'02_Outfit': outfit, '05_Noble': noble}[module]
            for ext in ('pak', 'ucas', 'utoc'):
                name = f'DragonD_{module}_P.{ext}'
                key = version + '/' + name
                if version == '67' or (refit and module == '04_Hair'):
                    hashes[key] = old[key]
                    continue
                sha = digest(source / name)
                if version != current and sha != old[key]:
                    raise ValueError(f'Changed archive {key}')
                if version == current and ext == 'ucas' and sha == old[before[module] + '/' + name]:
                    raise ValueError(f'{old_name} content still present at {source / name}')
                hashes[key] = sha
                if module not in PREVIOUS:
                    continue
                folder.mkdir(exist_ok=True)
                shutil.copyfile(source / name, folder / name)
                if digest(folder / name) != sha:
                    raise ValueError(f'Copy failed for {key}')
    manifest = data / 'hashes.csv'
    with manifest.open('x', encoding='ascii', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['Id', 'Hash'])
        writer.writerows(sorted(hashes.items()))
    launcher = (SRC / 'trocar683.ps1').read_text(encoding='utf-8-sig')
    if launcher.count('@DIGEST@') != 1:
        raise ValueError('Missing digest placeholder')
    launcher = (launcher.replace('@CURRENT@', current).replace('@OLD_BODY@', before['02_Outfit'])
                .replace('@OLD_HAIR@', prior).replace('@NEW_VERSION@', new).replace('@OLD_VERSION@', old_name))
    if old_digest is not None and old_digest != trusted:
        # Fixture launchers must always use their isolated simulation directory.
        launcher = launcher.replace('[switch]$Simular', '[switch]$Simular=$true')
    (out / 'Trocar.ps1').write_text(launcher.replace('@DIGEST@', digest(manifest)), encoding='utf-8-sig')
    for name, mode in modes:
        (out / (name + '.cmd')).write_text(
            '@echo off\n"%SystemRoot%\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -NoProfile -File '
            f'"%~dp0Trocar.ps1" -Modo {mode}\n'
            'if errorlevel 1 echo Troca interrompida. Confira a mensagem acima.\npause\n', encoding='ascii')
    (out / 'LEIA-ME.txt').write_text(f"""D  /  {new}    •    Teste local

Feche Stellar Blade antes de trocar os módulos.
Mantenha esta pasta na unidade E, fora da pasta do jogo.
Abra Escolher.cmd ou use um dos atalhos numerados.

Cada opção define o conjunto inteiro. Dá para comparar os dois ajustes separadamente.

1    Testa o cabelo Noble e a roupa da {new} juntos.
2    Testa apenas o cabelo novo e restaura a roupa anterior.
3    Testa apenas a roupa nova e restaura o cabelo Noble anterior.
4    Recupera o conjunto da {old_name}.

{"Para testar a reação aos cotovelos, escolha 1. O cabelo usa a colisão dos braços da roupa nova." if refit else ""}

No salão, selecione Noble Elegance. O YoRHa Type A No.2 Style continua original.
O cabelo base, o rosto e os materiais compartilhados permanecem intactos.

O seletor confere os arquivos e guarda os módulos trocados em copias.
Mantenha a pasta dados intacta. Se a conferência falhar, preserve a mensagem de erro.
Para reutilizar o seletor da {old_name}, primeiro escolha a opção 4 aqui.
""", encoding='utf-8-sig')


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--refit684', action='store_true')
    refit = ap.parse_args().refit684
    new, old = ('4', '3') if refit else ('3', '2')
    kit = BUILD / ('Teste-V6.8.' + new)
    if kit.exists():
        raise FileExistsError(kit)
    with tempfile.TemporaryDirectory(prefix='stage-68' + new + '-', dir=BUILD) as stage:
        out = Path(stage) / kit.name
        out.mkdir()
        prepare(out, BUILD / f'Teste-V6.8.{old}/dados', BUILD / f'Outfit68{new}/DragonD_Experimental',
                BUILD / f'Flux68{new}/DragonD_Noble_Experimental', refit=refit)
        os.rename(out, kit)
    print('Checked 21 file digests. Only modules 02 and 05 are swappable.', kit)

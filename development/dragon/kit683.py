"""Prepare the local D V6.8.3 switcher. Never write to the game."""
import csv
import hashlib
import os
from pathlib import Path
import shutil
import tempfile

SRC = Path(__file__).resolve().parent
BUILD = SRC.parent / 'build'
KIT = BUILD / 'Teste-V6.8.3'
OLD_DIGEST = 'D4C6F13B7C0A2D729DDEF2724FBE28E94D37EF1C3D453829686CF7BAC989E08B'
MODULES = {'67': ('01_Materials', '03_Face'), '68': ('02_Outfit',),
           '82': ('04_Hair', '05_Noble'), '83': ('02_Outfit', '05_Noble')}
PREVIOUS = {'02_Outfit': '68', '05_Noble': '82'}
MODES = [('Escolher', 'Menu'), ('1-Testar-V6.8.3', 'Teste'), ('2-So-cabelo', 'Cabelo'),
         ('3-So-roupa', 'Roupa'), ('4-Voltar-V6.8.2', 'Voltar')]


def digest(path):
    if path.is_symlink() or not path.is_file() or not path.stat().st_size:
        raise ValueError(f'Invalid source {path}')
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest().upper()


def prepare(out, previous, outfit, noble, old_digest=OLD_DIGEST):
    # 01 and 03 exist only in the trusted manifest. Keep 04 fixed to its verified 82 trio.
    manifest = previous / 'hashes.csv'
    if digest(manifest) != old_digest:
        raise ValueError('Unexpected V6.8.2 manifest')
    with manifest.open(encoding='ascii', newline='') as stream:
        old = {r['Id']: r['Hash'] for r in csv.DictReader(stream)}
    data = out / 'dados'
    data.mkdir()
    hashes = {}
    for version, modules in MODULES.items():
        folder = data / version
        for module in modules:
            source = previous / version if version != '83' else {'02_Outfit': outfit, '05_Noble': noble}[module]
            for ext in ('pak', 'ucas', 'utoc'):
                name = f'DragonD_{module}_P.{ext}'
                key = version + '/' + name
                if version == '67':
                    hashes[key] = old[key]
                    continue
                sha = digest(source / name)
                if version != '83' and sha != old[key]:
                    raise ValueError(f'Changed archive {key}')
                if version == '83' and ext == 'ucas' and sha == old[PREVIOUS[module] + '/' + name]:
                    raise ValueError(f'V6.8.2 content still present at {source / name}')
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
    if old_digest != OLD_DIGEST:
        # Fixture launchers must always use their isolated simulation directory.
        launcher = launcher.replace('[switch]$Simular', '[switch]$Simular=$true')
    (out / 'Trocar.ps1').write_text(launcher.replace('@DIGEST@', digest(manifest)), encoding='utf-8-sig')
    for name, mode in MODES:
        (out / (name + '.cmd')).write_text(
            '@echo off\n"%SystemRoot%\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -NoProfile -File '
            f'"%~dp0Trocar.ps1" -Modo {mode}\n'
            'if errorlevel 1 echo Troca interrompida. Confira a mensagem acima.\npause\n', encoding='ascii')
    (out / 'LEIA-ME.txt').write_text("""D  /  V6.8.3    •    Teste local

Feche Stellar Blade antes de trocar os módulos.
Mantenha esta pasta na unidade E, fora da pasta do jogo.
Abra Escolher.cmd ou use um dos atalhos numerados.

Cada opção define o conjunto inteiro. Dá para comparar os dois ajustes separadamente.

1    Testa o cabelo Noble e a roupa da V6.8.3 juntos.
2    Testa apenas o cabelo novo e restaura a roupa anterior.
3    Testa apenas a roupa nova e restaura o cabelo Noble anterior.
4    Recupera o conjunto da V6.8.2, com a roupa da V6.8 e o Noble da V6.8.2.

No salão, selecione Noble Elegance. O YoRHa Type A No.2 Style continua original.
O cabelo base, o rosto e os materiais compartilhados permanecem intactos.

O seletor confere os arquivos e guarda os módulos trocados em copias.
Mantenha a pasta dados intacta. Se a conferência falhar, preserve a mensagem de erro.
Para reutilizar o seletor da V6.8.2, primeiro escolha a opção 4 aqui.
""", encoding='utf-8-sig')


if __name__ == '__main__':
    if KIT.exists():
        raise FileExistsError(KIT)
    with tempfile.TemporaryDirectory(prefix='stage-683-', dir=BUILD) as stage:
        out = Path(stage) / KIT.name
        out.mkdir()
        prepare(out, BUILD / 'Teste-V6.8.2/dados', BUILD / 'Outfit683/DragonD_Experimental',
                BUILD / 'Flux683/DragonD_Noble_Experimental')
        os.rename(out, KIT)
    print('D V6.8.3 checked 21 file digests. Only modules 02 and 05 are swappable.', KIT)

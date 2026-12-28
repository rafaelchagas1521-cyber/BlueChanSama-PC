"""Prepare the local D V6.8.2 switcher. Never write to the game."""
import csv
import hashlib
import os
from pathlib import Path
import shutil
import tempfile

SRC = Path(__file__).resolve().parent
BUILD = SRC.parent / 'build'
KIT = BUILD / 'Teste-V6.8.2'
OLD_DIGEST = 'D57576E743CA2B614F29D9AE590D3973D2D7CD0E677B67E4CD10374C7E2BDF07'
MODULES = {'67': ('01_Materials', '02_Outfit', '03_Face'), '68': ('02_Outfit',),
           '81': ('04_Hair', '05_Noble'), '82': ('04_Hair', '05_Noble')}
MODES = [('Escolher', 'Menu'), ('1-Testar-V6.8.2', 'Teste'), ('2-Corpo-EVE', 'Corpo'),
         ('3-Corpo-anterior', 'Anterior'), ('4-Cabelos-e-orelhas', 'Cabelo'),
         ('5-Cabelos-anteriores', 'Classico'), ('6-Voltar-V6.8.1', 'Voltar')]


def digest(path):
    if path.is_symlink() or not path.is_file() or not path.stat().st_size:
        raise ValueError(f'Invalid source {path}')
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest().upper()


def prepare(out, previous, base, noble, old_digest=OLD_DIGEST):
    # Keep 01 and 03 as checksums only. The switcher cannot replace either.
    manifest = previous / 'hashes.csv'
    if digest(manifest) != old_digest:
        raise ValueError('Unexpected V6.8.1 manifest')
    with manifest.open(encoding='ascii', newline='') as stream:
        old = {r['Id']: r['Hash'] for r in csv.DictReader(stream)}
    data = out / 'dados'
    data.mkdir()
    hashes = {}
    for version, modules in MODULES.items():
        folder = data / version
        folder.mkdir()
        for module in modules:
            source = previous / version if version != '82' else {'04_Hair': base, '05_Noble': noble}[module]
            for ext in ('pak', 'ucas', 'utoc'):
                name = f'DragonD_{module}_P.{ext}'
                key = version + '/' + name
                sha = digest(source / name)
                if version != '82' and sha != old[key]:
                    raise ValueError(f'Changed archive {key}')
                if version == '82' and ext == 'ucas' and sha == old['81/' + name]:
                    raise ValueError(f'V6.8.1 content still present at {source / name}')
                hashes[key] = sha
                if module in ('01_Materials', '03_Face'):
                    continue
                shutil.copyfile(source / name, folder / name)
                if digest(folder / name) != sha:
                    raise ValueError(f'Copy failed for {key}')
    manifest = data / 'hashes.csv'
    with manifest.open('x', encoding='ascii', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['Id', 'Hash'])
        writer.writerows(sorted(hashes.items()))
    launcher = (SRC / 'trocar682.ps1').read_text(encoding='utf-8-sig')
    if launcher.count('@DIGEST@') != 1:
        raise ValueError('Missing digest placeholder')
    (out / 'Trocar.ps1').write_text(launcher.replace('@DIGEST@', digest(manifest)), encoding='utf-8-sig')
    for name, mode in MODES:
        (out / (name + '.cmd')).write_text(
            '@echo off\n"%SystemRoot%\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -NoProfile -File '
            f'"%~dp0Trocar.ps1" -Modo {mode}\n'
            'if errorlevel 1 echo Troca interrompida. Confira a mensagem acima.\npause\n', encoding='ascii')
    (out / 'LEIA-ME.txt').write_text("""D  /  V6.8.2    •    Teste local

Feche Stellar Blade antes de trocar os módulos.
Mantenha esta pasta na unidade E, fora da pasta do jogo.
Abra Escolher.cmd ou use um dos atalhos numerados.

1    Testa o corpo inspirado na EVE com os cabelos e as orelhas V6.8.2.
2    Ativa só o corpo inspirado na EVE.
3    Recupera só o corpo V6.7.
4    Ativa só os cabelos e as orelhas V6.8.2.
5    Recupera só os cabelos e as orelhas V6.8.1.
6    Volta ao conjunto anterior, com corpo V6.7 e cabelos e orelhas V6.8.1.

No salão, selecione Noble Elegance. O YoRHa Type A No.2 Style continua original.
As orelhas acompanham o cabelo base e o Noble. O corpo acompanha a roupa.
O rosto V6.7 e os materiais compartilhados permanecem intactos.

O seletor confere os arquivos e guarda os módulos trocados em copias.
Mantenha a pasta dados intacta. Se a conferência falhar, preserve a mensagem de erro.
Para reutilizar o seletor da V6.8.1, primeiro escolha a opção 6 aqui.
""", encoding='utf-8-sig')


if __name__ == '__main__':
    if KIT.exists():
        raise FileExistsError(KIT)
    with tempfile.TemporaryDirectory(prefix='stage-682-', dir=BUILD) as stage:
        out = Path(stage) / KIT.name
        out.mkdir()
        prepare(out, BUILD / 'Teste-V6.8.1/dados', BUILD / 'Motion65/D-Experimental',
                BUILD / 'Flux682/DragonD_Noble_Experimental')
        os.rename(out, KIT)
    print('D V6.8.2 checked 24 file digests. Only modules 02, 04 and 05 are swappable.', KIT)

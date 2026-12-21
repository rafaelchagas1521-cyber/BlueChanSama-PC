"""Build the joint V6.8.5 face and Noble test kit without writing to the game."""
import csv
import os
import shutil
import tempfile
from pathlib import Path

from kit683 import BUILD, SRC, digest

TRUSTED = '9A45371EE1061A06B079719B8B414C422CDCAF9D864AA181C7B95BF244346877'
ARCHIVE = BUILD / 'history/v6.7-preserved/main'
FIXED = {'01_Materials': '67', '02_Outfit': '84', '04_Hair': '82'}
PREVIOUS = {'03_Face': '67', '05_Noble': '84'}
EXT = ('pak', 'ucas', 'utoc')


def prepare(out, previous, archive, face, noble, *, fixture_digest=None):
    # The V6.8.4 selector kept the old face hashes only. Recover the actual
    # trio from the local V6.7 archive and validate against those hashes.
    manifest = previous / 'hashes.csv'
    if digest(manifest) != (TRUSTED if fixture_digest is None else fixture_digest):
        raise ValueError('Unexpected V6.8.4 manifest')
    with manifest.open(encoding='ascii', newline='') as stream:
        old = {r['Id']: r['Hash'] for r in csv.DictReader(stream)}
    data = out / 'dados'
    data.mkdir()
    hashes = {}
    for module, version in FIXED.items():
        for ext in EXT:
            key = f'{version}/DragonD_{module}_P.{ext}'
            hashes[key] = old[key]

    for module, prior in PREVIOUS.items():
        before, after = (archive, face) if module == '03_Face' else (previous / prior, noble)
        for version, source in ((prior, before), ('85', after)):
            if source.resolve(strict=True) != source.absolute():
                raise ValueError(f'Unexpected source link {source}')
            folder = data / version
            folder.mkdir(exist_ok=True)
            for ext in EXT:
                name = f'DragonD_{module}_P.{ext}'
                key = version + '/' + name
                sha = digest(source / name)
                if version == prior and sha != old[key]:
                    raise ValueError(f'Changed V6.8.4 archive {key}')
                if version == '85' and ext == 'ucas' and sha == old[prior + '/' + name]:
                    raise ValueError(f'Unchanged content {module}')
                shutil.copyfile(source / name, folder / name)
                if digest(folder / name) != sha:
                    raise ValueError(f'Copy failed for {key}')
                hashes[key] = sha

    manifest = data / 'hashes.csv'
    with manifest.open('x', encoding='ascii', newline='') as stream:
        csv.writer(stream).writerows([('Id', 'Hash'), *sorted(hashes.items())])
    launcher = (SRC / 'trocar683.ps1').read_text(encoding='utf-8-sig')
    modes = "[ValidateSet('Menu','Estado','Teste','Cabelo','Roupa','Voltar')]"
    if modes not in launcher or "$joint='@CURRENT@' -eq '85'" not in launcher or launcher.count('@DIGEST@') != 1:
        raise ValueError('Expected joint selector template')
    launcher = (launcher.replace(modes, "[ValidateSet('Menu','Estado','Teste','Voltar')]")
                .replace('@CURRENT@', '85').replace('@OLD_BODY@', FIXED['02_Outfit'])
                .replace('@OLD_HAIR@', PREVIOUS['05_Noble'])
                .replace('@NEW_VERSION@', 'V6.8.5').replace('@OLD_VERSION@', 'V6.8.4')
                .replace('@DIGEST@', digest(manifest)))
    if fixture_digest is not None:
        # Force fixtures to the sandbox even if called with -Simular:$false.
        launcher = launcher.replace('Set-StrictMode -Version Latest', '$Simular=$true\nSet-StrictMode -Version Latest')
        if '$Simular=$true' not in launcher:
            raise ValueError('Fixture isolation failed')
    (out / 'Trocar.ps1').write_text(launcher, encoding='utf-8-sig')
    for name, mode in [('Escolher', 'Menu'), ('1-Testar-V6.8.5', 'Teste'), ('4-Voltar-V6.8.4', 'Voltar')]:
        (out / (name + '.cmd')).write_text(
            '@echo off\n"%SystemRoot%\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -NoProfile -File '
            f'"%~dp0Trocar.ps1" -Modo {mode}\n'
            'if errorlevel 1 echo Troca interrompida. Confira a mensagem acima.\npause\n', encoding='ascii')
    (out / 'LEIA-ME.txt').write_text("""D  /  V6.8.5    •    Rosto e cabelo Noble

Feche Stellar Blade antes da troca. Mantenha a pasta do teste na unidade E, fora do jogo.
Abra Escolher.cmd ou use um dos dois atalhos numerados.

1    Ativa o rosto e o Noble Elegance da V6.8.5 juntos.
4    Restaura o conjunto da V6.8.4, com o rosto V6.7 e o Noble V6.8.4.
0    Fecha o menu sem mudar nada.

No salão, escolha Noble Elegance. Para avaliar o contato com os braços, use Planet Diving Suit (7th).
A roupa permanece na V6.8.4. O cabelo base, os materiais compartilhados e as opções originais
do YoRHa e do Poppin' Twin Tails permanecem intactos.

O seletor confere os arquivos e guarda uma cópia dos módulos trocados em copias.
Preserve a pasta dados. Para voltar a usar o seletor V6.8.4, escolha 4 neste menu primeiro.
""", encoding='utf-8-sig')


if __name__ == '__main__':
    kit = BUILD / 'Teste-V6.8.5'
    if kit.exists():
        raise FileExistsError(kit)
    with tempfile.TemporaryDirectory(prefix='stage-685-', dir=BUILD) as stage:
        out = Path(stage) / kit.name
        out.mkdir()
        prepare(out, BUILD / 'Teste-V6.8.4/dados', ARCHIVE, BUILD / 'Face685/DragonD_Experimental',
                BUILD / 'Flux685/DragonD_Noble_Experimental')
        os.rename(out, kit)
    print('Checked 21 file digests. Modules 03 and 05 switch together.', kit)

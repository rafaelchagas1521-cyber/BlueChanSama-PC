"""Prepare the local V6.8 test kit without touching the game."""
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
import subprocess
from zipfile import ZipFile, ZIP_DEFLATED

src=Path(__file__).resolve().parent
build=src.parent/'build'
history=build/'history'
base=history/'v6.7-preserved'
kit=build/'Teste-V6.8'
addons={'Noble67':('Noble',10,0),'A268':('A2',6,2)}
groups=['01_Materials','02_Outfit','03_Face','04_Hair','05_Noble','06_A2']
main=build/'Motion65'/'D-Experimental'

def digest(file):
    with file.open('rb') as f:return hashlib.sha256(f.read()).hexdigest().upper()

def verify():
    for folder,(name,chains,forks) in addons.items():
        report=json.loads((build/folder/'check.json').read_text())
        assert report['chains']==chains and report.get('branches',0)==forks
        assert [len(report[k]) for k in ('cycle','sprint','poses')]==[60,2,7]
        assert not any(p['contacts'] for k in ('cycle','sprint','poses') for p in report[k])
    assert json.loads((build/'Motion65'/'face6'/'exports.json').read_text())['body_study']
    for old,sub in (('main','motion'),('noble','noble')):
        with (history/f'v6.7-{sub}'/'installed.csv').open(encoding='utf-8-sig') as f:
            rows={r['Name']:r['Hash'] for r in csv.DictReader(f)}
        assert len(rows)==(12 if old=='main' else 3)
        assert {f.name:digest(f) for f in (base/old).iterdir()}==rows

def pack(out,folder,files):
    expected={folder+'/'+f.name:digest(f) for f in files}
    assert len(expected)==3
    with ZipFile(out,'x',ZIP_DEFLATED,compresslevel=3) as archive:
        for f in files:archive.write(f,folder+'/'+f.name)
    with ZipFile(out) as archive:
        assert {k:hashlib.sha256(archive.read(k)).hexdigest().upper() for k in archive.namelist()}==expected

def previews(tmp):
    dest=tmp/'previas'
    dest.mkdir()
    shutil.copyfile(src.parent/'models'/'estudo-v68.html',tmp/'Comparar.html')
    for view in ('frente','tres-quartos','perfil'):
        shutil.copyfile(build/'BodyStudy67'/f'{view}.png',dest/f'{view}.png')
    for v in ('7','8'):
        study=history/'v6.7' if v=='7' else build/'face6'
        for expression in ('','-sorriso'):
            shutil.copyfile(study/f'study-sobrancelha{expression}.bmp',dest/f'6{v}-brow{expression}.bmp')
        for view in ('frente','3-4'):
            filename=f'V6.{v}-{view}.png'
            shutil.copyfile(build/'Ears68'/'compare'/filename,dest/filename)
    font=r'C\:/Windows/Fonts/segoeuib.ttf'
    layout=("[0:v][1:v]hstack=inputs=2,pad=1000:696:0:66:color=0x14151e,"
            "drawbox=x=499:y=0:w=2:h=696:color=0x1a1b24:t=fill,"
            f"drawtext=fontfile='{font}':text='Noble Elegance':fontcolor=0xede6fb:fontsize=23:x=(500-tw)/2:y=20,"
            f"drawtext=fontfile='{font}':text='YoRHa Type A No.2 Style':fontcolor=0x79e5f0:fontsize=23:x=500+(500-tw)/2:y=20")
    video=dest/'Comparar.mp4'
    subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-i',history/'v6.7-noble/Movimento-D.mp4',
                    '-i',build/'A268/Movimento-D.mp4','-filter_complex',layout,'-an','-map_metadata','-1',
                    '-frames:v','60','-r','24','-c:v','libx264','-threads','4','-pix_fmt','yuv420p','-crf','15',
                    '-movflags','+faststart',video],check=True)
    check=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
             'stream=width,height,r_frame_rate,duration,nb_frames','-of','csv',video],text=True)
    assert check.strip()=='stream,1000,696,24/1,2.500000,60'

def prepare(tmp):
    previews(tmp)
    data=tmp/'dados'
    hashes={}
    for v,folders in [('67',[base/'main',base/'noble']),('68',[main]+[
            build/folder/f'DragonD_{name}_Experimental' for folder,(name,_,_) in addons.items()])]:
        dest=data/v
        dest.mkdir(parents=True)
        for folder in folders:
            for file in folder.iterdir():
                assert file.is_file() and not file.is_symlink()
                copied=dest/file.name
                assert not copied.exists()
                shutil.copyfile(file,copied)
                hashes[v+'/'+file.name]=digest(copied)
                assert hashes[v+'/'+file.name]==digest(file)
        names=[f'DragonD_{g}_P.{ext}' for g in groups[:5 if v=='67' else 6] for ext in ('pak','ucas','utoc')]
        assert set(names)=={f.name for f in dest.iterdir()}
    for g in groups[:5]:
        match=all(hashes[f'67/DragonD_{g}_P.{e}']==hashes[f'68/DragonD_{g}_P.{e}'] for e in ('pak','ucas','utoc'))
        assert match==(g==groups[0]),g
    manifest=data/'hashes.csv'
    with manifest.open('w',newline='',encoding='ascii') as f:
        writer=csv.writer(f)
        writer.writerow(['Id','Hash'])
        writer.writerows(sorted(hashes.items()))
    launcher=(src/'trocar68.ps1').read_text(encoding='utf8')
    assert launcher.count('@DIGEST@')==1
    (tmp/'Trocar.ps1').write_text(launcher.replace('@DIGEST@',digest(manifest)),encoding='utf-8-sig')
    for file,mode in [('Escolher','Menu'),('1-Corpo-EVE','Corpo'),('2-Corpo-anterior','Anterior'),
                      ('3-Cabeca','Cabeca'),('4-Cabelo-A2','A2'),('5-Retirar-A2','SemA2'),
                      ('6-Completa','Completa'),('7-Voltar-V6.7','Voltar')]:
        (tmp/(file+'.cmd')).write_text(
            '@echo off\n"%SystemRoot%\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -NoProfile -File "%~dp0Trocar.ps1" -Modo '
            +mode+'\nif errorlevel 1 echo Troca interrompida. Confira a mensagem acima.\npause\n',encoding='ascii')
    parts=tmp/'Pacotes-manuais'
    parts.mkdir()
    for v in ('67','68'):
        pack(parts/f'Corpo-{v}.zip','DragonD_Experimental',list((data/v).glob('DragonD_02_*')))
        pack(parts/f'Noble-{v}.zip','DragonD_Noble_Experimental',list((data/v).glob('DragonD_05_*')))
    pack(parts/'A2-68.zip','DragonD_A2_Experimental',list((data/'68').glob('DragonD_06_*')))
    (tmp/'LEIA-ME.txt').write_text("""D  /  V6.8    •    Teste local

Deixe esta pasta na unidade E, fora da pasta do jogo. Feche Stellar Blade.
Abra Comparar.html para ver o estudo e o vídeo.
Abra Escolher.cmd e digite um número ou use os atalhos numerados.

1    Só o corpo inspirado na EVE. Preserva a cabeça e os cabelos ativos.
2    Corpo anterior. Preserva a cabeça e os cabelos ativos.
3    Sobrancelhas, pele e orelhas novas no cabelo base e no Noble.
4    Outra opção de movimento para a D em YoRHa Type A No.2 Style.
5    Retira a opção da D no A2 e libera o penteado original desse espaço.
6    Ativa a V6.8 completa. O Noble continua disponível para comparação.
7    Volta aos 15 arquivos originais da V6.7 e retira a opção da D no A2.

O corpo usa o traje de sempre. Teste a cintura, a saia e as mangas em movimento.
No salão, alterne Noble Elegance e YoRHa Type A No.2 Style, que usa o DLC.
Compare a nuca, as pontas e o contato com a cauda ao correr, frear e virar.
Ao retirar o módulo A2, prefira selecionar o Noble antes de fechar o jogo.

O seletor confere os arquivos da D e guarda as pastas trocadas em copias.
Mantenha a pasta dados intacta. Se a verificação falhar, não force a troca.
Os ZIPs de Pacotes-manuais são opcionais, cada um contém apenas um módulo.
O Noble e o A2 usam materiais 01 e 04 da D. Use um mod por espaço do salão.
""",encoding='utf-8-sig')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Use normal verification mode')
    if kit.exists():raise FileExistsError(kit)
    verify()
    tmp=Path(tempfile.mkdtemp(prefix='test-68-',dir=build))
    prepare(tmp)
    os.rename(tmp,kit)
    print('33 hashes and 5 standalone ZIPs checked',kit)

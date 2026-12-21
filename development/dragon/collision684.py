"""Add SB's parent collision tags to our three UE4.26 cloth exports before IoStore.

Only accepts the author's generated Noble FBX cook, never a game archive. The
standard editor doesn't expose these SB flags. All distances, skin, GUIDs and
physical meshes are retained byte for byte. This targets the precise tagged
WindowsNoEditor layout used by the project, and rejects other serialization.
"""
import struct
import sys
from pathlib import Path
from zlib import crc32

SLOT = 'DLC_2/Art/Character/PC/00_HR/EVE_HR_Nikke_02/EVE_HR_Nikke_02'
FLAG = 'bUseAttachParentCollisions'
BONES = 'UsedMasterBoneIndices'
BUILD = Path(__file__).resolve().parents[1] / 'build'


def require(cond, text):
    if not cond:
        raise ValueError(text)


def integer(buf, offset):
    return struct.unpack_from('<i', buf, offset)[0]


def entry(name):
    # FNameEntrySerialized stores two short string checksums in this cook.
    text = name.encode('ascii')
    h = 0
    for b in text.upper():
        c = ((b ^ h) & 255) << 24
        for _ in range(8):
            c = ((c << 1) ^ (0x04C11DB7 if c & 0x80000000 else 0)) & 0xffffffff
        h = (h >> 8) ^ c
    return (struct.pack('<i', len(text)+1) + text + b'\0'
            + struct.pack('<HH', h & 65535, crc32(name.encode('utf-32le')) & 65535))


def extend_cloth(data, names):
    def fname(name):
        return struct.pack('<ii', names.index(name), 0)

    # Advance by the sizes of actual tags; never search arbitrary mesh payloads.
    cursor = 0
    tags = {}
    while data[cursor:cursor+8] != fname('None'):
        name = names[integer(data, cursor)]
        kind = names[integer(data, cursor+8)]
        size = integer(data, cursor+16)
        header = 25 + {'ArrayProperty': 8, 'MapProperty': 16, 'StructProperty': 24}[kind]
        value = cursor + header
        require(size >= 0 and value+size <= len(data) and name not in tags and data[value-1] == 0,
                'Invalid property on generated cloth')
        tags[name] = (cursor, value, size)
        cursor = value + size
    require(cursor+12 == len(data) and list(tags) == [
        'ClothConfigs', 'LodData', 'LodMap', 'UsedBoneNames', 'UsedBoneIndices', 'AssetGuid'
    ], 'Unexpected top-level cloth tags')
    _, idx, size = tags['UsedBoneIndices']
    n = integer(data, idx)
    _, bnames, nsize = tags['UsedBoneNames']
    require(0 < n <= 144 and n == integer(data, bnames) and nsize == 4+8*n and size == 4+4*n,
            'Invalid clothing bone map')
    require(all(0 <= i < 144 for i in struct.unpack_from(f'<{n}i', data, idx+4)),
            'Clothing bone outside the hair skeleton')
    # A tagged scalar bool stores its value in the tag. The bool array's
    # elements are local-space flags, one byte for every hair bone used.
    flag = fname(FLAG) + fname('BoolProperty') + struct.pack('<iiBB', 0, 0, 1, 0)
    master = (fname(BONES) + fname('ArrayProperty') + struct.pack('<ii', n+4, 0)
              + fname('BoolProperty') + struct.pack('<Bi', 0, n) + bytes(n))
    cut = idx + size
    return flag + data[:cut] + master + data[cut:], n


def extend(header, exports):
    # UE4.26 unversioned summary with tagged properties, no inline localization
    # table, no additional package names, no extra version records.
    h = bytearray(header)
    def read(at):
        return integer(h, at)

    require(h[:24] == struct.pack('<Iiiiii', 0x9E2A83C1, -7, 0, 0, 0, 0)
            and read(24) == len(h) and h[28:41] == struct.pack('<i5sI', 5, b'None\0', 0x80000000)
            and read(45) == 193 and read(57) == 7 and read(109) == 1
            and read(113) == 7 and read(117) == read(41)
            and read(61) + 104*7 == read(73) and read(69)+read(65)*28 == read(61)
            and all(read(i) == 0 for i in [49, 53, 77, 81, 85, 89, 153, 161, 177, 181])
            and read(189)+4*read(185) == len(h)
            and struct.unpack_from('<q', h, 169)[0] == len(h) + len(exports) - 4
            and exports[-4:] == h[:4], 'Expected standard split UE4.26 tagged Noble cook')
    names = []
    offset = read(45)
    for _ in range(read(41)):
        length = read(offset)
        require(1 < length < 1024, 'Invalid ANSI name')
        name = h[offset+4:offset+3+length].decode('ascii')
        require(entry(name) == h[offset:offset+8+length], 'Invalid local name entry '+name)
        names.append(name)
        offset += 8+length
    require(offset == read(69) and not {FLAG, BONES}.intersection(names),
            'Already has collision fields or unexpected import table')
    add = entry(FLAG) + entry(BONES)
    names.extend([FLAG, BONES])
    start = read(61)
    pieces = []
    positions = []
    cursor = len(h)
    dst = len(h) + len(add)
    for j, expected in enumerate(['ClothConfigNv']*3 + ['DFlow_DLayer0','DFlow_DLayer1',
                                                        'DFlow_DLayer2','EVE_HR_Nikke_02']):
        row = start + j*104
        size, pos = struct.unpack_from('<qq', h, row+28)
        require(names[read(row+16)] == expected and pos == cursor and size > 0,
                'Expected the three generated DFlow layers in this package')
        src = exports[pos-len(h):pos-len(h)+size]
        cursor += size
        if expected.startswith('DFlow_'):
            src, n = extend_cloth(src, names)
            positions.append(n)
        struct.pack_into('<qq', h, row+28, len(src), dst)
        dst += len(src)
        pieces.append(src)
    require(cursor == len(h)+len(exports)-4, 'Unexpected trailing data')
    for at in (24, 61, 69, 73, 165, 189):
        require(offset <= read(at) <= len(h), 'Unexpected offset in header')
        struct.pack_into('<i', h, at, read(at)+len(add))
    for at in (41, 117):
        struct.pack_into('<i', h, at, len(names))
    struct.pack_into('<q', h, 169, dst)
    h[offset:offset] = add
    x = b''.join(pieces) + exports[-4:]
    require(len(h) == read(24) and len(h)+len(x)-4 == dst, 'Cooked size mismatch')
    return h, x, positions


def main(project):
    root = Path(project).resolve(strict=True)
    require(root.name == 'SB' and (root.is_relative_to(BUILD/'Flux684'/'Project')
                                    or root.is_relative_to(BUILD/'Flux685'/'Project') or root.is_relative_to(BUILD/'Flux686'/'Project')
                                    or root.is_relative_to(BUILD/'Flux687'/'Project') or root.is_relative_to(BUILD/'Flux688'/'Project')
                                    or root.is_relative_to(BUILD/'Collision684')),
            'Only a local 6.8.4 authoring project is allowed')
    path = root / 'Saved/Cooked/WindowsNoEditor/SB/Content' / SLOT
    a, e = path.with_suffix('.uasset'), path.with_suffix('.uexp')
    require(a.resolve(strict=True).is_relative_to(root) and e.resolve(strict=True).is_relative_to(root)
            and not path.with_suffix('.ubulk').exists(), 'Unexpected input files')
    h, x, counts = extend(a.read_bytes(), e.read_bytes())
    for file, data in ((a, h), (e, x)):
        tmp = file.with_suffix(file.suffix+'.new')
        tmp.write_bytes(data)
        tmp.replace(file)
    print(f'D_FLOW {FLAG}=true on 3 layers. Hair-space bone counts {counts}.')


if __name__ == '__main__':
    main(sys.argv[1])

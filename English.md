# BlueChanSama
**Stellar Blade  /  PC · Steam**　 [Português](README.md) · [English](English.md) · [Verification](SECURITY.md) · [Releases](https://github.com/rafaelchagas1521-cyber/BlueChanSama-PC/releases)

[![DOWNLOAD MOD — Base game  ·  7.27 RC1](images/en-base.svg)](https://github.com/rafaelchagas1521-cyber/BlueChanSama-PC/releases/download/bluechansama-pc-01/BlueChanSama-v7.27-rc1-Base-PC.zip) [![DOWNLOAD NIER — Requires DLC  ·  7.26](images/en-nier.svg)](https://github.com/rafaelchagas1521-cyber/BlueChanSama-PC/releases/download/bluechansama-pc-01/BlueChanSama-v7.26-NieR-PC.zip)

**Choose one edition** · 193 MB ZIP · [Verify files](SECURITY.md#english)

A dragon-inspired look for Eve with navy hair, crystal horns, pointed ears, a dress and an animated tail with collision.

Base still needs a gameplay test without DLC. Version 7.26 requires the NieR:Automata DLC.

| ![Face and horns](images/bluechansama-portrait.jpg) | ![Outfit and tail](images/bluechansama-outfit.jpg) |
|:---:|:---:|
| Face and horns | Outfit and tail |

Original Steam screenshots from 7.25, before the starter hairstyle’s ponytail and motion fixes. Hair shading may vary in Base. Click to enlarge.

## Before installing

Choose **one edition**. Both install manually with no installer, EXE, DLL or external script. Unreal runs the included animation logic in the game.

| Edition | Compatibility | Inspect |
| --- | --- | --- |
| **Base 7.27 RC1** | Base game, with or without NIKKE. Gameplay without DLC still needs testing. | [Files](verification/Base.sha256) · [Assets](verification/Base-contents.txt) |
| **NieR 7.26** | Requires NieR:Automata. Playtested by the author. | [Files](verification/NieR.sha256) · [Assets](verification/NieR-contents.txt) |

Checked against Steam build **26123051**. The hair module replaces the complete `ItemTable` and `EquipmentTable`. Avoid mods that replace those tables or the same face, outfit or hairstyles. Recheck compatibility after updates.

## Manual installation

1. Close the game. Check the ZIP name and SHA-256 below. Scan the archive with your antivirus and extract it into an empty folder.
2. Expect four text files and a `BlueChanSama` folder containing exactly six files each of `.pak`, `.utoc` and `.ucas`. Stop if the hash differs or extra files appear.
3. In Steam, open **Stellar Blade → Manage → Browse local files**. Open `SB\Content\Paks` and create `~mods` if needed.
4. Move previous BlueChanSama or DragonD versions outside `Paks`. Copy only the extracted `BlueChanSama` folder into `~mods`. Check the path below.
5. Launch the game with **Planet Diving Suit (7th)** and the **starter hairstyle**. Noble Elegance also changes if available. Unlock requirements still apply. With the outfit equipped, press and release **F8** to switch eyelashes.

```text
SB\Content\Paks\~mods\BlueChanSama\DragonD_04_Hair_P.utoc
```

**To uninstall**, close the game and move only the mod folder outside `Paks`. To roll back, restore your previous copy.

## How the mod was made

[Development Journey](JOURNEY.md) · [Historical source](development/) · [File verification](SECURITY.md#english)

The scripts under `development/` are authoring tools. To play, use only the `BlueChanSama` folder in the selected release ZIP.

## SHA-256 · PC-01

Open PowerShell in the download folder and run the line for your edition. Compare all 64 characters of `Hash`. A match confirms file integrity. [Read the review and its limits](SECURITY.md#english).

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath ".\BlueChanSama-v7.27-rc1-Base-PC.zip"
Get-FileHash -Algorithm SHA256 -LiteralPath ".\BlueChanSama-v7.26-NieR-PC.zip"
```

**BlueChanSama-v7.27-rc1-Base-PC.zip** · 192,986,804 bytes

```text
3cd7cf78e05e338eda00c9e3a1a8e7fc3533998004eb457fcf6a18d10eaa80a0
```

**BlueChanSama-v7.26-NieR-PC.zip** · 192,985,141 bytes

```text
c5dbd85180560d24d6de226285f29d0c59d2384f0512ede0868244615e9e7dd0
```

---

Independent fan project. Unaffiliated with the creators or publishers of Stellar Blade.

BlueChanSama    /    7.26    /    STELLAR BLADE FOR PC
NieR edition • Manual installation • Steam for Windows

REQUIREMENTS
Stellar Blade for PC with the NieR:Automata DLC installed. No DLC files
are bundled. Use 7.27 RC1 if you have the base game alone or only the
NIKKE DLC. Install one edition at a time.

INSTALL
1. Close the game. Extract the ZIP into an empty folder. Scan that folder
   with your antivirus before copying the files.
2. In your Steam Library, right-click Stellar Blade and choose Manage,
   then Browse local files.
3. Open SB\Content\Paks. Create a folder named ~mods if it is missing.
4. Copy just the extracted BlueChanSama folder into ~mods. You should see 18
   files directly inside BlueChanSama. One of them should be at this path

   SB\Content\Paks\~mods\BlueChanSama\DragonD_04_Hair_P.utoc

5. Launch the game normally. Use the starting hairstyle and Planet Diving
   Suit (7th). Existing saves keep their equipped items. No items are
   unlocked. Noble Elegance also changes if you already have it. With
   the suit equipped, press and release F8 to switch eyelash colors.
   Eyelashes start black. No installer or mod manager is needed.

SWITCHING EDITIONS
Use one edition at a time. Before switching, close the game and move the
old BlueChanSama folder outside Paks. Back up any older DragonD,
DragonD_Experimental, DragonD_Noble_Experimental or DragonD_Lash_Experimental
folders outside the game as well. The DragonD_01 through DragonD_06 file
names identify the original modules. Keep all 18 files together and leave
their names unchanged.

Module 04 replaces ItemTable and EquipmentTable in full. Avoid mods that
edit either table or the same suit, face or hairstyles. Check compatibility
after a game update before using the mod again.

CHECK AND REMOVE
BlueChanSama contains six .pak, six .utoc and six .ucas files. Everything else
in this ZIP is plain text. No programs need to run for installation.
The Unreal animation Blueprint runs in game to handle tail movement,
collision and the F8 shortcut.

The optional .sha256.txt file next to the download contains the archive
checksum. Open PowerShell in the folder containing the ZIP and run this
command before installing.

Get-FileHash -Algorithm SHA256 -LiteralPath ".\BlueChanSama-v7.26-NieR-PC.zip"

Compare the 64 characters in Hash with the value on GitHub. Ignore case.
If they differ, discard the ZIP and download it again. An integrity check
does not replace antivirus scanning. SHA256SUMS.txt lists file hashes.

To uninstall, close the game and move only BlueChanSama out of the game folder.
Keep other mods and original game files in place.

TEST STATUS
The 18 mod files match the 7.26 setup tested in game with the DLC installed.
This edition uses the NieR hair skeleton, motion controller and strand
material. The offline check uses Steam build 26123051 with the NieR pack,
excluding the NIKKE DLC and other mods. Test with the starting hairstyle.
The mod preserves the unlock conditions for all other hairstyles.

Unofficial fan mod for private testing. Public redistribution rights for
game-derived assets have not been confirmed.

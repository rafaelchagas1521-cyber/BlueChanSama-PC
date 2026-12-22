BlueChanSama    /    7.27 RC1    /    STELLAR BLADE FOR PC
Base game edition • Manual installation • Test build

Choose this build for the base game or the NIKKE DLC alone. If you have
the NieR:Automata DLC, you can also choose the 7.26 edition.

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

Get-FileHash -Algorithm SHA256 -LiteralPath ".\BlueChanSama-v7.27-rc1-Base-PC.zip"

Compare the 64 characters in Hash with the value on GitHub. Ignore case.
If they differ, discard the ZIP and download it again. An integrity check
does not replace antivirus scanning. SHA256SUMS.txt lists file hashes.

To uninstall, close the game and move only BlueChanSama out of the game folder.
Keep other mods and original game files in place.

TEST STATUS
The offline mount used Steam build 26123051 without paid DLC packs or
other mods. Dependencies and both hair meshes were verified. In-game
movement, arm collisions and hair shading still need a base-only playtest.
Hair appearance and motion may differ from v7.26.

Unofficial fan mod for private testing. Public redistribution rights for
game-derived assets have not been confirmed.

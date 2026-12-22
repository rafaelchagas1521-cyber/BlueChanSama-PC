# Dragon D · 7.27 RC1

Manual installation for Stellar Blade on Windows PC. This is a **private test build** for the Steam base game.

Download **DragonD-v7.27-rc1-PC.zip** from the release assets. The automatically generated source archives contain the documentation and checksums only.

## Install

1. Close the game, extract the ZIP and scan the extracted folder.
2. In Steam, right-click Stellar Blade and choose **Manage → Browse local files**.
3. Copy the **DragonD** folder to `SB\Content\Paks\~mods\`. Create `~mods` if needed. The folder `~mods\DragonD` should contain 18 files.
4. Launch the game normally. Use the starting hairstyle and **Planet Diving Suit (7th)**. Press and release **F8** to toggle eyelash colors while wearing the suit.

To uninstall, close the game and move only the DragonD folder out of the game directory. Remove older Dragon D editions from Paks before testing. Avoid other mods that replace ItemTable, EquipmentTable or the same character slots.

## What's in the package

- Six Unreal Engine containers for the outfit and animated dragon tail, materials, face, hair, horns, ears and lashes. Each container has a .pak, .utoc and .ucas file.
- Four text files with English and Brazilian Portuguese instructions, a package inventory and individual SHA-256 checksums.
- No EXE, DLL, installer or external scripts. The Unreal animation Blueprint handles the tail, collision and the F8 shortcut in game.

## Verification

The extracted build mounted with the Steam base files from build 26123051, excluding the paid DLC containers and other mods. The offline reader decoded 199 mod packages and resolved 462 direct dependencies. An in-game test of the new hair rig and shading on a base-only installation is still pending. This edition uses a different hair controller and material from 7.26.

Microsoft Defender reported no threats in the ZIP or its extracted contents on December 22, 2026. This result is specific to the files and scan date. Check the SHA-256 before installing.

`29c2436df729a3675062d3e72c4ec16d53ae9d9c38ad89641233cde29e1e4775`

Unofficial fan project. Keep this build private pending review of redistribution permissions for game-derived content.

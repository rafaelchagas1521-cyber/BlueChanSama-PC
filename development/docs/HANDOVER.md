# BlueChanSama · PC-01 maintenance notes

[Installation and downloads](../README.md#english) · [Full development record in Portuguese](RETOMADA.md) · [File inventory](pc-01.json)

**Keep 7.26 NieR as the in-game reference.** The author approved its overall appearance and movement. The 7.27 RC1 Base package passed isolated asset checks against Steam build 26123051. The reversible local swap passed file verification. The test machine had DLC and other mods installed. Visual parity and a real play session on a clean base-only installation remain open.

## What changed and why

- **01 Materials and 03 Face.** Check both facial variants and blinking. A neutral pose can hide gaps in facial scales and eyelid contact. Check skin texture, material switches and alpha together when a stocking pattern persists after tint changes.
- **02 Outfit.** Equip Planet Diving Suit (7th). Check the skirt and hands through turns, crouching and raised arms. The tail varies direction during movement. Sphere traces correct contact with surfaces that respond to the trace channel. Fast turns and narrow corners may still cause clipping.
- **04 Hair.** Moving the mesh alone left the secondary ponytail accessory and lost motion. Version 7.26 cleared `Hair_000.EquipmentAlias2` in `ItemTable` and aligned the default hair animation and long-hair settings in `EquipmentTable` with Noble Elegance. Test drawing and sheathing the sword. Both tables are full replacements. Recheck the original rows and other mods after game updates.
- **05 Noble.** Compare both styles if Noble Elegance is already unlocked. Base uses NIKKE resources available in the standard game. The U coordinates of sections 2, 3, 4, 5 and 7 were remapped for the new strand mask. The skeleton mapping also changed. Both styles retain 239,095 vertices, 304,180 triangles and 144 bones each. Estimated mask coverage differed by up to 2.5 percentage points. Lighting and motion still need in-game testing.
- **06 Lash.** With the outfit equipped, press and release F8 twice. The lashes start black.

## Release criteria

1. Compare the editions one at a time under matching light and camera settings. Record the crown, bangs, side locks and back in the salon and outdoors.
2. Walk and run for 20 seconds each. Stop, turn, raise the arms and approach a wall and a ramp. Record clipping and recovery.
3. Repeat on a PC without paid DLC or other mods. Use the starter hairstyle and outfit. Reload and verify that the character still appears correctly.
4. Record build, edition, equipment, other mods, steps, expected and observed results, and evidence. Keep RC status until reviewed.
5. Verify each extracted package against its manifest. Only the four hair files listed under `changed` in [pc-01.json](pc-01.json) differ between the two PC-01 editions. Keep these archives available for rollback.

The repository contains historical source code. Rebuilding PC-01 also requires local working files and the original development environment. The [Portuguese handover](RETOMADA.md) lists local source and audit paths. Keep development tools out of the manual installation ZIPs. Public redistribution permissions remain unconfirmed.

# Development Journey · BlueChanSama

[Português](JORNADA.md) · [English](JOURNEY.md) · [Installation](English.md)

The first images show concepts and modeling studies. The last two are Steam screenshots. Links lead to the migrated commits.

## 1 · The silhouette

D began with three design directions. The chosen mix was 70% C and 30% B. In profile, the horns had to stand clear of the buns and the tail had to follow the dress line.

<img src="development/concepts/D-turnaround.png" alt="Approved concept · turnaround" width="760">

*Approved concept · turnaround* · [D](https://github.com/shokunin-karasu/BlueChanSama-PC/commit/d2f862e5f9663e6286a81b2d209a68015ca5ac25)

## 2 · The scales disappeared when Eve smiled

The cheek scales looked right at rest. When Eve smiled, her skin moved past them. In 6.4 the pattern was projected into the native skin UVs. Facial expression became part of each review.

<img src="development/models/previews/scale-angulo.png" alt="3D scale study" width="320">

*3D scale study* · [6.4](https://github.com/shokunin-karasu/BlueChanSama-PC/commit/5db7c5ddd996107669673f7a2e0466434930a1b5)

## 3 · Giving the hair weight

Version 6.8.2 split 174 rear hair strips across three layers. Later tests addressed contact with the arms, flaring ends and side locks during turns. The rear camera revealed issues hidden from the front.

<img src="development/models/previews/back.png" alt="Blender rear study" width="320">

*Blender rear study* · [6.8.2](https://github.com/shokunin-karasu/BlueChanSama-PC/commit/e987a47ffe12637a190dbe7905a83cb8c1f3fcc5)

## 4 · From dress to tail

After the hand, boot and waist adjustments in 6.9.0, attention shifted to motion. The tail gained a segmented underside, a navy back and a cyan tip. Version 7.24 introduced segment sweeps for scene contact. Tight corners and quick turns still test its limits.

<img src="images/bluechansama-outfit.jpg" alt="Steam screenshot · 7.25" width="760">

*Steam screenshot · 7.25* · [6.9.0](https://github.com/shokunin-karasu/BlueChanSama-PC/commit/64284aaef014c111378c054d615164813dae5285)

## 5 · The starter hairstyle

In 7.25, copying the mesh left the sword attachment visible and changed hair motion. Version 7.26 corrected the accessory and animation controller through the item and equipment tables. The NieR edition became the in-game reference.

<img src="images/bluechansama-portrait.jpg" alt="Steam screenshot before the fix · 7.25" width="760">

*Steam screenshot before the fix · 7.25* · [PC-01](https://github.com/shokunin-karasu/BlueChanSama-PC/commit/8cc4986c49dbe9d6acd1dceb399414dcc3d661de)

## 6 · Base 7.27 RC1

To remove the NieR dependency, Base uses resources present in the standard game. Each hairstyle retains 239,095 vertices. Four of the 18 installed files differ. Testing without DLC revealed a sharp bend in the hair. A fix and further motion tests are pending.

[Base RC1](https://github.com/shokunin-karasu/BlueChanSama-PC/commit/cd547f93eacbd6b8e4b765078bf7b1c3bd689120) · [PC-01](https://github.com/shokunin-karasu/BlueChanSama-PC/commit/064594aabc31cba591d63ee3c2467c58911755e7) · [SHA-256](verification/pc-01.json)

[Technical history in Portuguese](development/HISTORICO.md) · [Maintenance notes](development/docs/HANDOVER.md)

## Final base game release

The final package keeps all 18 files from 7.26 and adds a hair support module. In-game testing without DLC confirmed hair movement and arm collision. [Installation guide](English.md)

# E2A Badalona Dream Team 1992: V001 build scripts

Code only. The source footage (owner's Badalona shoot, 37 iPhone MOVs), the voices, music and archive photos are
NOT in this public repo. Deliverables and full edit notes live in the project folder
`E2A_BADALONA_DREAM_TEAM_1992/V001/` (see `E2A_Badalona_Dream_Team_EDIT_NOTES.md`).

Pipeline (working dir /tmp/bdl): `mez.sh` (HLG→Rec.709 mezzanines) → `compose_stairs.py` (two Adrià takes on one
locked-off frame, ECC alignment + feathered seam) → `edit_v001.py OUT [--clean]` (picture, graphics, subtitles) →
`mix_v001.py` (real voices + Nathaniel + music ducking + E2A SFX, −14 LUFS) → ffmpeg mux → `export_srt.py`,
`make_cover.py`. `commons.py` / `dl_archive.sh` fetch the licensed Wikimedia Commons images.

# E2A Graphics Engine V2 · third-party data and licences

One section per source. A source is listed here BEFORE any file derived from it enters the repository.

## 1. CMU Graphics Lab Motion Capture Database (body engine M2)

| | |
|---|---|
| Source | Carnegie Mellon University Graphics Lab Motion Capture Database, mocap.cs.cmu.edu |
| Copy used | BVH conversion by Bruce Hahne (cgspeed.com), mirrored in the public GitHub repository `una-dinosauria/cmu-mocap` |
| Subjects used | 06 and 102 (basketball), 09, 16, 104, 124, 127, 128, 141 (running, stopping, turning, jumping, walking, standing): 157 clips, 8.4 minutes |
| What is in this repository | `template/public/gev2/motion/library.npz` (5.08 MB): joint rotations and hip positions, resampled to 60 fps, retargeted to the E2A 27-bone rig, cleaned, cut and tagged |
| What is NOT in this repository | the BVH files, any video, any name, face or likeness of a performer |
| Commercial use | allowed |

Terms, as printed in the `READMEFIRST.txt` that comes with the BVH conversion (section "USAGE RIGHTS"; the e-mail address is left out here):

> CMU places no restrictions on the use of the original dataset, and I (Bruce) place no additional restrictions on the use of this
> particular BVH conversion.

and, quoted there from mocap.cs.cmu.edu:

> Use this data! This data is free for use in research and commercial projects worldwide. If you publish results obtained using this
> data, we would appreciate it if you would send the citation to your published paper to [CMU contact address], and also would add
> this text to your acknowledgments section: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was
> created with funding from NSF EIA-0196217."

**Acknowledgement.** The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from
NSF EIA-0196217.

The terms were read in the copy named above, not on the live web site.

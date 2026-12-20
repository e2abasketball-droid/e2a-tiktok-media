# C. Render optimisation benchmark — NOT RUN

Status: **NOT RUN (2026-12-20)**. No number in this file is measured.

Why: during this session the shared render lock (`/tmp/lab/render.lock`) was continuously held by the integrator's Client
Studio queue (4 x 423-frame 3D videos) with further stills/sequences of other agents queued behind it, and the 4 CPUs were
shared by 9 agents. A s/frame benchmark of concurrency 1/2/3 under those conditions would measure the other agents, not the
settings, so it was not run (brief: max 1 short 3D clip per agent, one render at a time).

Protocol to run when the machine is idle (single command per variant, under the lock, 12 frames of horns-rp-a-help around the
decision moment, then SSIM against the concurrency-1 / ss-1.5 / ao-on / png reference with `ffmpeg -lavfi ssim`):
variants = concurrency {1,2,3}, look2 `ss` {1, 1.5}, look2 `ao` {on, off}, `--gl` {swangle, angle}, `--image-format`
{jpeg, png}. Report s/frame (wall time / frames) and SSIM; candidate DRAFT preset = ss 1, ao off, jpeg, concurrency 3;
FINAL = the current production settings (unchanged). Not claimed until measured.

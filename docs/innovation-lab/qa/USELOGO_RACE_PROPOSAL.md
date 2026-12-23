# Proposal (owner decision): readiness race in Tactical3D `useLogo` — NOT applied

Status: **PROPOSAL, not implemented.** Tactical3D is the production composition; per the Lab rules its code is unchanged.
Author: Innovation Lab S2 wave 4 (v33guard), 2026-12-21. Base f44ffc75.

## 1. What the code does today
`template/src/t3d/Tactical3D.tsx` (`useLogo`, ~line 264):

```ts
Promise.all([img.onload, fonts Anton, fonts Inter]).then(() => {
  setLogo(img);        // schedules a React commit
  continueRender(h);   // releases the delayRender handle IN THE SAME TICK
});
```
`Tactical3D` returns `null` until `logo` is set. Between `continueRender(h)` and the commit that renders the Scene3D tree, there is
no pending delayRender handle **and** the page is empty (Scene3D's own `useGlbs` / ThreeCanvas handles are not taken yet,
because those components have not rendered). If Remotion reads `window.remotion_renderReady` inside that window, it screenshots
an empty frame. This is the exact root cause wave 2 found and fixed for the Lab galleries (`lab/stable/useAssetsCommitted.ts`).

## 2. Evidence (measured, this session)
Probe comp `UseLogoRace` (`template/src/lab/v33guard/useLogoRace.tsx`, same method as the wave-2 `VIS3AssetsRace`): each frame
remounts a child that uses the hook, and a setter on `window.remotion_renderReady` logs whether the content is in the DOM at the
instant the frame becomes ready. Hook `current` is a **verbatim copy** of Tactical3D's `useLogo` (a test fails if they drift).

| hook | run 1: frames ready-while-empty | run 2 | pixels (mp4, 12 frames) |
|---|---|---|---|
| `current` (Tactical3D today) | **8 / 12** | **6 / 12** | 12/12 content (React won the race every time) |
| `proposed` (patch below) | **0 / 12** | **0 / 12** | 12/12 content |

Render: 270x480, 12 frames, concurrency 2, swangle, under `/tmp/lab/render.lock`. Wave 2 measured 7–9 → 0 for Probe.useAssets.
Command: `cd template && npx remotion bundle src/lab/v33guard/entry.tsx --out-dir B && npx remotion render B UseLogoRace out.mp4
--props='{"hook":"current"}' --log=verbose ... | grep USELOGORACE`.

## 3. Risk assessment (honest)
- The probe remounts on every frame (worst case). Tactical3D mounts **once per render tab**, so the window opens once per tab
  (first frame a tab renders, ~concurrency times per video), not per frame. In both probe runs the pixels were still correct:
  the bad outcome needs Remotion's readiness poll to land in a sub-millisecond window. **Probability per render: low, not 0.**
- No black first frame has been reported in a delivered master that we know of; this is a latent defect, not an incident.
- Impact if it hits: one black/empty frame in a master (would be caught by `scripts/qc-video.py` black-frame check / qc2 RENDER_TECH).

## 4. Proposed patch (minimal, same assets, same handle label; only WHEN the handle is released changes)
```diff
 const useLogo = (src?: string) => {
   const [logo, setLogo] = React.useState<HTMLImageElement | undefined>();
   const [h] = React.useState(() => delayRender('logo + fonts'));
   React.useEffect(() => {
+    let live = true;
     const img = new Image();
     img.src = staticFile(src ?? BT.courtLogo);
     Promise.all([new Promise((r) => (img.onload = r)), document.fonts.load('150px Anton'), document.fonts.load('900 40px Inter')]).then(() => {
-      setLogo(img);
-      continueRender(h);
+      if (live) setLogo(img);
     });
+    return () => {
+      live = false;
+    };
   }, [h]);
+  // release only after the commit that renders with the logo (children have taken their own handles by then)
+  React.useEffect(() => {
+    if (logo) continueRender(h);
+  }, [logo, h]);
   return logo;
 };
```
Expected pixel change: **none** (same image, same fonts, same tree; readiness timing only). The proposed hook is in the probe file
as `useLogoProposed` (tested by `src/lab/v33guard/v33guard.test.mts`).

## 5. Verification plan if the owner approves
1. Apply the diff on a branch. 2. `npx tsc --noEmit` = 0. 3. Pixel parity: 3 stills of an approved Tactical3D episode
   (e.g. frames 0 / mid / last) before vs after → md5 identical. 4. Probe stays as the regression test (`current` must be
   re-synced to the new code and then show 0 ready-while-empty). 5. Do NOT re-render approved masters (no visible change).

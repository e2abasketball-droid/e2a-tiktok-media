// MDS photo — layer model + geometry shared by every photo component.
// A photo is split by tools/mds/photo_layers.py into a clean background PLATE and a SUBJECT cutout (RGBA, same size),
// so motion comes from layers moving at different depths, never from zooming or warping the picture (owner rule).
import {staticFile} from 'remotion';

/** normalised box [x, y, w, h] in 0..1 of the source image */
export type NBox = [number, number, number, number];

export type PhotoLayers = {
  /** clean background plate (public path, e.g. 'mds/photo/local/founder-a_plate.jpg') */
  plate: string;
  /** RGBA cutout of the subject, same size as the plate */
  subject: string;
  /** optional original photo (prints, collages, compare). Falls back to plate + subject */
  full?: string;
  /** optional foreground layer (RGBA, same size) that moves faster than the subject */
  fg?: string;
  /** width / height of the source image */
  aspect: number;
  /** subject bbox (from the layers JSON `subject_bbox_norm`) */
  subjectBox?: NBox;
  /** protected head/face zone (`faces_norm[0]` or `head_box_est_norm`) */
  headBox?: NBox;
};

/**
 * Static framing (NOT animated): scale >= 1 crops into the photo around (cx, cy). Choosing a tighter frame once is
 * editorial framing; animating it would be a Ken Burns zoom, which MDS forbids (use parallax instead).
 */
export type Framing = {scale?: number; cx?: number; cy?: number};

export type Rect = {left: number; top: number; width: number; height: number};

/** Cover-fit an image of `aspect` into W x H with static framing + overscan (room for parallax travel). */
export const coverRect = (aspect: number, W: number, H: number, framing: Framing = {}, overscan = 1.06): Rect => {
  const s = (framing.scale ?? 1) * overscan;
  const height = Math.max(H, W / aspect) * s;
  const width = height * aspect;
  const cx = framing.cx ?? 0.5;
  const cy = framing.cy ?? 0.5;
  let left = W / 2 - cx * width;
  let top = H / 2 - cy * height;
  // keep the frame covered (with the overscan margin left for travel)
  left = Math.min(0, Math.max(W - width, left));
  top = Math.min(0, Math.max(H - height, top));
  return {left, top, width, height};
};

/** normalised source box -> screen px box inside a rect */
export const boxIn = (r: Rect, b: NBox) => ({x: r.left + b[0] * r.width, y: r.top + b[1] * r.height, w: b[2] * r.width, h: b[3] * r.height});

export const src = (p: string) => (/^(https?:|data:|blob:)/.test(p) ? p : staticFile(p));

/** Build a PhotoLayers record from the file stem used by photo_layers.py (`<dir>/<name>_plate.jpg` ...). */
export const layersFromStem = (dir: string, name: string, meta: {aspect: number; subjectBox?: NBox; headBox?: NBox}): PhotoLayers => ({
  plate: `${dir}/${name}_plate.jpg`,
  subject: `${dir}/${name}_subject.webp`,
  full: `${dir}/${name}_full.jpg`,
  ...meta,
});

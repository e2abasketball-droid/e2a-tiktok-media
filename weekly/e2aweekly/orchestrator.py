"""Episode state machine with human gates, idempotent steps, limited retries and a JSON-lines job log.

States: IDLE → COLLECTING → DEDUPLICATING → VERIFYING → READY_FOR_EDITORIAL → EDITORIAL_APPROVED* → SCRIPTING → SCRIPT_READY
        → ASSET_PREPARATION → READY_FOR_RENDER → RENDERING → QA → AWAITING_APPROVAL → APPROVED* → ARCHIVED; BLOCKED from anywhere.
(*) human gates: only reachable with an approval record {gate, approver, timestamp}. Voice generation (credits) needs gate
VOICE_GENERATION. Nothing here schedules, publishes or calls a paid API; `run_step` only executes the callable it is given.

    ep = Episode.load("ep002", base=...)       # episodes/epNNN/state.json
    ep.approve("EDITORIAL_APPROVED", approver="owner", timestamp="2026-12-28T09:00:00+11:00")
    ep.transition("EDITORIAL_APPROVED")
    ep.run_step("script", inputs, fn)          # idempotent: same (episode, step, input hash) → cached result
"""
from __future__ import annotations
import hashlib, json, time
from pathlib import Path

from .models import ROOT, now, new_id

STATES = ["IDLE", "COLLECTING", "DEDUPLICATING", "VERIFYING", "READY_FOR_EDITORIAL", "EDITORIAL_APPROVED", "SCRIPTING",
          "SCRIPT_READY", "ASSET_PREPARATION", "READY_FOR_RENDER", "RENDERING", "QA", "AWAITING_APPROVAL", "APPROVED",
          "ARCHIVED", "BLOCKED"]
TRANSITIONS = {
    "IDLE": {"COLLECTING"},
    "COLLECTING": {"DEDUPLICATING"},
    "DEDUPLICATING": {"VERIFYING"},
    "VERIFYING": {"READY_FOR_EDITORIAL", "COLLECTING"},
    "READY_FOR_EDITORIAL": {"EDITORIAL_APPROVED", "VERIFYING"},
    "EDITORIAL_APPROVED": {"SCRIPTING"},
    "SCRIPTING": {"SCRIPT_READY"},
    "SCRIPT_READY": {"ASSET_PREPARATION", "SCRIPTING"},
    "ASSET_PREPARATION": {"READY_FOR_RENDER"},
    "READY_FOR_RENDER": {"RENDERING", "ASSET_PREPARATION"},
    "RENDERING": {"QA"},
    "QA": {"AWAITING_APPROVAL", "RENDERING", "SCRIPTING", "ASSET_PREPARATION"},
    "AWAITING_APPROVAL": {"APPROVED", "RENDERING", "SCRIPTING"},
    "APPROVED": {"ARCHIVED"},
    "ARCHIVED": set(),
    "BLOCKED": {"IDLE", "COLLECTING", "VERIFYING", "READY_FOR_EDITORIAL", "SCRIPTING", "ASSET_PREPARATION", "RENDERING", "QA"},
}
HUMAN_GATES = {"EDITORIAL_APPROVED": "EDITORIAL_APPROVED", "APPROVED": "APPROVED"}
APPROVAL_GATES = {"EDITORIAL_APPROVED", "VOICE_GENERATION", "MUSIC_GENERATION", "AVATAR_GENERATION", "APPROVED"}
CREDIT_STEPS = {"voice": "VOICE_GENERATION", "music": "MUSIC_GENERATION", "avatar": "AVATAR_GENERATION"}
MAX_RETRIES = 2


class GateError(RuntimeError):
    pass


def input_hash(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()[:16]


class Episode:
    def __init__(self, episode_id: str, base: Path | str | None = None, jobs_log: Path | str | None = None):
        self.id = episode_id
        self.base = Path(base) if base else ROOT / "episodes"
        self.dir = self.base / episode_id
        self.path = self.dir / "state.json"
        self.jobs_log = Path(jobs_log) if jobs_log else ROOT / "var" / "jobs.jsonl"
        self.state = {"episode_id": episode_id, "state": "IDLE", "history": [], "approvals": [], "steps": {}, "costs": []}

    @classmethod
    def load(cls, episode_id, base=None, jobs_log=None):
        ep = cls(episode_id, base, jobs_log)
        if ep.path.exists(): ep.state = json.loads(ep.path.read_text())
        return ep

    def save(self):
        self.dir.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp"); tmp.write_text(json.dumps(self.state, indent=1, ensure_ascii=False)); tmp.replace(self.path)

    @property
    def current(self) -> str:
        return self.state["state"]

    def _log(self, rec: dict):
        self.jobs_log.parent.mkdir(parents=True, exist_ok=True)
        with self.jobs_log.open("a") as fh: fh.write(json.dumps(dict(rec, episode_id=self.id, at=now()), ensure_ascii=False) + "\n")

    # ── approvals
    def approve(self, gate: str, approver: str, timestamp: str, note: str = "") -> dict:
        if gate not in APPROVAL_GATES: raise GateError(f"unknown gate {gate}")
        if not approver or not approver.strip(): raise GateError("approval needs a named approver")
        if not timestamp or "T" not in timestamp: raise GateError("approval needs an ISO timestamp")
        rec = {"approval_id": new_id("ap", self.id, gate, approver, timestamp), "gate": gate, "approver": approver.strip(),
               "timestamp": timestamp, "note": note}
        if rec["approval_id"] not in {a["approval_id"] for a in self.state["approvals"]}:
            self.state["approvals"].append(rec); self.save(); self._log({"event": "approval", **rec})
        return rec

    def approval_for(self, gate: str) -> dict | None:
        return next((a for a in reversed(self.state["approvals"]) if a["gate"] == gate), None)

    # ── transitions
    def can(self, to: str) -> bool:
        return to == "BLOCKED" or to in TRANSITIONS.get(self.current, set())

    def transition(self, to: str, reason: str = "") -> str:
        if to not in STATES: raise ValueError(f"unknown state {to}")
        if not self.can(to): raise GateError(f"transition {self.current} → {to} not allowed")
        gate = HUMAN_GATES.get(to)
        appr = self.approval_for(gate) if gate else None
        if gate and not appr: raise GateError(f"{to} requires an approval record (gate {gate}) with approver + timestamp")
        self.state["history"].append({"from": self.current, "to": to, "at": now(), "reason": reason,
                                      "approval_id": appr["approval_id"] if appr else None})
        self.state["state"] = to; self.save()
        self._log({"event": "transition", "to": to, "reason": reason})
        return to

    def block(self, reason: str):
        return self.transition("BLOCKED", reason)

    # ── idempotent steps
    def step_key(self, step: str, inputs) -> str:
        return f"{self.id}:{step}:{input_hash(inputs)}"

    def run_step(self, step: str, inputs, fn, cost: dict | None = None, sleep=time.sleep, backoff: float = 1.0):
        """Run fn(inputs) once per (episode, step, inputs). Credit steps need their approval gate and record a CostRecord."""
        key = self.step_key(step, inputs)
        if key in self.state["steps"] and self.state["steps"][key]["status"] == "ok":
            self._log({"event": "step_cached", "step": step, "key": key})
            return self.state["steps"][key]["result"]
        gate = CREDIT_STEPS.get(step)
        appr = None
        if gate:
            appr = self.approval_for(gate)
            if not appr: raise GateError(f"step '{step}' spends credits: needs approval record {gate}")
        err = None
        for attempt in range(MAX_RETRIES + 1):
            t0 = time.time()
            try:
                result = fn(inputs)
                self.state["steps"][key] = {"step": step, "status": "ok", "result": result, "attempts": attempt + 1, "at": now()}
                if gate or cost:
                    c = dict(cost or {})
                    rec = {"schema_version": 1, "record_id": new_id("cr", key), "episode_id": self.id, "step": step,
                           "item": c.get("item", step if step in ("voice", "music", "avatar") else "other"),
                           "provider": c.get("provider", "ElevenLabs"), "unit": c.get("unit", "credits"),
                           "quantity": c.get("quantity"), "basis": c.get("basis", "estimate" if c.get("quantity") is not None else "unknown"),
                           "approval_ref": appr["approval_id"] if appr else None, "timestamp": now(), "note": c.get("note", "")}
                    self.state["costs"].append(rec)
                self.save()
                self._log({"event": "step_ok", "step": step, "key": key, "attempt": attempt + 1, "sec": round(time.time() - t0, 3)})
                return result
            except GateError:
                raise
            except Exception as e:
                err = e
                self._log({"event": "step_error", "step": step, "key": key, "attempt": attempt + 1, "error": repr(e)[:300]})
                if attempt < MAX_RETRIES and not gate:          # never auto-retry a credit-spending call
                    sleep(backoff * (2 ** attempt)); continue
                break
        self.state["steps"][key] = {"step": step, "status": "error", "error": repr(err)[:300], "at": now()}
        self.save()
        raise RuntimeError(f"step {step} failed after retries: {err!r}")


def schedule() -> dict:
    p = ROOT / "data" / "schedule.json"
    return json.loads(p.read_text()) if p.exists() else {"enabled": False}

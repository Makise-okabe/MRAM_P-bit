#!/usr/bin/env python3
"""DEV02 candidate kernel: persistent joint gain/offset; no campaign entry point.

Derived from the frozen offset-buffered kernel; historical sources untouched.
Represented-energy retention is the nominal symmetric encoded objective, not
an equilibrium energy for the nonideal transition rule.
"""
from __future__ import annotations

import heapq
import math
import random

from experiments.fyp_tail_probe import K, CHECKPOINTS, lattice_codes
from experiments.fyp_first_block_20261120 import hex_state, state_from_hex
from experiments.fyp_ideal_solver import exact_original_cut, representation
from experiments.m1_precision_codebooks import build_global
from experiments.m0_ising_math import sigmoid
from experiments.m1_biqmac_ideal_pilot import original_cut, represented_energy
from experiments.m1_biqmac_reference_quality_gate import schedule_beta

class PassiveBuffer:
    """Lowest represented energy, earliest first visit; original cut is payload."""
    def __init__(self, capacity=K):
        if capacity < 1:
            raise ValueError("positive capacity required")
        self.capacity = capacity
        self.first_seen = {}
        self.active = {}
        self.heap = []

    def observe(self, state, energy, attempt, cut):
        if state in self.first_seen:
            return
        self.first_seen[state] = attempt
        key = (energy, attempt, state)
        if len(self.active) == self.capacity:
            worst = self.heap[0]
            worst_key = (-worst[0], -worst[1], worst[2])
            if key >= worst_key:
                return
            popped = heapq.heappop(self.heap)
            del self.active[popped[2]]
        self.active[state] = {"state_hex": format(state, "x"), "energy": energy,
                              "first_visit": attempt, "original_cut": cut}
        heapq.heappush(self.heap, (-energy, -attempt, state))

    def rows(self):
        return sorted(self.active.values(), key=lambda r: (r["energy"], r["first_visit"], int(r["state_hex"], 16)))


FORMATS = ("ref64", "fp4", "fp5", "fp6", "int4", "int5", "int6")

def dev02_representation(graph, fmt):
    if fmt not in FORMATS:
        raise ValueError("unregistered DEV02 format")
    if fmt == "ref64":
        return representation(graph, fmt)
    return build_global(graph, "fp" if fmt.startswith("fp") else "int", int(fmt[-1]))

def validate_rep(graph, rep):
    # Require one canonical edge per source edge and exact mirrored adjacency.
    if len(rep["edges"]) != len(graph.edges):
        raise ValueError("edge coverage mismatch")
    expected = [[] for _ in range(graph.n)]
    for (i,j,_), (u,v,q) in zip(graph.edges, rep["edges"]):
        if (i,j) != (u,v) or not 0 <= i < j < graph.n or not math.isfinite(q):
            raise ValueError("invalid represented edge")
        expected[i].append((j,q))
        expected[j].append((i,q))
    if [list(row) for row in rep["adjacency"]] != expected:
        raise ValueError("asymmetric or inconsistent adjacency")
    lattice_codes(rep)

def solve_joint_buffered(graph, rep, beta, updates, seed, *, source_rep=None,
                   checkpoints=CHECKPOINTS, capacity=K, gains=None, offsets=None):
    """Arithmetic and RNG order match the archived kernel; added logging passive."""
    if not updates >= 1 or not (beta > 0 and math.isfinite(beta)) or any(t < 1 or t > updates for t in checkpoints):
        raise ValueError("invalid solver settings")
    if 2*sum(abs(int(w)) for _, _, w in graph.edges) >= 2**53:
        raise ValueError("original-score cache not exactly representable")
    validate_rep(graph, rep)
    gains = (1.0,) * graph.n if gains is None else tuple(float(x) for x in gains)
    if len(gains) != graph.n or any(not math.isfinite(x) or x <= 0 for x in gains):
        raise ValueError("gain bank must contain one finite positive gain per spin")
    offsets = (0.0,) * graph.n if offsets is None else tuple(float(x) for x in offsets)
    if len(offsets) != graph.n or any(not math.isfinite(x) for x in offsets):
        raise ValueError("offset bank must contain one finite logit per spin")
    rng = random.Random(seed)
    spins = [1 if rng.randrange(2) else -1 for _ in range(graph.n)]
    state = int(hex_state(spins), 16)
    adj = rep["adjacency"]
    fields = [sum(q*spins[j] for j, q in adj[i]) for i in range(graph.n)]
    energy = represented_energy(rep["edges"], spins)
    best_e, best_state = energy, tuple(spins)
    source_rep = source_rep or representation(graph, "ref64")
    validate_rep(graph, source_rep)
    if any(q != -float(w) or int(w) != w for (_,_,q), (_,_,w) in zip(source_rep["edges"], graph.edges)):
        raise ValueError("source representation must match original integer weights")
    src_adj = source_rep["adjacency"]
    src_field = [sum(q*spins[j] for j, q in src_adj[i]) for i in range(graph.n)]
    current_cut = original_cut(graph, spins)
    V = M = R = R_last = current_cut
    V_state = M_state = last_state = best_state
    flips = improvements = 0
    snaps, checkpoint_set = [], set(checkpoints)
    buffer = PassiveBuffer(capacity)
    buffer.observe(state, energy, 0, current_cut)
    minimum_states = {state}
    for step in range(updates):
        i = rng.randrange(graph.n)
        u = rng.random()
        b = schedule_beta(beta, "linear", step, updates)
        old = spins[i]
        logit = (2*b*fields[i])*gains[i] + offsets[i]
        if not math.isfinite(logit):
            raise ValueError("nonfinite logit")
        nxt = 1 if u < sigmoid(logit) else -1
        if nxt != old:
            delta = nxt-old
            current_cut -= old*src_field[i]
            energy += 2*old*fields[i]
            spins[i] = nxt
            state ^= 1 << i
            flips += 1
            for j, q in adj[i]:
                fields[j] += q*delta
            for j, q in src_adj[i]:
                src_field[j] += q*delta
            buffer.observe(state, energy, step+1, current_cut)
        if current_cut > V:
            V, V_state = current_cut, tuple(spins)
        if energy < best_e:
            best_e, best_state = energy, tuple(spins)
            improvements += 1
            R = M = current_cut
            M_state = best_state
            R_last, last_state = current_cut, best_state
            minimum_states = {state}
        elif energy == best_e:
            R_last = current_cut
            minimum_states.add(state)
            if nxt != old:
                last_state = tuple(spins)
            if current_cut > M:
                M, M_state = current_cut, tuple(spins)
        if step+1 in checkpoint_set:
            if current_cut != exact_original_cut(graph, spins):
                raise AssertionError("original-score cache drift")
            snaps.append({"attempt": step+1, "beta": b, "current_state_hex": hex_state(spins),
                          "V": V, "M": M, "R": R, "R_last": R_last,
                          "unreached": None, "selection": V-M, "tie": M-R})
    final_e = represented_energy(rep["edges"], spins)
    saved = represented_energy(rep["edges"], best_state)
    if final_e != energy or saved != best_e:
        raise AssertionError("exact represented-energy cache parity failed")
    for score, st in ((V, V_state), (M, M_state), (R, best_state), (R_last, last_state)):
        if score != exact_original_cut(graph, st):
            raise AssertionError("saved original score mismatch")
    top = buffer.rows()
    for item in top:
        st = state_from_hex(item["state_hex"], graph.n)
        if item["original_cut"] != exact_original_cut(graph, st) or item["energy"] != represented_energy(rep["edges"], st):
            raise AssertionError("buffer payload mismatch")
    if not V >= M >= R or not M >= R_last or not V >= max(x["original_cut"] for x in top) >= R:
        raise AssertionError("passive output ordering failed")
    return {"seed": seed, "attempted_updates": updates, "actual_flips": flips,
            "improvements": improvements, "returned_original_cut": R,
            "final_original_cut": original_cut(graph, spins),
            "returned_represented_energy": saved, "final_represented_energy": final_e,
            "returned_state_hex": hex_state(best_state), "V": V, "M": M, "R": R,
            "R_last": R_last, "V_state_hex": hex_state(V_state),
            "M_state_hex": hex_state(M_state), "checkpoints": snaps,
            "buffer": top, "buffer_best_original_cut": max(x["original_cut"] for x in top),
            "minimum_distinct_states": len(minimum_states), "visited_distinct_states": len(buffer.first_seen)}



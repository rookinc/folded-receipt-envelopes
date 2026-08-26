#!/usr/bin/env python3

import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_OUT = ROOT / "artifacts/json/fre_001_x12_receipt_envelope_torsor.v1.json"

# ------------------------------------------------------------
# CANONICAL INPUT FROM PAPER 10
#
# Imported theorem surface:
#
#   X12_tilde = X12 x F2
#   D(x,e) = (x,e xor 1)
#   D^2 = 1
#   D is fixed-point-free
#
# FRE-001 does not re-prove the provenance of these statements.
# It derives the receipt-envelope torsor consequence.
# ------------------------------------------------------------

X12 = tuple(range(12))
F2 = (0, 1)

cover = tuple((x, e) for x in X12 for e in F2)


def projection(state):
    x, _ = state
    return x


def deck(state):
    x, e = state
    return (x, e ^ 1)


fibres = {
    x: tuple(state for state in cover if projection(state) == x)
    for x in X12
}

# ------------------------------------------------------------
# BASIC IMPORT CONSISTENCY
# ------------------------------------------------------------

cover_vertex_count = len(cover)
base_vertex_count = len(X12)
envelope_count = len(fibres)

envelope_size_profile = {}
for fibre in fibres.values():
    envelope_size_profile[len(fibre)] = (
        envelope_size_profile.get(len(fibre), 0) + 1
    )

deck_square_failures = [
    state
    for state in cover
    if deck(deck(state)) != state
]

deck_fixed_points = [
    state
    for state in cover
    if deck(state) == state
]

deck_fibre_escape_failures = []

for x, fibre in fibres.items():
    fibre_set = set(fibre)

    for state in fibre:
        if deck(state) not in fibre_set:
            deck_fibre_escape_failures.append(
                {
                    "base": x,
                    "state": list(state),
                    "deck_state": list(deck(state)),
                }
            )

# ------------------------------------------------------------
# C2-TORSOR TEST
#
# C2 = {0,1}, acting by D^g.
#
# Free:
#   g.s = s implies g = identity.
#
# Transitive:
#   for every a,b in a fibre there exists g with g.a = b.
# ------------------------------------------------------------


def act(g, state):
    if g == 0:
        return state
    if g == 1:
        return deck(state)
    raise ValueError("C2 action accepts only 0 or 1")


free_envelopes = []
transitive_envelopes = []
torsor_envelopes = []
torsor_failures = []

for x, fibre in fibres.items():
    free = True
    transitive = True

    for state in fibre:
        for g in F2:
            if act(g, state) == state and g != 0:
                free = False

    for a in fibre:
        for b in fibre:
            witnesses = [
                g
                for g in F2
                if act(g, a) == b
            ]
            if len(witnesses) != 1:
                transitive = False

    if free:
        free_envelopes.append(x)

    if transitive:
        transitive_envelopes.append(x)

    if free and transitive:
        torsor_envelopes.append(x)
    else:
        torsor_failures.append(
            {
                "base": x,
                "free": free,
                "transitive": transitive,
            }
        )

# ------------------------------------------------------------
# LABEL-INDEPENDENCE TEST
#
# Independently swap the two coordinate labels in each fibre.
# There are 2^12 = 4096 choices.
#
# For each gauge choice s : X12 -> F2, define
#
#   phi_s(x,e) = (x,e xor s(x)).
#
# Conjugate the deck action by phi_s and verify that it remains
# the same free transitive C2 action.
# ------------------------------------------------------------


def relabel(state, gauge):
    x, e = state
    return (x, e ^ gauge[x])


def relabel_inverse(state, gauge):
    # Every fibre swap is its own inverse.
    return relabel(state, gauge)


def conjugated_deck(state, gauge):
    return relabel(
        deck(
            relabel_inverse(state, gauge)
        ),
        gauge,
    )


relabeling_count = 0
relabeling_failures = []

for bits in itertools.product(F2, repeat=len(X12)):
    gauge = dict(zip(X12, bits))
    relabeling_count += 1

    failures = [
        state
        for state in cover
        if conjugated_deck(state, gauge) != deck(state)
    ]

    if failures:
        relabeling_failures.append(
            {
                "gauge_bits": list(bits),
                "failure_count": len(failures),
            }
        )

# ------------------------------------------------------------
# NULL TEST
#
# Replace D by the identity action.
#
# A two-element fibre remains a two-element fibre, but the
# nonidentity C2 element fixes every point. Therefore the
# action must fail the torsor test.
# ------------------------------------------------------------


def null_act(g, state):
    if g not in F2:
        raise ValueError("C2 action accepts only 0 or 1")
    return state


identity_null_torsor_count = 0
identity_null_details = []

for x, fibre in fibres.items():
    free = True
    transitive = True

    for state in fibre:
        for g in F2:
            if null_act(g, state) == state and g != 0:
                free = False

    for a in fibre:
        for b in fibre:
            witnesses = [
                g
                for g in F2
                if null_act(g, a) == b
            ]
            if len(witnesses) != 1:
                transitive = False

    if free and transitive:
        identity_null_torsor_count += 1

    identity_null_details.append(
        {
            "base": x,
            "free": free,
            "transitive": transitive,
            "torsor": free and transitive,
        }
    )

# ------------------------------------------------------------
# PAPER 13 THEOREM-CANDIDATE CHECKS
# ------------------------------------------------------------

checks = {
    "cover_has_24_states":
        cover_vertex_count == 24,

    "base_has_12_states":
        base_vertex_count == 12,

    "exactly_12_envelopes":
        envelope_count == 12,

    "every_envelope_has_size_2":
        envelope_size_profile == {2: 12},

    "deck_has_order_2":
        len(deck_square_failures) == 0,

    "deck_is_fixed_point_free":
        len(deck_fixed_points) == 0,

    "deck_preserves_every_envelope":
        len(deck_fibre_escape_failures) == 0,

    "all_envelopes_are_free_C2_actions":
        len(free_envelopes) == 12,

    "all_envelopes_are_transitive_C2_actions":
        len(transitive_envelopes) == 12,

    "all_envelopes_are_C2_torsors":
        len(torsor_envelopes) == 12,

    "all_4096_fibre_relabellings_tested":
        relabeling_count == 4096,

    "torsor_action_survives_all_fibre_relabellings":
        len(relabeling_failures) == 0,

    "identity_action_null_has_no_torsor_envelopes":
        identity_null_torsor_count == 0,
}

audit_pass = all(checks.values())

result = {
    "artifact_id":
        "fre_001_x12_receipt_envelope_torsor",

    "version": 1,

    "status":
        "paper13_theorem_candidate",

    "canonical_input":
        "Quantum Relativity Paper 10",

    "canonical_input_claims": [
        "X12_tilde = X12 x F2",
        "D(x,e) = (x,e xor 1)",
        "D^2 = 1",
        "D is fixed-point-free",
    ],

    "new_paper13_claim":
        (
            "Each fibre of the canonical X12 orientation double "
            "cover is intrinsically a C2-torsor under the certified "
            "deck action, independent of any preferred sheet origin."
        ),

    "counts": {
        "cover_vertex_count": cover_vertex_count,
        "base_vertex_count": base_vertex_count,
        "envelope_count": envelope_count,
        "envelope_size_profile": envelope_size_profile,
        "deck_square_failure_count":
            len(deck_square_failures),
        "deck_fixed_point_count":
            len(deck_fixed_points),
        "deck_fibre_escape_failure_count":
            len(deck_fibre_escape_failures),
        "free_envelope_count":
            len(free_envelopes),
        "transitive_envelope_count":
            len(transitive_envelopes),
        "torsor_envelope_count":
            len(torsor_envelopes),
        "fibre_relabelling_count":
            relabeling_count,
        "fibre_relabelling_failure_count":
            len(relabeling_failures),
        "identity_null_torsor_count":
            identity_null_torsor_count,
    },

    "checks": checks,

    "audit_pass": audit_pass,

    "verdict":
        (
            "x12_receipt_envelopes_are_label_free_C2_torsors"
            if audit_pass
            else
            "x12_receipt_envelope_torsor_test_failed"
        ),

    "boundary": [
        "Paper 10 orientation-cover theorems are imported as canon.",
        "FRE-001 does not re-prove the provenance of the X12 cover.",
        "No triangle receipt classification is proved here.",
        "No identification D = Delta is made.",
        "No identification D = K is made.",
        "No identification D = r1 is made.",
        "No identification with Thalean time is made.",
        "No physical interpretation is made.",
    ],
}

JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
JSON_OUT.write_text(
    json.dumps(result, indent=2, sort_keys=True) + "\n"
)

print("== FRE-001 X12 RECEIPT ENVELOPE TORSOR ==")
print("canonical_input: Quantum Relativity Paper 10")
print("cover_vertex_count:", cover_vertex_count)
print("base_vertex_count:", base_vertex_count)
print("envelope_count:", envelope_count)
print("envelope_size_profile:", envelope_size_profile)
print("deck_square_failure_count:", len(deck_square_failures))
print("deck_fixed_point_count:", len(deck_fixed_points))
print(
    "deck_fibre_escape_failure_count:",
    len(deck_fibre_escape_failures),
)
print("free_envelope_count:", len(free_envelopes))
print(
    "transitive_envelope_count:",
    len(transitive_envelopes),
)
print("torsor_envelope_count:", len(torsor_envelopes))
print("fibre_relabelling_count:", relabeling_count)
print(
    "fibre_relabelling_failure_count:",
    len(relabeling_failures),
)
print(
    "identity_null_torsor_count:",
    identity_null_torsor_count,
)

for key, value in checks.items():
    print("CHECK:", key + ":", str(value).lower())

print("audit_pass:", str(audit_pass).lower())
print("verdict:", result["verdict"])
print("json:", JSON_OUT)

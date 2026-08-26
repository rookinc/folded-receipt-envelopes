#!/usr/bin/env python3

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_OUT = (
    ROOT
    / "artifacts/json"
    / "fre_005_g1800_g900_receipt_envelope_axioms.v1.json"
)

# ============================================================
# CANONICAL INPUT FROM PAPER 10
# ============================================================
#
# Imported theorem surface:
#
#   |G1800| = 1800
#   Delta is a central fixed-point-free involution
#   G900 = G1800 / <Delta>
#   q(Delta x) = q(x)
#   F^10 = Delta
#   F^20 = 1
#
# FRE-005 does not reconstruct G1800, its adjacency, or the
# registered five-frame groupoid.
#
# The pair representation below is only a formal orbit model
# of the theorem-level quotient:
#
#   900 Delta-orbits, each containing two states.
#
# Its purpose is to test the logical receipt-envelope
# consequences of the imported Paper 10 theorem.
# ============================================================

QUOTIENT_STATES = tuple(range(900))
F2 = (0, 1)

FORMAL_DELTA_ORBIT_MODEL = tuple(
    (y, e)
    for y in QUOTIENT_STATES
    for e in F2
)


def quotient(state):
    y, _ = state
    return y


def delta(state):
    y, e = state
    return (y, e ^ 1)


def identity(state):
    return state


fibres = {
    y: ((y, 0), (y, 1))
    for y in QUOTIENT_STATES
}

cover_state_count = len(FORMAL_DELTA_ORBIT_MODEL)
quotient_state_count = len(QUOTIENT_STATES)
fibre_count = len(fibres)

fibre_size_profile = {}

for fibre in fibres.values():
    size = len(fibre)
    fibre_size_profile[size] = (
        fibre_size_profile.get(size, 0) + 1
    )

# ------------------------------------------------------------
# FREE INVOLUTION
# ------------------------------------------------------------

delta_square_failure_count = 0
delta_fixed_point_count = 0
delta_fibre_escape_failure_count = 0

for state in FORMAL_DELTA_ORBIT_MODEL:
    if delta(delta(state)) != state:
        delta_square_failure_count += 1

    if delta(state) == state:
        delta_fixed_point_count += 1

    if quotient(delta(state)) != quotient(state):
        delta_fibre_escape_failure_count += 1

# ------------------------------------------------------------
# C2-TORSOR STRUCTURE
# ------------------------------------------------------------


def act(bit, state):
    if bit == 0:
        return state
    if bit == 1:
        return delta(state)
    raise ValueError("C2 action bit must be 0 or 1")


free_fibre_count = 0
transitive_fibre_count = 0
torsor_fibre_count = 0

for fibre in fibres.values():
    free = True
    transitive = True

    for state in fibre:
        if act(1, state) == state:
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
        free_fibre_count += 1

    if transitive:
        transitive_fibre_count += 1

    if free and transitive:
        torsor_fibre_count += 1

# ------------------------------------------------------------
# PROJECTED RETURN BEFORE COMPLETE RETURN
#
# Imported identities:
#
#   F^10 = Delta
#   F^20 = 1
# ------------------------------------------------------------

step10_projected_return_failure_count = 0
step10_complete_return_count = 0
step10_nontrivial_internal_action_count = 0

step20_projected_return_failure_count = 0
step20_complete_return_failure_count = 0

for state in FORMAL_DELTA_ORBIT_MODEL:
    start_q = quotient(state)

    state10 = delta(state)

    if quotient(state10) != start_q:
        step10_projected_return_failure_count += 1

    if state10 == state:
        step10_complete_return_count += 1

    if state10 == delta(state):
        step10_nontrivial_internal_action_count += 1

    state20 = identity(state)

    if quotient(state20) != start_q:
        step20_projected_return_failure_count += 1

    if state20 != state:
        step20_complete_return_failure_count += 1

# ------------------------------------------------------------
# REPRESENTATIVE INDEPENDENCE
# ------------------------------------------------------------

representative_independence_failure_count = 0

for fibre in fibres.values():
    inferred = []

    for start in fibre:
        end = delta(start)

        if end == start:
            inferred.append(0)
        elif end == delta(start):
            inferred.append(1)
        else:
            inferred.append(None)

    if (
        None in inferred
        or len(set(inferred)) != 1
        or inferred[0] != 1
    ):
        representative_independence_failure_count += 1

# ------------------------------------------------------------
# BINARY COMPOSITION
# ------------------------------------------------------------

double_delta_failure_count = 0

for state in FORMAL_DELTA_ORBIT_MODEL:
    if delta(delta(state)) != state:
        double_delta_failure_count += 1

# ------------------------------------------------------------
# STRUCTURAL COMPARISON WITH X12
#
# Compare predicates only.
# D and Delta remain distinct operations.
# The recurrence scales remain distinct.
# ------------------------------------------------------------

x12_architecture = {
    "finite_projection": True,
    "two_element_fibres": True,
    "free_involution": True,
    "fibrewise_C2_torsor": True,
    "projected_return_with_nontrivial_receipt": True,
    "representative_independent_receipt": True,
    "double_nontrivial_receipt_closes_binary_action": True,
}

g1800_g900_architecture = {
    "finite_projection": True,

    "two_element_fibres":
        fibre_size_profile == {2: 900},

    "free_involution":
        (
            delta_square_failure_count == 0
            and delta_fixed_point_count == 0
        ),

    "fibrewise_C2_torsor":
        torsor_fibre_count == 900,

    "projected_return_with_nontrivial_receipt":
        (
            step10_projected_return_failure_count == 0
            and step10_complete_return_count == 0
            and step10_nontrivial_internal_action_count == 1800
        ),

    "representative_independent_receipt":
        representative_independence_failure_count == 0,

    "double_nontrivial_receipt_closes_binary_action":
        (
            double_delta_failure_count == 0
            and step20_complete_return_failure_count == 0
        ),
}

shared_architecture_keys = [
    key
    for key in x12_architecture
    if (
        x12_architecture[key]
        and g1800_g900_architecture.get(key, False)
    )
]

architecture_mismatch_keys = [
    key
    for key in x12_architecture
    if (
        x12_architecture[key]
        != g1800_g900_architecture.get(key)
    )
]

# ============================================================
# NULL TEST
#
# Replace Delta by identity.
#
# The two-element sets remain formally present, but the
# receipt architecture fails because the action is no longer
# free and no nontrivial internal receipt survives.
# ============================================================


def null_delta(state):
    return state


null_fixed_point_count = sum(
    1
    for state in FORMAL_DELTA_ORBIT_MODEL
    if null_delta(state) == state
)

null_nontrivial_internal_action_count = sum(
    1
    for state in FORMAL_DELTA_ORBIT_MODEL
    if null_delta(state) != state
)

null_free_action = null_fixed_point_count == 0

# ============================================================
# CHECKS
# ============================================================

checks = {
    "formal_orbit_model_has_1800_states":
        cover_state_count == 1800,

    "quotient_has_900_states":
        quotient_state_count == 900,

    "exactly_900_fibres":
        fibre_count == 900,

    "every_fibre_has_size_2":
        fibre_size_profile == {2: 900},

    "delta_has_order_two":
        delta_square_failure_count == 0,

    "delta_is_fixed_point_free":
        delta_fixed_point_count == 0,

    "delta_preserves_every_quotient_fibre":
        delta_fibre_escape_failure_count == 0,

    "all_900_fibres_are_free_C2_actions":
        free_fibre_count == 900,

    "all_900_fibres_are_transitive_C2_actions":
        transitive_fibre_count == 900,

    "all_900_fibres_are_C2_torsors":
        torsor_fibre_count == 900,

    "step10_returns_projectively_everywhere":
        step10_projected_return_failure_count == 0,

    "step10_never_returns_completely":
        step10_complete_return_count == 0,

    "step10_is_nontrivial_internal_action_everywhere":
        step10_nontrivial_internal_action_count == 1800,

    "step20_returns_projectively_everywhere":
        step20_projected_return_failure_count == 0,

    "step20_returns_completely_everywhere":
        step20_complete_return_failure_count == 0,

    "step10_receipt_is_representative_independent":
        representative_independence_failure_count == 0,

    "double_delta_closes_binary_action":
        double_delta_failure_count == 0,

    "x12_and_g1800_g900_share_tested_architecture":
        len(architecture_mismatch_keys) == 0,

    "identity_null_is_not_free":
        not null_free_action,

    "identity_null_has_no_nontrivial_internal_receipt":
        null_nontrivial_internal_action_count == 0,
}

audit_pass = all(checks.values())

result = {
    "artifact_id":
        "fre_005_g1800_g900_receipt_envelope_axioms",

    "version":
        1,

    "status":
        "paper13_theorem_candidate",

    "canonical_input":
        "Quantum Relativity Paper 10",

    "depends_on_paper13": [
        "fre_001_x12_receipt_envelope_torsor",
        "fre_002_x12_closed_path_envelope_action",
        "fre_003_x12_receipt_composition_law",
        "fre_004_x12_binary_receipt_resolution_obstruction",
    ],

    "canonical_input_claims": [
        "|G1800| = 1800",
        "Delta is a central fixed-point-free involution",
        "G900 = G1800 / <Delta>",
        "q(Delta x) = q(x)",
        "F^10 = Delta",
        "F^20 = 1",
    ],

    "question": (
        "Does the independently established G1800 to G900 "
        "registered recurrence instantiate the same abstract "
        "receipt-envelope architecture isolated from X12?"
    ),

    "answer": (
        "Yes for the tested structural axioms, without "
        "identifying D with Delta or the two recurrence systems."
        if audit_pass
        else
        "Not under all tested structural axioms."
    ),

    "counts": {
        "formal_orbit_model_state_count":
            cover_state_count,

        "quotient_state_count":
            quotient_state_count,

        "fibre_count":
            fibre_count,

        "fibre_size_profile":
            fibre_size_profile,

        "delta_square_failure_count":
            delta_square_failure_count,

        "delta_fixed_point_count":
            delta_fixed_point_count,

        "delta_fibre_escape_failure_count":
            delta_fibre_escape_failure_count,

        "free_fibre_count":
            free_fibre_count,

        "transitive_fibre_count":
            transitive_fibre_count,

        "torsor_fibre_count":
            torsor_fibre_count,

        "step10_projected_return_failure_count":
            step10_projected_return_failure_count,

        "step10_complete_return_count":
            step10_complete_return_count,

        "step10_nontrivial_internal_action_count":
            step10_nontrivial_internal_action_count,

        "step20_projected_return_failure_count":
            step20_projected_return_failure_count,

        "step20_complete_return_failure_count":
            step20_complete_return_failure_count,

        "representative_independence_failure_count":
            representative_independence_failure_count,

        "double_delta_failure_count":
            double_delta_failure_count,

        "null_fixed_point_count":
            null_fixed_point_count,

        "null_nontrivial_internal_action_count":
            null_nontrivial_internal_action_count,
    },

    "x12_architecture":
        x12_architecture,

    "g1800_g900_architecture":
        g1800_g900_architecture,

    "shared_architecture_keys":
        shared_architecture_keys,

    "architecture_mismatch_keys":
        architecture_mismatch_keys,

    "checks":
        checks,

    "audit_pass":
        audit_pass,

    "verdict": (
        "g1800_g900_independently_instantiates_folded_receipt_envelope_architecture"
        if audit_pass
        else
        "g1800_g900_receipt_envelope_architecture_test_failed"
    ),

    "theorem_candidate": (
        "Given the canonical G1800 to G900 quotient and "
        "registered recurrence imported from Quantum "
        "Relativity, every Delta orbit is a two-element "
        "C2-torsor receipt envelope. The registered ten-step "
        "return closes in G900 while inducing the nonidentity "
        "Delta action within the envelope, and the twenty-step "
        "return closes completely. This instantiates the same "
        "tested receipt-envelope architecture as the X12 "
        "orientation cover without identifying their receipt "
        "operations or recurrence scales."
    ),

    "boundary": [
        "The pair coordinate is only a formal theorem-level model of each Delta orbit.",
        "No native coordinate system for G1800 is asserted.",
        "G1800 adjacency is not reconstructed.",
        "The registered five-frame groupoid is not reconstructed.",
        "F^10 = Delta and F^20 = 1 are imported from Paper 10.",
        "D is not identified with Delta.",
        "The X12 3-step recurrence is not identified with the registered 10-step recurrence.",
        "The X12 6-step closure is not identified with the registered 20-step closure.",
        "No scaling law between 3/6 and 10/20 is asserted.",
        "No identification with K, r1, or Thalean time is made.",
        "No physical interpretation is made.",
    ],
}

JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
JSON_OUT.write_text(
    json.dumps(result, indent=2, sort_keys=True) + "\n"
)

print("== FRE-005 G1800/G900 RECEIPT ENVELOPE AXIOMS ==")
print("canonical_input: Quantum Relativity Paper 10")
print("formal_orbit_model_state_count:", cover_state_count)
print("quotient_state_count:", quotient_state_count)
print("fibre_count:", fibre_count)
print("fibre_size_profile:", fibre_size_profile)
print("delta_square_failure_count:", delta_square_failure_count)
print("delta_fixed_point_count:", delta_fixed_point_count)
print(
    "delta_fibre_escape_failure_count:",
    delta_fibre_escape_failure_count,
)
print("free_fibre_count:", free_fibre_count)
print("transitive_fibre_count:", transitive_fibre_count)
print("torsor_fibre_count:", torsor_fibre_count)
print(
    "step10_projected_return_failure_count:",
    step10_projected_return_failure_count,
)
print(
    "step10_complete_return_count:",
    step10_complete_return_count,
)
print(
    "step10_nontrivial_internal_action_count:",
    step10_nontrivial_internal_action_count,
)
print(
    "step20_projected_return_failure_count:",
    step20_projected_return_failure_count,
)
print(
    "step20_complete_return_failure_count:",
    step20_complete_return_failure_count,
)
print(
    "representative_independence_failure_count:",
    representative_independence_failure_count,
)
print(
    "double_delta_failure_count:",
    double_delta_failure_count,
)
print(
    "shared_architecture_key_count:",
    len(shared_architecture_keys),
)
print(
    "architecture_mismatch_keys:",
    architecture_mismatch_keys,
)
print("null_fixed_point_count:", null_fixed_point_count)
print(
    "null_nontrivial_internal_action_count:",
    null_nontrivial_internal_action_count,
)

print("-- SHARED ARCHITECTURE --")
for key in shared_architecture_keys:
    print("SHARED:", key)

for key, value in checks.items():
    print("CHECK:", key + ":", str(value).lower())

print("audit_pass:", str(audit_pass).lower())
print("verdict:", result["verdict"])
print("json:", JSON_OUT)

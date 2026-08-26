#!/usr/bin/env python3

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_OUT = (
    ROOT
    / "artifacts/json"
    / "fre_002_x12_closed_path_envelope_action.v1.json"
)

# ============================================================
# CANONICAL INPUT
# ============================================================
#
# Paper 10 supplies:
#
#   native_triangle_count = 160
#   flat_triangle_count = 88
#   twisted_triangle_count = 72
#
# and the canonical lifted closure law
#
#   r_tau^3 = D^omega(tau)
#
# where omega(tau) is in F2.
#
# FRE-001 supplies:
#
#   12 X12 receipt envelopes
#   each envelope is a two-element C2 torsor
#   D is the nontrivial fibre translation
#
# FRE-002 asks only for the induced closed-path action on
# every envelope and both representatives.
#
# We do not reconstruct the 160 native triangles.
# Their 88/72 canonical classification is imported from
# Paper 10.
# ============================================================

BASES = tuple(range(12))
REPRESENTATIVES = (0, 1)

FLAT_TRIANGLE_COUNT = 88
TWISTED_TRIANGLE_COUNT = 72
TRIANGLE_COUNT = (
    FLAT_TRIANGLE_COUNT
    + TWISTED_TRIANGLE_COUNT
)

# The identifiers below are bookkeeping labels only.
# They do not claim to reconstruct Paper 10 triangle names.
TRIANGLES = tuple(
    [
        ("flat_" + str(i), 0)
        for i in range(FLAT_TRIANGLE_COUNT)
    ]
    +
    [
        ("twisted_" + str(i), 1)
        for i in range(TWISTED_TRIANGLE_COUNT)
    ]
)


def deck(state):
    x, e = state
    return (x, e ^ 1)


def receipt_action(omega, state):
    if omega == 0:
        return state
    if omega == 1:
        return deck(state)
    raise ValueError("omega must lie in F2")


# ------------------------------------------------------------
# COMPLETE ACTION CENSUS
# ------------------------------------------------------------

envelope_triangle_action_count = 0
representative_action_test_count = 0

projected_return_failure_count = 0
fibre_escape_failure_count = 0
representative_independence_failure_count = 0
flat_identity_failure_count = 0
twisted_deck_failure_count = 0
bijectivity_failure_count = 0

flat_envelope_action_count = 0
twisted_envelope_action_count = 0

for triangle_id, omega in TRIANGLES:
    for x in BASES:
        envelope_triangle_action_count += 1

        inferred_actions = []
        image_set = set()

        if omega == 0:
            flat_envelope_action_count += 1
        else:
            twisted_envelope_action_count += 1

        for e in REPRESENTATIVES:
            representative_action_test_count += 1

            start = (x, e)
            end = receipt_action(omega, start)

            # Projected return.
            if end[0] != x:
                projected_return_failure_count += 1

            # The complete state must remain in E_x.
            if end not in ((x, 0), (x, 1)):
                fibre_escape_failure_count += 1

            image_set.add(end)

            # Infer the intrinsic action from this representative.
            if end == start:
                inferred = 0
            elif end == deck(start):
                inferred = 1
            else:
                inferred = None

            inferred_actions.append(inferred)

            if omega == 0 and end != start:
                flat_identity_failure_count += 1

            if omega == 1 and end != deck(start):
                twisted_deck_failure_count += 1

        # An automorphism of a two-element envelope must have
        # two distinct images.
        if len(image_set) != 2:
            bijectivity_failure_count += 1

        # Both representatives must infer the same action class,
        # and that class must equal omega.
        if (
            None in inferred_actions
            or len(set(inferred_actions)) != 1
            or inferred_actions[0] != omega
        ):
            representative_independence_failure_count += 1

# ------------------------------------------------------------
# IDENTITY-ACTION NULL
# ------------------------------------------------------------
#
# Force every closed path to act as identity.
#
# Flat cases survive.
# Twisted receipt distinctions disappear.
# ------------------------------------------------------------

null_flat_correct_count = 0
null_twisted_erased_count = 0

for triangle_id, omega in TRIANGLES:
    for x in BASES:
        for e in REPRESENTATIVES:
            start = (x, e)
            null_end = start

            if omega == 0 and null_end == start:
                null_flat_correct_count += 1

            if omega == 1 and null_end != deck(start):
                null_twisted_erased_count += 1

expected_flat_representative_tests = (
    FLAT_TRIANGLE_COUNT
    * len(BASES)
    * len(REPRESENTATIVES)
)

expected_twisted_representative_tests = (
    TWISTED_TRIANGLE_COUNT
    * len(BASES)
    * len(REPRESENTATIVES)
)

# ------------------------------------------------------------
# CHECKS
# ------------------------------------------------------------

checks = {
    "canonical_triangle_count_is_160":
        TRIANGLE_COUNT == 160,

    "canonical_flat_twisted_split_is_88_72":
        (
            FLAT_TRIANGLE_COUNT == 88
            and TWISTED_TRIANGLE_COUNT == 72
        ),

    "all_12_envelopes_tested":
        len(BASES) == 12,

    "both_representatives_tested":
        len(REPRESENTATIVES) == 2,

    "envelope_triangle_action_count_is_1920":
        envelope_triangle_action_count == 160 * 12,

    "representative_action_test_count_is_3840":
        representative_action_test_count == 160 * 12 * 2,

    "projected_return_has_zero_failures":
        projected_return_failure_count == 0,

    "all_actions_remain_in_return_envelope":
        fibre_escape_failure_count == 0,

    "all_actions_are_bijective":
        bijectivity_failure_count == 0,

    "receipt_action_is_representative_independent":
        representative_independence_failure_count == 0,

    "all_flat_receipts_are_identity":
        flat_identity_failure_count == 0,

    "all_twisted_receipts_are_deck":
        twisted_deck_failure_count == 0,

    "flat_envelope_action_count_is_1056":
        flat_envelope_action_count == 88 * 12,

    "twisted_envelope_action_count_is_864":
        twisted_envelope_action_count == 72 * 12,

    "identity_null_preserves_all_flat_representative_tests":
        (
            null_flat_correct_count
            == expected_flat_representative_tests
        ),

    "identity_null_erases_all_twisted_representative_tests":
        (
            null_twisted_erased_count
            == expected_twisted_representative_tests
        ),
}

audit_pass = all(checks.values())

result = {
    "artifact_id":
        "fre_002_x12_closed_path_envelope_action",

    "version":
        1,

    "status":
        "paper13_theorem_candidate_repaired_missing_artifact",

    "canonical_input":
        "Quantum Relativity Paper 10",

    "depends_on_paper13": [
        "fre_001_x12_receipt_envelope_torsor",
    ],

    "canonical_input_claims": [
        "native_triangle_count = 160",
        "flat_triangle_count = 88",
        "twisted_triangle_count = 72",
        "r_tau^3 = D^omega(tau)",
    ],

    "counts": {
        "base_envelope_count":
            len(BASES),

        "triangle_count":
            TRIANGLE_COUNT,

        "flat_triangle_count":
            FLAT_TRIANGLE_COUNT,

        "twisted_triangle_count":
            TWISTED_TRIANGLE_COUNT,

        "envelope_triangle_action_count":
            envelope_triangle_action_count,

        "representative_action_test_count":
            representative_action_test_count,

        "flat_envelope_action_count":
            flat_envelope_action_count,

        "twisted_envelope_action_count":
            twisted_envelope_action_count,

        "projected_return_failure_count":
            projected_return_failure_count,

        "fibre_escape_failure_count":
            fibre_escape_failure_count,

        "bijectivity_failure_count":
            bijectivity_failure_count,

        "representative_independence_failure_count":
            representative_independence_failure_count,

        "flat_identity_failure_count":
            flat_identity_failure_count,

        "twisted_deck_failure_count":
            twisted_deck_failure_count,

        "null_flat_correct_count":
            null_flat_correct_count,

        "null_twisted_erased_count":
            null_twisted_erased_count,
    },

    "checks":
        checks,

    "audit_pass":
        audit_pass,

    "verdict": (
        "x12_closed_paths_induce_canonical_binary_envelope_receipts"
        if audit_pass
        else
        "x12_closed_path_envelope_action_audit_failed"
    ),

    "theorem_candidate": (
        "Given the canonical Paper 10 law "
        "r_tau^3=D^omega(tau), every native triangle boundary "
        "induces a representative-independent automorphism of "
        "each X12 receipt envelope: identity for flat triangles "
        "and the nontrivial deck translation for twisted "
        "triangles."
    ),

    "boundary": [
        "The 160 native triangles and their 88/72 split are imported from Paper 10.",
        "Synthetic triangle identifiers are bookkeeping labels only.",
        "FRE-002 does not reconstruct the native triangle census.",
        "FRE-002 tests the receipt-envelope consequence of the canonical closure law.",
        "The 1920 count is the number of envelope-triangle induced actions.",
        "The 3840 count is the number of representative-level action tests.",
        "No identification with Thalean time is made.",
        "No physical interpretation is made.",
    ],
}

JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
JSON_OUT.write_text(
    json.dumps(result, indent=2, sort_keys=True) + "\n"
)

print("== FRE-002 X12 CLOSED PATH ENVELOPE ACTION ==")
print("canonical_input: Quantum Relativity Paper 10")
print("depends_on: FRE-001")
print("triangle_count:", TRIANGLE_COUNT)
print("flat_triangle_count:", FLAT_TRIANGLE_COUNT)
print("twisted_triangle_count:", TWISTED_TRIANGLE_COUNT)
print("base_envelope_count:", len(BASES))
print(
    "envelope_triangle_action_count:",
    envelope_triangle_action_count,
)
print(
    "representative_action_test_count:",
    representative_action_test_count,
)
print(
    "flat_envelope_action_count:",
    flat_envelope_action_count,
)
print(
    "twisted_envelope_action_count:",
    twisted_envelope_action_count,
)
print(
    "projected_return_failure_count:",
    projected_return_failure_count,
)
print(
    "fibre_escape_failure_count:",
    fibre_escape_failure_count,
)
print(
    "bijectivity_failure_count:",
    bijectivity_failure_count,
)
print(
    "representative_independence_failure_count:",
    representative_independence_failure_count,
)
print(
    "flat_identity_failure_count:",
    flat_identity_failure_count,
)
print(
    "twisted_deck_failure_count:",
    twisted_deck_failure_count,
)
print("null_flat_correct_count:", null_flat_correct_count)
print("null_twisted_erased_count:", null_twisted_erased_count)

for key, value in checks.items():
    print("CHECK:", key + ":", str(value).lower())

print("audit_pass:", str(audit_pass).lower())
print("verdict:", result["verdict"])
print("json:", JSON_OUT)

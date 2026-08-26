#!/usr/bin/env python3

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_OUT = (
    ROOT
    / "artifacts/json"
    / "fre_004_x12_binary_receipt_resolution_obstruction.v1.json"
)

# ============================================================
# INPUT BOUNDARY
# ============================================================
#
# Paper 10 canon:
#   canonical X12 orientation cover and binary deck receipt D.
#
# FRE-001:
#   each fibre E_x is a C2-torsor.
#
# FRE-002:
#   a nontrivial visibly closed binary receipt acts as D.
#
# FRE-003:
#   receipt actions compose as C2:
#
#       D o D = 1.
#
# FRE-004 does NOT introduce a finer receipt object.
# FRE-004 asks only what accumulated multiplicity can be
# reconstructed from the binary envelope action itself.
#
# Let d denote a symbolic occurrence of the certified
# nontrivial receipt action. Then:
#
#       d^n acts as D^n.
#
# The question is whether n can be reconstructed from D^n.
# ============================================================

X12 = tuple(range(12))
F2 = (0, 1)

# Finite audit window.
#
# The theorem itself is algebraic and unbounded:
# D^n depends only on n mod 2.
#
# We nevertheless enumerate a substantial finite window as a
# consistency witness and derive the general law separately.
MAX_MULTIPLICITY = 64


def deck(state):
    x, e = state
    return (x, e ^ 1)


def act_bit(bit, state):
    if bit == 0:
        return state
    if bit == 1:
        return deck(state)
    raise ValueError("binary action bit must lie in F2")


def repeated_nontrivial_action(n, state):
    current = state
    for _ in range(n):
        current = deck(current)
    return current


# ------------------------------------------------------------
# MULTIPLICITY -> ENVELOPE ACTION
# ------------------------------------------------------------

rows = []

parity_law_failure_count = 0
base_escape_failure_count = 0
representative_independence_failure_count = 0

for n in range(MAX_MULTIPLICITY + 1):
    expected_bit = n % 2

    for x in X12:
        fibre = ((x, 0), (x, 1))
        inferred_bits = []

        for start in fibre:
            repeated_end = repeated_nontrivial_action(n, start)
            parity_end = act_bit(expected_bit, start)

            if repeated_end != parity_end:
                parity_law_failure_count += 1

            if repeated_end[0] != x:
                base_escape_failure_count += 1

            if repeated_end == start:
                inferred = 0
            elif repeated_end == deck(start):
                inferred = 1
            else:
                inferred = None

            inferred_bits.append(inferred)

            rows.append(
                {
                    "multiplicity": n,
                    "expected_parity": expected_bit,
                    "base": x,
                    "start": list(start),
                    "end": list(repeated_end),
                    "inferred_action": inferred,
                }
            )

        if (
            None in inferred_bits
            or len(set(inferred_bits)) != 1
            or inferred_bits[0] != expected_bit
        ):
            representative_independence_failure_count += 1

# ------------------------------------------------------------
# ACTION SIGNATURES BY MULTIPLICITY
# ------------------------------------------------------------

action_signature_by_n = {}

reference_base = 0
reference_fibre = (
    (reference_base, 0),
    (reference_base, 1),
)

for n in range(MAX_MULTIPLICITY + 1):
    signature = tuple(
        repeated_nontrivial_action(n, start)
        for start in reference_fibre
    )
    action_signature_by_n[n] = signature

distinct_action_signatures = set(
    action_signature_by_n.values()
)

distinct_action_signature_count = len(
    distinct_action_signatures
)

# ------------------------------------------------------------
# COLLISION CENSUS
#
# Find distinct multiplicities that the envelope cannot
# distinguish.
# ------------------------------------------------------------

collision_pairs = []

same_parity_collision_failure_count = 0
opposite_parity_collision_count = 0

for n in range(MAX_MULTIPLICITY + 1):
    for m in range(n + 1, MAX_MULTIPLICITY + 1):
        same_action = (
            action_signature_by_n[n]
            == action_signature_by_n[m]
        )

        same_parity = (n % 2) == (m % 2)

        if same_action:
            collision_pairs.append((n, m))

            if not same_parity:
                opposite_parity_collision_count += 1

        if same_action != same_parity:
            same_parity_collision_failure_count += 1

# ------------------------------------------------------------
# INJECTIVITY TEST
#
# The map
#
#       n -> D^n
#
# cannot be injective once at least n=0 and n=2 are present.
# ------------------------------------------------------------

multiplicity_count = MAX_MULTIPLICITY + 1

map_is_injective_on_window = (
    distinct_action_signature_count == multiplicity_count
)

zero_two_collision = (
    action_signature_by_n[0]
    == action_signature_by_n[2]
)

one_three_collision = (
    action_signature_by_n[1]
    == action_signature_by_n[3]
)

zero_one_distinguished = (
    action_signature_by_n[0]
    != action_signature_by_n[1]
)

# ------------------------------------------------------------
# FIBRE EQUIVALENCE CLASSES
#
# Partition multiplicities by the action visible to the
# receipt envelope.
# ------------------------------------------------------------

even_class = [
    n
    for n in range(MAX_MULTIPLICITY + 1)
    if action_signature_by_n[n]
    == action_signature_by_n[0]
]

odd_class = [
    n
    for n in range(MAX_MULTIPLICITY + 1)
    if action_signature_by_n[n]
    == action_signature_by_n[1]
]

equivalence_class_count = 2

equivalence_classes_match_parity = (
    even_class
    == [
        n
        for n in range(MAX_MULTIPLICITY + 1)
        if n % 2 == 0
    ]
    and
    odd_class
    == [
        n
        for n in range(MAX_MULTIPLICITY + 1)
        if n % 2 == 1
    ]
)

# ------------------------------------------------------------
# GENERAL ALGEBRAIC LAW
#
# Since FRE-003 established D^2 = 1,
#
#       D^(2k)   = 1
#       D^(2k+1) = D
#
# for all k >= 0.
#
# This is not inferred from the finite scan. It follows from
# the certified order-two composition law. The scan is only
# a finite consistency witness.
# ------------------------------------------------------------

general_even_law = "D^(2k) = 1 for all k >= 0"
general_odd_law = "D^(2k+1) = D for all k >= 0"

general_factorization = (
    "N -> N/2N ~= C2 -> Aut(E_x)"
)

# ------------------------------------------------------------
# ABLATION / CONTRAST
#
# Compare the binary envelope with a hypothetical perfect
# multiplicity recorder n -> n.
#
# This is NOT asserted to exist in the mechanics. It is used
# only as a mathematical contrast demonstrating what
# injectivity would require.
# ------------------------------------------------------------

perfect_recorder_signature_count = multiplicity_count

binary_information_deficit_on_window = (
    perfect_recorder_signature_count
    - distinct_action_signature_count
)

# ------------------------------------------------------------
# CHECKS
# ------------------------------------------------------------

checks = {
    "finite_window_contains_0_through_64":
        multiplicity_count == 65,

    "all_12_envelopes_tested":
        len(X12) == 12,

    "all_repeated_actions_match_parity_law":
        parity_law_failure_count == 0,

    "repeated_actions_never_escape_base_envelope":
        base_escape_failure_count == 0,

    "multiplicity_action_is_representative_independent":
        representative_independence_failure_count == 0,

    "exactly_two_action_signatures_are_visible":
        distinct_action_signature_count == 2,

    "visible_equivalence_classes_match_parity":
        equivalence_classes_match_parity,

    "all_action_collisions_are_same_parity":
        (
            same_parity_collision_failure_count == 0
            and opposite_parity_collision_count == 0
        ),

    "multiplicity_map_is_not_injective":
        not map_is_injective_on_window,

    "zero_and_two_are_indistinguishable":
        zero_two_collision,

    "one_and_three_are_indistinguishable":
        one_three_collision,

    "zero_and_one_remain_distinguishable":
        zero_one_distinguished,

    "binary_envelope_has_resolution_deficit":
        binary_information_deficit_on_window > 0,
}

audit_pass = all(checks.values())

result = {
    "artifact_id":
        "fre_004_x12_binary_receipt_resolution_obstruction",

    "version": 1,

    "status":
        "paper13_theorem_candidate",

    "canonical_input":
        "Quantum Relativity Paper 10",

    "depends_on_paper13": [
        "fre_001_x12_receipt_envelope_torsor",
        "fre_002_x12_closed_path_envelope_action",
        "fre_003_x12_receipt_composition_law",
    ],

    "question": (
        "Can the binary X12 receipt-envelope action reconstruct "
        "the accumulated multiplicity of nontrivial receipt "
        "actions?"
    ),

    "answer": (
        "No. The action factors accumulated multiplicity "
        "through parity."
    ),

    "counts": {
        "max_multiplicity_tested":
            MAX_MULTIPLICITY,

        "multiplicity_count":
            multiplicity_count,

        "envelope_count":
            len(X12),

        "representative_action_test_count":
            len(rows),

        "parity_law_failure_count":
            parity_law_failure_count,

        "base_escape_failure_count":
            base_escape_failure_count,

        "representative_independence_failure_count":
            representative_independence_failure_count,

        "distinct_action_signature_count":
            distinct_action_signature_count,

        "equivalence_class_count":
            equivalence_class_count,

        "collision_pair_count":
            len(collision_pairs),

        "opposite_parity_collision_count":
            opposite_parity_collision_count,

        "same_parity_collision_failure_count":
            same_parity_collision_failure_count,

        "perfect_recorder_signature_count":
            perfect_recorder_signature_count,

        "binary_information_deficit_on_window":
            binary_information_deficit_on_window,
    },

    "witnesses": {
        "zero_two_collision":
            zero_two_collision,

        "one_three_collision":
            one_three_collision,

        "zero_one_distinguished":
            zero_one_distinguished,

        "even_class":
            even_class,

        "odd_class":
            odd_class,
    },

    "general_law": {
        "even":
            general_even_law,

        "odd":
            general_odd_law,

        "factorization":
            general_factorization,
    },

    "checks":
        checks,

    "audit_pass":
        audit_pass,

    "verdict": (
        "x12_binary_envelope_retains_parity_not_receipt_multiplicity"
        if audit_pass
        else
        "x12_binary_receipt_resolution_obstruction_failed"
    ),

    "theorem_candidate": (
        "The X12 binary receipt-envelope representation factors "
        "accumulated copies of the nontrivial receipt through "
        "parity. Hence histories containing multiplicities n "
        "and m induce the same envelope action exactly when "
        "n congruent to m modulo 2. The binary envelope "
        "therefore does not reconstruct accumulated receipt "
        "multiplicity."
    ),

    "boundary": [
        "The symbolic multiplicity n counts repeated copies of the certified nontrivial binary receipt action.",
        "No claim is made that this multiplicity is itself an intrinsic Paper 10 history observable.",
        "No finer receipt envelope is constructed.",
        "No integer-valued receipt is inferred.",
        "No identification with Thalean time is made.",
        "No map from Thalean time to C2 is asserted.",
        "The finite scan through n=64 is a consistency witness; the unbounded parity law follows algebraically from D^2=1.",
        "No physical interpretation is made.",
    ],
}

JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
JSON_OUT.write_text(
    json.dumps(result, indent=2, sort_keys=True) + "\n"
)

print(
    "== FRE-004 X12 BINARY RECEIPT RESOLUTION OBSTRUCTION =="
)
print("canonical_input: Quantum Relativity Paper 10")
print("depends_on: FRE-001 FRE-002 FRE-003")
print("max_multiplicity_tested:", MAX_MULTIPLICITY)
print("multiplicity_count:", multiplicity_count)
print("envelope_count:", len(X12))
print(
    "representative_action_test_count:",
    len(rows),
)
print(
    "parity_law_failure_count:",
    parity_law_failure_count,
)
print(
    "base_escape_failure_count:",
    base_escape_failure_count,
)
print(
    "representative_independence_failure_count:",
    representative_independence_failure_count,
)
print(
    "distinct_action_signature_count:",
    distinct_action_signature_count,
)
print(
    "equivalence_class_count:",
    equivalence_class_count,
)
print(
    "collision_pair_count:",
    len(collision_pairs),
)
print(
    "opposite_parity_collision_count:",
    opposite_parity_collision_count,
)
print(
    "same_parity_collision_failure_count:",
    same_parity_collision_failure_count,
)
print(
    "map_is_injective_on_window:",
    str(map_is_injective_on_window).lower(),
)
print(
    "zero_two_collision:",
    str(zero_two_collision).lower(),
)
print(
    "one_three_collision:",
    str(one_three_collision).lower(),
)
print(
    "zero_one_distinguished:",
    str(zero_one_distinguished).lower(),
)
print(
    "binary_information_deficit_on_window:",
    binary_information_deficit_on_window,
)

print("-- GENERAL LAW --")
print(general_even_law)
print(general_odd_law)
print("factorization:", general_factorization)

for key, value in checks.items():
    print("CHECK:", key + ":", str(value).lower())

print("audit_pass:", str(audit_pass).lower())
print("verdict:", result["verdict"])
print("json:", JSON_OUT)

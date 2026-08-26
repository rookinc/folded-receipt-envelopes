#!/usr/bin/env python3

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_OUT = (
    ROOT
    / "artifacts/json"
    / "fre_003_x12_receipt_composition_law.v1.json"
)

# ============================================================
# INPUT BOUNDARY
# ============================================================
#
# Paper 10 canon supplies the X12 orientation double cover and
# binary deck receipt.
#
# FRE-001 establishes that each fibre E_x is intrinsically a
# C2-torsor.
#
# FRE-002 establishes that a visibly closed native triangle
# induces the intrinsic envelope automorphism
#
#     R_x(partial tau) = D^omega(tau).
#
# FRE-003 asks a new structural question:
#
# Do closed-path receipt actions compose exactly as
# automorphisms of the envelope?
#
# We test the complete binary receipt algebra over every X12
# envelope and every starting representative.
# ============================================================

X12 = tuple(range(12))
F2 = (0, 1)


def deck(state):
    x, e = state
    return (x, e ^ 1)


def act(receipt, state):
    if receipt == 0:
        return state
    if receipt == 1:
        return deck(state)
    raise ValueError("receipt must lie in F2")


# ------------------------------------------------------------
# COMPLETE RECEIPT COMPOSITION TABLE
# ------------------------------------------------------------

composition_rows = []

composition_failure_count = 0
base_escape_failure_count = 0
representative_independence_failure_count = 0

for x in X12:
    fibre = ((x, 0), (x, 1))

    for a in F2:
        for b in F2:
            expected = (a + b) % 2
            inferred_by_representative = []

            for start in fibre:
                after_a = act(a, start)
                after_ba = act(b, after_a)
                direct = act(expected, start)

                if after_ba[0] != x:
                    base_escape_failure_count += 1

                if after_ba != direct:
                    composition_failure_count += 1

                if after_ba == start:
                    inferred = 0
                elif after_ba == deck(start):
                    inferred = 1
                else:
                    inferred = None

                inferred_by_representative.append(inferred)

                composition_rows.append(
                    {
                        "base": x,
                        "receipt_a": a,
                        "receipt_b": b,
                        "expected_composite_receipt": expected,
                        "start": list(start),
                        "after_a": list(after_a),
                        "after_b_after_a": list(after_ba),
                        "direct_expected": list(direct),
                        "inferred_composite_receipt": inferred,
                    }
                )

            if (
                None in inferred_by_representative
                or len(set(inferred_by_representative)) != 1
                or inferred_by_representative[0] != expected
            ):
                representative_independence_failure_count += 1

# ------------------------------------------------------------
# ABSTRACT COMPOSITION TABLE
# ------------------------------------------------------------

abstract_table = []

for a in F2:
    for b in F2:
        abstract_table.append(
            {
                "first_receipt": a,
                "second_receipt": b,
                "composite_receipt": (a + b) % 2,
            }
        )

expected_table = [
    {
        "first_receipt": 0,
        "second_receipt": 0,
        "composite_receipt": 0,
    },
    {
        "first_receipt": 0,
        "second_receipt": 1,
        "composite_receipt": 1,
    },
    {
        "first_receipt": 1,
        "second_receipt": 0,
        "composite_receipt": 1,
    },
    {
        "first_receipt": 1,
        "second_receipt": 1,
        "composite_receipt": 0,
    },
]

table_failure_count = (
    0 if abstract_table == expected_table else 1
)

# ------------------------------------------------------------
# IDENTITY, INVERSE, ASSOCIATIVITY
# ------------------------------------------------------------

identity_failure_count = 0
inverse_failure_count = 0
associativity_failure_count = 0

for x in X12:
    fibre = ((x, 0), (x, 1))

    for a in F2:
        for start in fibre:
            if act(0, act(a, start)) != act(a, start):
                identity_failure_count += 1

            if act(a, act(0, start)) != act(a, start):
                identity_failure_count += 1

            # In C2 each receipt is its own inverse.
            if act(a, act(a, start)) != start:
                inverse_failure_count += 1

    for a in F2:
        for b in F2:
            for c in F2:
                for start in fibre:
                    left = act(
                        c,
                        act(
                            b,
                            act(a, start),
                        ),
                    )

                    ab = (a + b) % 2
                    abc = (ab + c) % 2
                    right = act(abc, start)

                    if left != right:
                        associativity_failure_count += 1

# ------------------------------------------------------------
# HOMOMORPHISM TEST
#
# rho_x : F2 -> Aut(E_x)
#
# rho_x(a+b) = rho_x(b) o rho_x(a)
#
# Since C2 is abelian, order does not affect the final receipt,
# but we retain path-composition order explicitly.
# ------------------------------------------------------------

homomorphism_failure_count = 0

for x in X12:
    fibre = ((x, 0), (x, 1))

    for a in F2:
        for b in F2:
            composite = (a + b) % 2

            for start in fibre:
                lhs = act(composite, start)
                rhs = act(b, act(a, start))

                if lhs != rhs:
                    homomorphism_failure_count += 1

# ------------------------------------------------------------
# CANCELLATION / RESOLUTION OBSERVATION
#
# The nontrivial receipt composes with itself to identity:
#
#     D o D = 1.
#
# This means the binary envelope action can forget that two
# nontrivial receipt-bearing histories occurred.
#
# FRE-003 records this algebraic fact but does NOT infer a
# higher history object from it.
# ------------------------------------------------------------

double_nontrivial_returns_identity = True

for x in X12:
    for start in ((x, 0), (x, 1)):
        if act(1, act(1, start)) != start:
            double_nontrivial_returns_identity = False

# ------------------------------------------------------------
# NULL TEST
#
# Collapse both receipt classes to the identity action.
#
# Composition remains formally associative, but the map from
# receipt classes to envelope automorphisms is no longer
# injective. The nontrivial receipt has been erased.
# ------------------------------------------------------------


def null_act(receipt, state):
    if receipt not in F2:
        raise ValueError("receipt must lie in F2")
    return state


null_distinct_action_count = 0

for x in X12:
    fibre = ((x, 0), (x, 1))

    action_images = []

    for receipt in F2:
        image = tuple(
            null_act(receipt, state)
            for state in fibre
        )
        action_images.append(image)

    null_distinct_action_count += len(set(action_images))

# There is one distinct null action per base, rather than two.
null_action_class_count_per_envelope = (
    null_distinct_action_count // len(X12)
)

# ------------------------------------------------------------
# CHECKS
# ------------------------------------------------------------

checks = {
    "all_12_envelopes_tested":
        len(X12) == 12,

    "complete_binary_composition_table_tested":
        len(composition_rows) == 12 * 4 * 2,

    "composition_table_is_C2":
        table_failure_count == 0,

    "composition_has_zero_failures":
        composition_failure_count == 0,

    "composition_never_escapes_base_envelope":
        base_escape_failure_count == 0,

    "composite_receipt_is_representative_independent":
        representative_independence_failure_count == 0,

    "identity_law_holds":
        identity_failure_count == 0,

    "inverse_law_holds":
        inverse_failure_count == 0,

    "associativity_holds":
        associativity_failure_count == 0,

    "receipt_action_is_homomorphic":
        homomorphism_failure_count == 0,

    "two_nontrivial_receipts_cancel_binary_action":
        double_nontrivial_returns_identity,

    "identity_null_collapses_two_action_classes_to_one":
        null_action_class_count_per_envelope == 1,
}

audit_pass = all(checks.values())

result = {
    "artifact_id":
        "fre_003_x12_receipt_composition_law",

    "version": 1,

    "status":
        "paper13_theorem_candidate",

    "canonical_input":
        "Quantum Relativity Paper 10",

    "depends_on_paper13": [
        "fre_001_x12_receipt_envelope_torsor",
        "fre_002_x12_closed_path_envelope_action",
    ],

    "new_paper13_claim": (
        "The binary closed-path receipt acts compositionally on "
        "each X12 receipt envelope. The assignment from binary "
        "receipt class to torsor automorphism is a faithful C2 "
        "action, with composition corresponding exactly to "
        "addition modulo two."
    ),

    "composition_table": abstract_table,

    "counts": {
        "envelope_count":
            len(X12),

        "composition_test_row_count":
            len(composition_rows),

        "composition_failure_count":
            composition_failure_count,

        "base_escape_failure_count":
            base_escape_failure_count,

        "representative_independence_failure_count":
            representative_independence_failure_count,

        "identity_failure_count":
            identity_failure_count,

        "inverse_failure_count":
            inverse_failure_count,

        "associativity_failure_count":
            associativity_failure_count,

        "homomorphism_failure_count":
            homomorphism_failure_count,

        "null_action_class_count_per_envelope":
            null_action_class_count_per_envelope,
    },

    "double_nontrivial_returns_identity":
        double_nontrivial_returns_identity,

    "checks":
        checks,

    "audit_pass":
        audit_pass,

    "verdict": (
        "x12_folded_receipts_form_compositional_C2_envelope_action"
        if audit_pass
        else
        "x12_receipt_composition_law_failed"
    ),

    "theorem_candidate": (
        "For each X12 receipt envelope E_x, the binary receipt "
        "assignment rho_x : C2 -> Aut(E_x) is a faithful group "
        "action. For composable closed receipt-bearing paths, "
        "rho_x(a+b) = rho_x(b) o rho_x(a). In particular, two "
        "nontrivial binary receipts compose to the identity "
        "envelope action."
    ),

    "boundary": [
        "Paper 10 supplies the canonical binary deck receipt.",
        "FRE-001 supplies the C2-torsor interpretation.",
        "FRE-002 supplies the closed-path envelope-action interpretation.",
        "FRE-003 proves the receipt-action composition law.",
        "Binary cancellation does not imply equality of complete histories.",
        "No higher receipt-resolution object is inferred here.",
        "No identification with Delta, K, r1, or Thalean time is made.",
        "No physical interpretation is made.",
    ],
}

JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
JSON_OUT.write_text(
    json.dumps(result, indent=2, sort_keys=True) + "\n"
)

print("== FRE-003 X12 RECEIPT COMPOSITION LAW ==")
print("canonical_input: Quantum Relativity Paper 10")
print("depends_on: FRE-001 FRE-002")
print("envelope_count:", len(X12))
print(
    "composition_test_row_count:",
    len(composition_rows),
)
print(
    "composition_failure_count:",
    composition_failure_count,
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
    "identity_failure_count:",
    identity_failure_count,
)
print(
    "inverse_failure_count:",
    inverse_failure_count,
)
print(
    "associativity_failure_count:",
    associativity_failure_count,
)
print(
    "homomorphism_failure_count:",
    homomorphism_failure_count,
)
print(
    "double_nontrivial_returns_identity:",
    str(double_nontrivial_returns_identity).lower(),
)
print(
    "null_action_class_count_per_envelope:",
    null_action_class_count_per_envelope,
)

print("-- COMPOSITION TABLE --")
for row in abstract_table:
    print(
        row["first_receipt"],
        "+",
        row["second_receipt"],
        "->",
        row["composite_receipt"],
    )

for key, value in checks.items():
    print("CHECK:", key + ":", str(value).lower())

print("audit_pass:", str(audit_pass).lower())
print("verdict:", result["verdict"])
print("json:", JSON_OUT)

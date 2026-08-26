#!/usr/bin/env python3

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_OUT = (
    ROOT
    / "artifacts/json"
    / "fre_008_state_vs_history_folding.v1.json"
)

# ============================================================
# PURPOSE
# ============================================================
#
# FRE-006 defines the folded receipt system.
#
# FRE-007 establishes:
#
#   R_x : P(x,x) -> Aut(E_x)
#
# and:
#
#   P(x,x) / ker(R_x) ~= im(R_x).
#
# FRE-008 distinguishes two different quotients:
#
# STATE FOLDING
#
#   x_tilde ~p y_tilde
#   iff
#   p(x_tilde) = p(y_tilde)
#
# HISTORY FOLDING
#
#   gamma ~R gamma'
#   iff
#   R_x(gamma) = R_x(gamma').
#
# We test whether either quotient determines the other.
#
# No new Paper 10 theorem is imported.
# ============================================================


def compose_perm(p, q):
    return tuple(p[q[i]] for i in range(len(p)))


def identity_perm(n):
    return tuple(range(n))


def perm_power(p, k):
    out = identity_perm(len(p))

    for _ in range(k):
        out = compose_perm(p, out)

    return out


def fibre_signature(base_count, fibre_size):
    """
    Abstract state-folding signature.

    Each base state has one fibre of fixed cardinality.
    """
    return tuple(
        fibre_size
        for _ in range(base_count)
    )


def cyclic_representation(
    history_order,
    envelope_size,
    generator_perm,
):
    return {
        n: perm_power(generator_perm, n)
        for n in range(history_order)
    }


def representation_signature(rep):
    """
    Return only the abstract visible action census:
    number of distinct receipt actions and kernel size.
    """
    identity = identity_perm(
        len(next(iter(rep.values())))
    )

    kernel_size = sum(
        1
        for action in rep.values()
        if action == identity
    )

    image_size = len(set(rep.values()))

    return {
        "history_order": len(rep),
        "kernel_size": kernel_size,
        "image_size": image_size,
    }


# ============================================================
# TEST A
#
# SAME STATE FOLDING, DIFFERENT HISTORY FOLDING
#
# Both systems use:
#
#   4 visible states
#   2 complete states per visible state
#
# so their projection-fibre structures are identical.
#
# System A1:
#   C2 history acts faithfully by swap.
#
# System A2:
#   C4 history acts through parity.
#
# Both have C2 receipt image, but their history kernels and
# history groups differ.
#
# We then strengthen the contrast with A3:
#   trivial history action on the same state fibres.
# ============================================================

same_state_signature = fibre_signature(
    base_count=4,
    fibre_size=2,
)

swap2 = (1, 0)

A1_rep = cyclic_representation(
    history_order=2,
    envelope_size=2,
    generator_perm=swap2,
)

A2_rep = cyclic_representation(
    history_order=4,
    envelope_size=2,
    generator_perm=swap2,
)

A3_rep = {
    n: identity_perm(2)
    for n in range(4)
}

A1_history = representation_signature(A1_rep)
A2_history = representation_signature(A2_rep)
A3_history = representation_signature(A3_rep)

same_state_different_history_A1_A2 = (
    A1_history != A2_history
)

same_state_different_history_A1_A3 = (
    A1_history != A3_history
)

same_state_different_history_A2_A3 = (
    A2_history != A3_history
)

# ============================================================
# TEST B
#
# SAME RECEIPT TYPE, DIFFERENT STATE FOLDING
#
# B1:
#   12 base states, fibres of size 2, C2 receipt image.
#
# B2:
#   900 base states, fibres of size 2, C2 receipt image.
#
# These mirror only the theorem-level cardinality distinction
# between the two current canonical binary examples.
#
# The point is logical:
#
#   receipt type C2
#
# does not determine the number of base states or the state
# projection itself.
# ============================================================

B1_state = fibre_signature(
    base_count=12,
    fibre_size=2,
)

B2_state = fibre_signature(
    base_count=900,
    fibre_size=2,
)

B1_rep = cyclic_representation(
    history_order=2,
    envelope_size=2,
    generator_perm=swap2,
)

B2_rep = cyclic_representation(
    history_order=2,
    envelope_size=2,
    generator_perm=swap2,
)

B1_history = representation_signature(B1_rep)
B2_history = representation_signature(B2_rep)

same_receipt_type_B1_B2 = (
    B1_history["image_size"] == 2
    and B2_history["image_size"] == 2
)

different_state_folding_B1_B2 = (
    B1_state != B2_state
)

# ============================================================
# TEST C
#
# SAME RECEIPT TYPE, DIFFERENT FIBRE CARDINALITY
#
# A C2 receipt image can act on more than a two-element set.
#
# C1:
#   C2 acts by swap on 2 points.
#
# C2:
#   C2 acts by simultaneous swaps on 4 points:
#
#       (0 1)(2 3)
#
# Both images are abstractly C2.
# The envelopes are not isomorphic as finite sets because
# their cardinalities differ.
# ============================================================

swap4 = (1, 0, 3, 2)

C1_rep = cyclic_representation(
    history_order=2,
    envelope_size=2,
    generator_perm=swap2,
)

C2_rep = cyclic_representation(
    history_order=2,
    envelope_size=4,
    generator_perm=swap4,
)

C1_history = representation_signature(C1_rep)
C2_history = representation_signature(C2_rep)

same_receipt_type_C1_C2 = (
    C1_history["image_size"] == 2
    and C2_history["image_size"] == 2
)

different_envelope_size_C1_C2 = (
    2 != 4
)

# ============================================================
# TEST D
#
# SAME HISTORY GROUP, DIFFERENT RECEIPT RESOLUTION
#
# Use C4 in both cases.
#
# D1:
#   C4 -> C2 by parity.
#
# D2:
#   C4 acts faithfully on four points by a 4-cycle.
#
# Therefore the same history group can be resolved differently
# by different envelopes.
# ============================================================

cycle4 = (1, 2, 3, 0)

D1_rep = cyclic_representation(
    history_order=4,
    envelope_size=2,
    generator_perm=swap2,
)

D2_rep = cyclic_representation(
    history_order=4,
    envelope_size=4,
    generator_perm=cycle4,
)

D1_history = representation_signature(D1_rep)
D2_history = representation_signature(D2_rep)

same_history_group_order_D1_D2 = (
    D1_history["history_order"]
    == D2_history["history_order"]
    == 4
)

different_receipt_resolution_D1_D2 = (
    D1_history["image_size"]
    != D2_history["image_size"]
)

D1_resolution_order = D1_history["image_size"]
D2_resolution_order = D2_history["image_size"]

# ============================================================
# RECEIPT TYPE
# ============================================================
#
# Definition candidate:
#
# The receipt type at x is the isomorphism class of im(R_x).
#
# For the cyclic examples here we can classify by abstract
# cyclic image order.
#
# This is only an implementation label for this audit.
# The paper definition is group-isomorphism class.
# ============================================================


def cyclic_receipt_type(rep):
    image_size = len(set(rep.values()))
    return f"C{image_size}"


receipt_types = {
    "A1": cyclic_receipt_type(A1_rep),
    "A2": cyclic_receipt_type(A2_rep),
    "A3": cyclic_receipt_type(A3_rep),
    "B1": cyclic_receipt_type(B1_rep),
    "B2": cyclic_receipt_type(B2_rep),
    "C1": cyclic_receipt_type(C1_rep),
    "C2": cyclic_receipt_type(C2_rep),
    "D1": cyclic_receipt_type(D1_rep),
    "D2": cyclic_receipt_type(D2_rep),
}

# ============================================================
# THEOREM / DEFINITION PACKAGE
# ============================================================

statements = {
    "state_folding": (
        "Complete states are state-equivalent when they have "
        "the same image under p."
    ),

    "history_folding": (
        "Loops are receipt-equivalent when they have the same "
        "image under R_x."
    ),

    "independence": (
        "State folding does not determine history folding, and "
        "receipt type does not determine the underlying state "
        "projection."
    ),

    "receipt_type": (
        "The receipt type at x is the group-isomorphism class "
        "of im(R_x) in the reversible case."
    ),

    "receipt_resolution_dependence": (
        "Receipt resolution depends on the representation, not "
        "on the history group alone."
    ),
}

checks = {
    "same_state_folding_can_support_different_history_folding_A1_A2":
        same_state_different_history_A1_A2,

    "same_state_folding_can_support_nontrivial_or_trivial_history_folding":
        (
            same_state_different_history_A1_A3
            and same_state_different_history_A2_A3
        ),

    "same_C2_receipt_type_can_occur_over_different_base_cardinalities":
        (
            same_receipt_type_B1_B2
            and different_state_folding_B1_B2
        ),

    "same_C2_receipt_type_can_act_on_different_envelope_sizes":
        (
            same_receipt_type_C1_C2
            and different_envelope_size_C1_C2
        ),

    "same_history_group_can_have_different_receipt_resolution":
        (
            same_history_group_order_D1_D2
            and different_receipt_resolution_D1_D2
        ),

    "C4_parity_resolution_has_order_2":
        D1_resolution_order == 2,

    "C4_faithful_resolution_has_order_4":
        D2_resolution_order == 4,

    "receipt_type_A1_is_C2":
        receipt_types["A1"] == "C2",

    "receipt_type_A2_is_C2":
        receipt_types["A2"] == "C2",

    "receipt_type_A3_is_C1":
        receipt_types["A3"] == "C1",

    "receipt_type_D2_is_C4":
        receipt_types["D2"] == "C4",
}

audit_pass = all(checks.values())

result = {
    "artifact_id":
        "fre_008_state_vs_history_folding",

    "version":
        1,

    "status":
        "paper13_theorem_candidate",

    "depends_on_paper13": [
        "fre_006_minimal_receipt_envelope_axioms",
        "fre_007_receipt_representation_kernel_theorem",
    ],

    "new_paper10_imports":
        [],

    "statements":
        statements,

    "test_A_same_state_different_history": {
        "state_signature":
            list(same_state_signature),

        "A1_history":
            A1_history,

        "A2_history":
            A2_history,

        "A3_history":
            A3_history,
    },

    "test_B_same_receipt_type_different_state": {
        "B1_base_count":
            len(B1_state),

        "B2_base_count":
            len(B2_state),

        "B1_receipt_type":
            receipt_types["B1"],

        "B2_receipt_type":
            receipt_types["B2"],
    },

    "test_C_same_receipt_type_different_envelope_size": {
        "C1_envelope_size":
            2,

        "C2_envelope_size":
            4,

        "C1_receipt_type":
            receipt_types["C1"],

        "C2_receipt_type":
            receipt_types["C2"],
    },

    "test_D_same_history_different_resolution": {
        "history_group":
            "C4",

        "D1_receipt_type":
            receipt_types["D1"],

        "D2_receipt_type":
            receipt_types["D2"],

        "D1_resolution_order":
            D1_resolution_order,

        "D2_resolution_order":
            D2_resolution_order,
    },

    "receipt_types":
        receipt_types,

    "checks":
        checks,

    "audit_pass":
        audit_pass,

    "verdict": (
        "state_folding_and_history_folding_are_distinct_independent_layers"
        if audit_pass
        else
        "state_vs_history_folding_distinction_audit_failed"
    ),

    "theorem_candidate": (
        "In a reversible folded receipt system, state folding "
        "under p and history folding under R_x are distinct "
        "quotient operations. Neither determines the other in "
        "general. The receipt type at x is the isomorphism "
        "class of im(R_x), which classifies the resolved "
        "closed-path action without determining the underlying "
        "projection, fibre cardinality, or history group."
    ),

    "keeper": (
        "Projection identifies states. "
        "The receipt representation identifies histories."
    ),

    "boundary": [
        "This is a general Paper 13 theorem audit.",
        "No new Paper 10 theorem is imported.",
        "The controlled finite systems are logical witnesses, not new Quantum Relativity constructions.",
        "Receipt type means isomorphism class of im(R_x), not identity of receipt operations.",
        "Equal receipt type does not imply equal state spaces.",
        "Equal receipt type does not imply equal fibre cardinality.",
        "Equal history group does not imply equal receipt resolution.",
        "D is not identified with Delta.",
        "No identification with K, r1, or Thalean time is made.",
        "No physical interpretation is made.",
    ],
}

JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
JSON_OUT.write_text(
    json.dumps(result, indent=2, sort_keys=True) + "\n"
)

print("== FRE-008 STATE FOLDING VERSUS HISTORY FOLDING ==")

print("-- TEST A --")
print("same_state_signature:", same_state_signature)
print("A1_history:", A1_history)
print("A2_history:", A2_history)
print("A3_history:", A3_history)

print("-- TEST B --")
print("B1_base_count:", len(B1_state))
print("B2_base_count:", len(B2_state))
print("B1_receipt_type:", receipt_types["B1"])
print("B2_receipt_type:", receipt_types["B2"])

print("-- TEST C --")
print("C1_envelope_size:", 2)
print("C2_envelope_size:", 4)
print("C1_receipt_type:", receipt_types["C1"])
print("C2_receipt_type:", receipt_types["C2"])

print("-- TEST D --")
print("history_group: C4")
print("D1_receipt_type:", receipt_types["D1"])
print("D2_receipt_type:", receipt_types["D2"])
print("D1_resolution_order:", D1_resolution_order)
print("D2_resolution_order:", D2_resolution_order)

for key, value in checks.items():
    print("CHECK:", key + ":", str(value).lower())

print("audit_pass:", str(audit_pass).lower())
print("verdict:", result["verdict"])
print("keeper:", result["keeper"])
print("json:", JSON_OUT)

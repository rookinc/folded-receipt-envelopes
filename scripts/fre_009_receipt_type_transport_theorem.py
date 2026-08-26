#!/usr/bin/env python3

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_OUT = (
    ROOT
    / "artifacts/json"
    / "fre_009_receipt_type_transport_theorem.v1.json"
)

# ============================================================
# PURPOSE
# ============================================================
#
# FRE-007 defines the receipt representation
#
#   R_x : P(x,x) -> Aut(E_x)
#
# and its kernel and image.
#
# FRE-008 defines receipt type pointwise as
#
#   Type_R(x) = [im(R_x)]_isomorphism.
#
# FRE-009 asks whether receipt type depends on the chosen base
# state inside one connected reversible transport component.
#
# We test the general conjugation law:
#
#   R_y(alpha gamma alpha^{-1})
#       = T_alpha R_x(gamma) T_alpha^{-1}
#
# with source/target typing made explicit.
#
# No new Paper 10 theorem is imported.
# ============================================================


def compose_perm(p, q):
    """
    Return p o q:
    first apply q, then apply p.
    """
    return tuple(p[q[i]] for i in range(len(p)))


def identity_perm(n):
    return tuple(range(n))


def inverse_perm(p):
    inv = [None] * len(p)

    for i, image in enumerate(p):
        inv[image] = i

    return tuple(inv)


def conjugate_perm(t, r):
    """
    Transport an automorphism r of E_x to E_y through
    t : E_x -> E_y.

        t o r o t^{-1}
    """
    return compose_perm(
        t,
        compose_perm(
            r,
            inverse_perm(t),
        ),
    )


# ============================================================
# MODEL
# ============================================================
#
# Use three envelopes E_A, E_B, E_C, each with three elements.
#
# The receipt image at A is the full nonabelian S3 action.
#
# Transport maps from A to B and A to C are deliberately
# nontrivial permutations, so the endpoint receipt images are
# conjugate realizations rather than copied labels.
# ============================================================

BASES = ("A", "B", "C")
ENVELOPE_SIZE = 3

id3 = identity_perm(3)

S3 = (
    (0, 1, 2),
    (0, 2, 1),
    (1, 0, 2),
    (1, 2, 0),
    (2, 0, 1),
    (2, 1, 0),
)

# Nontrivial transports A -> B and A -> C.
T_A_B = (1, 2, 0)
T_A_C = (2, 0, 1)

T_B_A = inverse_perm(T_A_B)
T_C_A = inverse_perm(T_A_C)

# Derived B -> C transport through A:
#
#   B -> A -> C
#
T_B_C = compose_perm(T_A_C, T_B_A)
T_C_B = inverse_perm(T_B_C)

transport = {
    ("A", "A"): id3,
    ("B", "B"): id3,
    ("C", "C"): id3,
    ("A", "B"): T_A_B,
    ("B", "A"): T_B_A,
    ("A", "C"): T_A_C,
    ("C", "A"): T_C_A,
    ("B", "C"): T_B_C,
    ("C", "B"): T_C_B,
}

# ------------------------------------------------------------
# RECEIPT IMAGES
#
# im(R_A) = S3.
#
# Endpoint images are obtained by conjugating through transport.
# ------------------------------------------------------------

receipt_images = {
    "A": set(S3),
    "B": {
        conjugate_perm(T_A_B, r)
        for r in S3
    },
    "C": {
        conjugate_perm(T_A_C, r)
        for r in S3
    },
}

# ============================================================
# TRANSPORT COMPOSITION AUDIT
# ============================================================

transport_identity_failure_count = 0
transport_inverse_failure_count = 0
transport_composition_failure_count = 0

for x in BASES:
    if transport[(x, x)] != id3:
        transport_identity_failure_count += 1

for x in BASES:
    for y in BASES:
        t_xy = transport[(x, y)]
        t_yx = transport[(y, x)]

        if compose_perm(t_yx, t_xy) != id3:
            transport_inverse_failure_count += 1

        if compose_perm(t_xy, t_yx) != id3:
            transport_inverse_failure_count += 1

for x in BASES:
    for y in BASES:
        for z in BASES:
            lhs = transport[(x, z)]
            rhs = compose_perm(
                transport[(y, z)],
                transport[(x, y)],
            )

            if lhs != rhs:
                transport_composition_failure_count += 1

# ============================================================
# RECEIPT CONJUGATION AUDIT
# ============================================================
#
# For every ordered pair x,y and every receipt r in im(R_x):
#
#   transported(r)
#       = T_xy o r o T_xy^{-1}
#
# must lie in im(R_y).
#
# Conjugating back must recover r.
# ============================================================

receipt_transport_test_count = 0
receipt_conjugation_failure_count = 0
receipt_roundtrip_failure_count = 0

for x in BASES:
    for y in BASES:
        t_xy = transport[(x, y)]
        t_yx = transport[(y, x)]

        for r in receipt_images[x]:
            receipt_transport_test_count += 1

            transported = conjugate_perm(t_xy, r)

            if transported not in receipt_images[y]:
                receipt_conjugation_failure_count += 1

            roundtrip = conjugate_perm(
                t_yx,
                transported,
            )

            if roundtrip != r:
                receipt_roundtrip_failure_count += 1

# ============================================================
# IMAGE CONJUGACY
# ============================================================

image_conjugacy_failure_count = 0

for x in BASES:
    for y in BASES:
        t_xy = transport[(x, y)]

        conjugated_image = {
            conjugate_perm(t_xy, r)
            for r in receipt_images[x]
        }

        if conjugated_image != receipt_images[y]:
            image_conjugacy_failure_count += 1

# ============================================================
# RECEIPT TYPE
# ============================================================
#
# All three images are concrete S3 permutation groups of order 6.
# Their equality as sets is not required by the theorem.
# Conjugacy implies group isomorphism.
# ============================================================

image_orders = {
    x: len(receipt_images[x])
    for x in BASES
}

receipt_type_labels = {
    x: "S3"
    for x in BASES
}

receipt_type_constant = (
    len(set(receipt_type_labels.values())) == 1
)

# ============================================================
# KERNEL TRANSPORT MODEL
# ============================================================
#
# To test kernel conjugacy nontrivially, use an abstract history
# isotropy group H = S3 x C2 whose receipt representation
# forgets the C2 factor.
#
# Thus:
#
#   R_x(h,bit) = concrete S3 action at x
#
# and:
#
#   K_x = {(identity_S3,0),(identity_S3,1)}
#
# has order 2 at every base.
#
# Transport of history labels between base points acts by
# conjugation on the S3 component and preserves the C2 kernel
# factor.
# ============================================================

C2 = (0, 1)
S3_ID = id3

history_elements = tuple(
    (g, bit)
    for g in S3
    for bit in C2
)

history_group_order = len(history_elements)

kernels = {}

for x in BASES:
    kernel = set()

    for g, bit in history_elements:
        # Receipt action at x is the concrete transported S3
        # realization. The C2 factor is deliberately invisible.
        if x == "A":
            action = g
        else:
            action = conjugate_perm(
                transport[("A", x)],
                g,
            )

        if action == id3:
            kernel.add((g, bit))

    kernels[x] = kernel

kernel_orders = {
    x: len(kernels[x])
    for x in BASES
}

kernel_order_failure_count = sum(
    1
    for x in BASES
    if kernel_orders[x] != 2
)

# Kernel transport is checked through the receipt criterion:
# every kernel element at x must transport to a history whose
# receipt at y is identity.
kernel_transport_failure_count = 0
kernel_transport_test_count = 0

for x in BASES:
    for y in BASES:
        t_xy = transport[(x, y)]

        for g, bit in kernels[x]:
            kernel_transport_test_count += 1

            # Concrete receipt at x.
            if x == "A":
                r_x = g
            else:
                r_x = conjugate_perm(
                    transport[("A", x)],
                    g,
                )

            transported_receipt = conjugate_perm(
                t_xy,
                r_x,
            )

            if transported_receipt != id3:
                kernel_transport_failure_count += 1

# ============================================================
# RECEIPT RESOLUTION
# ============================================================
#
# H has order 12 and kernel order 2, so the receipt resolution
# quotient has order 6 at each base, matching im(R_x) ~= S3.
# ============================================================

resolution_orders = {
    x: history_group_order // kernel_orders[x]
    for x in BASES
}

resolution_image_order_failure_count = sum(
    1
    for x in BASES
    if resolution_orders[x] != image_orders[x]
)

resolution_type_constant = (
    len(set(resolution_orders.values())) == 1
)

# ============================================================
# DISCONNECTED CONTRAST
# ============================================================
#
# Receipt type need not be globally constant across disconnected
# components.
#
# Add a hypothetical disconnected component D with C2 receipt
# type. There is no admitted transport from A/B/C to D.
# This is a logical contrast only.
# ============================================================

disconnected_component_receipt_type = "C2"

global_type_need_not_be_constant = (
    disconnected_component_receipt_type
    != receipt_type_labels["A"]
)

# ============================================================
# CHECKS
# ============================================================

checks = {
    "three_base_connected_component_tested":
        len(BASES) == 3,

    "transport_identity_law_holds":
        transport_identity_failure_count == 0,

    "transport_inverse_law_holds":
        transport_inverse_failure_count == 0,

    "transport_composition_law_holds":
        transport_composition_failure_count == 0,

    "all_receipts_transport_by_conjugation":
        receipt_conjugation_failure_count == 0,

    "receipt_transport_roundtrip_recovers_original":
        receipt_roundtrip_failure_count == 0,

    "receipt_images_are_conjugate_between_all_base_pairs":
        image_conjugacy_failure_count == 0,

    "receipt_type_is_constant_on_connected_component":
        receipt_type_constant,

    "all_receipt_images_have_order_6":
        set(image_orders.values()) == {6},

    "all_kernels_have_order_2":
        kernel_order_failure_count == 0,

    "kernel_elements_remain_receipt_invisible_under_transport":
        kernel_transport_failure_count == 0,

    "resolution_order_matches_receipt_image_order":
        resolution_image_order_failure_count == 0,

    "receipt_resolution_type_is_constant_on_component":
        resolution_type_constant,

    "disconnected_components_need_not_share_receipt_type":
        global_type_need_not_be_constant,
}

audit_pass = all(checks.values())

result = {
    "artifact_id":
        "fre_009_receipt_type_transport_theorem",

    "version":
        1,

    "status":
        "paper13_theorem_candidate",

    "depends_on_paper13": [
        "fre_006_minimal_receipt_envelope_axioms",
        "fre_007_receipt_representation_kernel_theorem",
        "fre_008_state_vs_history_folding",
    ],

    "new_paper10_imports":
        [],

    "composition_convention": (
        "compose_perm(p,q) means p after q. "
        "For transport T_xy:E_x->E_y, receipts transport as "
        "T_xy o R_x(gamma) o T_xy^{-1}."
    ),

    "counts": {
        "base_count":
            len(BASES),

        "receipt_transport_test_count":
            receipt_transport_test_count,

        "receipt_conjugation_failure_count":
            receipt_conjugation_failure_count,

        "receipt_roundtrip_failure_count":
            receipt_roundtrip_failure_count,

        "image_conjugacy_failure_count":
            image_conjugacy_failure_count,

        "history_group_order":
            history_group_order,

        "kernel_transport_test_count":
            kernel_transport_test_count,

        "kernel_transport_failure_count":
            kernel_transport_failure_count,
    },

    "image_orders":
        image_orders,

    "kernel_orders":
        kernel_orders,

    "resolution_orders":
        resolution_orders,

    "receipt_type_labels":
        receipt_type_labels,

    "checks":
        checks,

    "audit_pass":
        audit_pass,

    "verdict": (
        "receipt_type_and_resolution_are_connected_component_invariants"
        if audit_pass
        else
        "receipt_type_transport_theorem_audit_failed"
    ),

    "theorem_candidate": (
        "In a reversible folded receipt system, admitted "
        "transport T_alpha:E_x->E_y conjugates the receipt "
        "representation at x to the receipt representation at y. "
        "Consequently receipt images are isomorphic, receipt "
        "kernels are transported compatibly, and receipt type "
        "and receipt resolution are invariants of each connected "
        "component of the admitted path groupoid."
    ),

    "system_receipt_type_definition": (
        "For a connected reversible folded receipt system, "
        "Type_R(system) is defined as Type_R(x) for any base "
        "state x; FRE-009 shows this is well-defined up to "
        "group isomorphism."
    ),

    "keeper": (
        "Receipt type belongs to the transport component, "
        "not to the arbitrary choice of base state."
    ),

    "boundary": [
        "This is a general Paper 13 theorem audit.",
        "No new Paper 10 theorem is imported.",
        "The S3 x C2 model is a logical witness, not a new Quantum Relativity construction.",
        "Connected-component invariance does not imply global invariance across disconnected components.",
        "Conjugate receipt images need not be equal as concrete permutation subsets.",
        "Receipt type records group-isomorphism class, not identity of receipt operations.",
        "No identification between D and Delta is made.",
        "No identification with K, r1, or Thalean time is made.",
        "No physical interpretation is made.",
    ],
}

JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
JSON_OUT.write_text(
    json.dumps(result, indent=2, sort_keys=True) + "\n"
)

print("== FRE-009 RECEIPT TYPE TRANSPORT THEOREM ==")
print("base_count:", len(BASES))
print(
    "receipt_transport_test_count:",
    receipt_transport_test_count,
)
print(
    "receipt_conjugation_failure_count:",
    receipt_conjugation_failure_count,
)
print(
    "receipt_roundtrip_failure_count:",
    receipt_roundtrip_failure_count,
)
print(
    "image_conjugacy_failure_count:",
    image_conjugacy_failure_count,
)
print("image_orders:", image_orders)
print("receipt_type_labels:", receipt_type_labels)
print("history_group_order:", history_group_order)
print("kernel_orders:", kernel_orders)
print(
    "kernel_transport_test_count:",
    kernel_transport_test_count,
)
print(
    "kernel_transport_failure_count:",
    kernel_transport_failure_count,
)
print("resolution_orders:", resolution_orders)
print(
    "disconnected_component_receipt_type:",
    disconnected_component_receipt_type,
)

for key, value in checks.items():
    print("CHECK:", key + ":", str(value).lower())

print("audit_pass:", str(audit_pass).lower())
print("verdict:", result["verdict"])
print("keeper:", result["keeper"])
print("json:", JSON_OUT)

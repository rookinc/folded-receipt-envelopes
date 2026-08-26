#!/usr/bin/env python3

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_OUT = (
    ROOT
    / "artifacts/json"
    / "fre_007_receipt_representation_kernel_theorem.v1.json"
)

# ============================================================
# PURPOSE
# ============================================================
#
# FRE-006 defines a reversible folded receipt system with
# compositional bijective transport.
#
# At a base state x, admitted reversible loops form an isotropy
# group P(x,x). Each loop gamma induces
#
#     R_x(gamma) = T_gamma in Aut(E_x).
#
# FRE-007 establishes the general representation structure:
#
#     R_x : P(x,x) -> Aut(E_x)
#
# is a group homomorphism.
#
# Its kernel
#
#     K_x = ker(R_x)
#
# contains exactly the loops invisible at envelope resolution.
#
# Hence:
#
#     P(x,x) / K_x ~= im(R_x).
#
# This audit tests the theorem on several finite examples,
# including faithful, nonfaithful, cyclic, and nonabelian
# history groups.
#
# No new Paper 10 theorem is imported.
# ============================================================


def compose_perm(p, q):
    """
    Return p o q.
    Permutations are tuples with p[i] = image of i.
    """
    return tuple(p[q[i]] for i in range(len(p)))


def identity_perm(n):
    return tuple(range(n))


def perm_power(p, k):
    out = identity_perm(len(p))
    for _ in range(k):
        out = compose_perm(p, out)
    return out


# ============================================================
# EXAMPLE 1
#
# History group C2 acting faithfully on a two-element envelope.
#
# This has the same abstract receipt-resolution type as the
# current binary regular examples, without identifying their
# native receipt operations.
# ============================================================

c2_elements = (0, 1)
c2_identity = 0


def c2_mul(a, b):
    return (a + b) % 2


c2_swap = (1, 0)

c2_rep = {
    0: identity_perm(2),
    1: c2_swap,
}

# ============================================================
# EXAMPLE 2
#
# History group C4 acting on a two-element envelope through
# parity:
#
#     C4 -> C2 -> Aut(E).
#
# Kernel = {0,2}.
#
# This is deliberately nonfaithful and demonstrates that the
# envelope sees a quotient of the history group.
# ============================================================

c4_elements = tuple(range(4))
c4_identity = 0


def c4_mul(a, b):
    return (a + b) % 4


c4_rep = {
    a: perm_power(c2_swap, a)
    for a in c4_elements
}

# ============================================================
# EXAMPLE 3
#
# History group C6 acting on a three-element envelope through
# reduction modulo 3.
#
# Kernel = {0,3}.
#
# This demonstrates that receipt resolution need not be binary.
# ============================================================

c6_elements = tuple(range(6))
c6_identity = 0


def c6_mul(a, b):
    return (a + b) % 6


cycle3 = (1, 2, 0)

c6_rep = {
    a: perm_power(cycle3, a)
    for a in c6_elements
}

# ============================================================
# EXAMPLE 4
#
# Nonabelian history group S3 acting faithfully on a
# three-element envelope by its natural permutation action.
#
# Elements are represented directly as permutations.
# ============================================================

s3_elements = (
    (0, 1, 2),
    (0, 2, 1),
    (1, 0, 2),
    (1, 2, 0),
    (2, 0, 1),
    (2, 1, 0),
)

s3_identity = (0, 1, 2)


def s3_mul(a, b):
    return compose_perm(a, b)


s3_rep = {
    g: g
    for g in s3_elements
}

# ============================================================
# GENERIC REPRESENTATION AUDIT
# ============================================================


def audit_representation(
    name,
    elements,
    identity,
    multiply,
    representation,
):
    failures = {
        "identity": 0,
        "homomorphism": 0,
        "kernel_closure": 0,
        "kernel_inverse": 0,
        "equivalence_coset": 0,
        "quotient_image_cardinality": 0,
    }

    sample_perm = next(iter(representation.values()))
    envelope_size = len(sample_perm)
    id_action = identity_perm(envelope_size)

    # Identity law.
    if representation[identity] != id_action:
        failures["identity"] += 1

    # Homomorphism law.
    for a in elements:
        for b in elements:
            lhs = representation[multiply(a, b)]
            rhs = compose_perm(
                representation[a],
                representation[b],
            )

            if lhs != rhs:
                failures["homomorphism"] += 1

    kernel = tuple(
        g
        for g in elements
        if representation[g] == id_action
    )

    image = tuple(
        sorted(set(representation.values()))
    )

    # Kernel closure.
    for a in kernel:
        for b in kernel:
            if multiply(a, b) not in kernel:
                failures["kernel_closure"] += 1

    # Compute inverses generically.
    inverses = {}

    for a in elements:
        candidates = [
            b
            for b in elements
            if (
                multiply(a, b) == identity
                and multiply(b, a) == identity
            )
        ]

        if len(candidates) == 1:
            inverses[a] = candidates[0]

    for a in kernel:
        if (
            a not in inverses
            or inverses[a] not in kernel
        ):
            failures["kernel_inverse"] += 1

    # Receipt equivalence:
    #
    #     a ~ b iff R(a) = R(b)
    #
    # Kernel-coset criterion:
    #
    #     a ~ b iff b^{-1} a in ker(R).
    #
    equivalence_pair_count = 0
    kernel_coset_pair_count = 0

    for a in elements:
        for b in elements:
            same_receipt = (
                representation[a]
                == representation[b]
            )

            if b in inverses:
                relative = multiply(
                    inverses[b],
                    a,
                )
                same_kernel_coset = relative in kernel
            else:
                same_kernel_coset = False

            if same_receipt:
                equivalence_pair_count += 1

            if same_kernel_coset:
                kernel_coset_pair_count += 1

            if same_receipt != same_kernel_coset:
                failures["equivalence_coset"] += 1

    # Explicit left cosets of kernel.
    unseen = set(elements)
    cosets = []

    while unseen:
        representative = next(iter(unseen))

        coset = frozenset(
            multiply(representative, k)
            for k in kernel
        )

        cosets.append(coset)
        unseen -= set(coset)

    quotient_size = len(cosets)
    image_size = len(image)

    if quotient_size != image_size:
        failures["quotient_image_cardinality"] += 1

    # Each coset must carry exactly one receipt action.
    coset_receipt_failure_count = 0

    for coset in cosets:
        actions = {
            representation[g]
            for g in coset
        }

        if len(actions) != 1:
            coset_receipt_failure_count += 1

    audit_pass = (
        all(value == 0 for value in failures.values())
        and coset_receipt_failure_count == 0
    )

    return {
        "name": name,
        "history_group_order": len(elements),
        "envelope_size": envelope_size,
        "kernel_size": len(kernel),
        "image_size": image_size,
        "quotient_size": quotient_size,
        "kernel": [str(x) for x in kernel],
        "coset_count": len(cosets),
        "equivalence_pair_count":
            equivalence_pair_count,
        "kernel_coset_pair_count":
            kernel_coset_pair_count,
        "coset_receipt_failure_count":
            coset_receipt_failure_count,
        "failures": failures,
        "audit_pass": audit_pass,
    }


example_results = [
    audit_representation(
        "C2_faithful_binary",
        c2_elements,
        c2_identity,
        c2_mul,
        c2_rep,
    ),
    audit_representation(
        "C4_parity_nonfaithful",
        c4_elements,
        c4_identity,
        c4_mul,
        c4_rep,
    ),
    audit_representation(
        "C6_mod3_nonbinary",
        c6_elements,
        c6_identity,
        c6_mul,
        c6_rep,
    ),
    audit_representation(
        "S3_faithful_nonabelian",
        s3_elements,
        s3_identity,
        s3_mul,
        s3_rep,
    ),
]

# ============================================================
# CROSS-EXAMPLE CHECKS
# ============================================================

example_failure_count = sum(
    1
    for row in example_results
    if not row["audit_pass"]
)

faithful_example_count = sum(
    1
    for row in example_results
    if row["kernel_size"] == 1
)

nonfaithful_example_count = sum(
    1
    for row in example_results
    if row["kernel_size"] > 1
)

nonbinary_example_count = sum(
    1
    for row in example_results
    if row["envelope_size"] > 2
)

nonabelian_example_present = any(
    row["name"] == "S3_faithful_nonabelian"
    and row["audit_pass"]
    for row in example_results
)

c4_result = next(
    row
    for row in example_results
    if row["name"] == "C4_parity_nonfaithful"
)

c6_result = next(
    row
    for row in example_results
    if row["name"] == "C6_mod3_nonbinary"
)

# ============================================================
# GENERAL THEOREM PACKAGE
# ============================================================

theorem_statements = {
    "receipt_representation": (
        "For a reversible folded receipt system and base x, "
        "R_x(gamma)=T_gamma defines a group homomorphism "
        "R_x:P(x,x)->Aut(E_x)."
    ),

    "receipt_kernel": (
        "K_x=ker(R_x) is the subgroup of admitted loops whose "
        "transport is invisible at envelope resolution."
    ),

    "receipt_equivalence": (
        "gamma ~_x gamma' iff "
        "R_x(gamma)=R_x(gamma')."
    ),

    "kernel_coset_characterization": (
        "gamma ~_x gamma' iff "
        "gamma'^(-1) gamma lies in K_x."
    ),

    "receipt_resolution": (
        "P(x,x)/K_x is canonically isomorphic to im(R_x)."
    ),
}

checks = {
    "four_distinct_representation_examples_tested":
        len(example_results) == 4,

    "all_representation_examples_pass":
        example_failure_count == 0,

    "faithful_examples_are_present":
        faithful_example_count >= 1,

    "nonfaithful_examples_are_present":
        nonfaithful_example_count >= 1,

    "nonbinary_example_is_present":
        nonbinary_example_count >= 1,

    "nonabelian_example_is_present":
        nonabelian_example_present,

    "C4_example_has_kernel_order_2":
        c4_result["kernel_size"] == 2,

    "C4_receipt_resolution_has_order_2":
        (
            c4_result["quotient_size"] == 2
            and c4_result["image_size"] == 2
        ),

    "C6_example_has_kernel_order_2":
        c6_result["kernel_size"] == 2,

    "C6_receipt_resolution_has_order_3":
        (
            c6_result["quotient_size"] == 3
            and c6_result["image_size"] == 3
        ),

    "receipt_resolution_is_not_intrinsically_binary":
        c6_result["image_size"] == 3,
}

audit_pass = all(checks.values())

result = {
    "artifact_id":
        "fre_007_receipt_representation_kernel_theorem",

    "version":
        1,

    "status":
        "paper13_theorem_candidate",

    "depends_on_paper13": [
        "fre_006_minimal_receipt_envelope_axioms",
    ],

    "new_paper10_imports":
        [],

    "theorem_statements":
        theorem_statements,

    "example_results":
        example_results,

    "counts": {
        "example_count":
            len(example_results),

        "example_failure_count":
            example_failure_count,

        "faithful_example_count":
            faithful_example_count,

        "nonfaithful_example_count":
            nonfaithful_example_count,

        "nonbinary_example_count":
            nonbinary_example_count,
    },

    "checks":
        checks,

    "audit_pass":
        audit_pass,

    "verdict": (
        "receipt_representation_kernel_and_resolution_theorem_candidate_passed"
        if audit_pass
        else
        "receipt_representation_kernel_theorem_audit_failed"
    ),

    "keeper": (
        "An envelope does not remember a history. "
        "It remembers its history class modulo the receipt kernel."
    ),

    "boundary": [
        "This is a general Paper 13 theorem audit.",
        "No new theorem is imported from Paper 10.",
        "Finite examples witness the theorem structure but do not replace the algebraic proof.",
        "Receipt resolution need not be binary.",
        "The receipt representation need not be faithful.",
        "The history group need not be abelian.",
        "No claim is made that the current Quantum Relativity examples realize C3 or S3 receipt envelopes.",
        "No identification with Thalean time is made.",
        "No physical interpretation is made.",
    ],
}

JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
JSON_OUT.write_text(
    json.dumps(result, indent=2, sort_keys=True) + "\n"
)

print(
    "== FRE-007 RECEIPT REPRESENTATION AND KERNEL THEOREM =="
)

for row in example_results:
    print("--", row["name"], "--")
    print("history_group_order:", row["history_group_order"])
    print("envelope_size:", row["envelope_size"])
    print("kernel_size:", row["kernel_size"])
    print("image_size:", row["image_size"])
    print("quotient_size:", row["quotient_size"])
    print(
        "coset_receipt_failure_count:",
        row["coset_receipt_failure_count"],
    )
    print("audit_pass:", str(row["audit_pass"]).lower())

print("-- CROSS-EXAMPLE COUNTS --")
print("example_count:", len(example_results))
print("example_failure_count:", example_failure_count)
print("faithful_example_count:", faithful_example_count)
print("nonfaithful_example_count:", nonfaithful_example_count)
print("nonbinary_example_count:", nonbinary_example_count)

for key, value in checks.items():
    print("CHECK:", key + ":", str(value).lower())

print("audit_pass:", str(audit_pass).lower())
print("verdict:", result["verdict"])
print("keeper:", result["keeper"])
print("json:", JSON_OUT)

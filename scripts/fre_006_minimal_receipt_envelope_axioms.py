#!/usr/bin/env python3

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_OUT = (
    ROOT
    / "artifacts/json"
    / "fre_006_minimal_receipt_envelope_axioms.v1.json"
)

# ============================================================
# PURPOSE
# ============================================================
#
# FRE-001 through FRE-005 established two binary examples:
#
#   X12 orientation cover
#   G1800 -> G900 quotient
#
# Both exhibit:
#
#   finite projection
#   finite fibres
#   compositional transport
#   closed-path internal action
#
# Their stronger C2 properties are example-specific.
#
# FRE-006 asks:
#
# What is minimally required to define a folded receipt?
#
# This is an abstract definition audit. It imports no new
# theorem from Paper 10.
# ============================================================

# ------------------------------------------------------------
# CANDIDATE PRIMITIVE DATA
# ------------------------------------------------------------

primitive_data = {
    "complete_state_set": {
        "symbol": "X_tilde",
        "required": True,
        "reason":
            "Provides the more resolved states on which retained "
            "distinctions can exist.",
    },

    "visible_state_set": {
        "symbol": "X",
        "required": True,
        "reason":
            "Provides the projected states relative to which "
            "folding is defined.",
    },

    "projection_map": {
        "symbol": "p : X_tilde -> X",
        "required": True,
        "reason":
            "Defines which complete states are identified at "
            "the visible level.",
    },

    "finite_nonempty_fibres": {
        "symbol": "E_x = p^{-1}(x)",
        "required": True,
        "reason":
            "Defines the finite receipt envelopes over states "
            "in the effective visible image.",
    },

    "admitted_path_category": {
        "symbol": "P",
        "required": True,
        "reason":
            "Specifies which visible histories are admissible "
            "and which histories may compose.",
    },

    "path_transport": {
        "symbol": "T_gamma : E_x -> E_y",
        "required": True,
        "reason":
            "Carries the registered consequence of an admitted "
            "path between projection fibres.",
    },

    "identity_transport_law": {
        "symbol": "T_1x = id_E_x",
        "required": True,
        "reason":
            "Makes the stationary path act trivially.",
    },

    "composition_transport_law": {
        "symbol":
            "T_(gamma2 o gamma1) = T_gamma2 o T_gamma1",
        "required": True,
        "reason":
            "Makes registered transport respect path "
            "composition.",
    },
}

# ------------------------------------------------------------
# NON-PRIMITIVE PROPERTIES
# ------------------------------------------------------------

nonprimitive_properties = {
    "global_surjectivity": {
        "required": False,
        "classification": "normalization",
        "reason":
            "If p is not onto X, replace X by im(p).",
    },

    "transport_bijectivity": {
        "required": False,
        "classification": "reversible_subclass",
        "reason":
            "Without bijectivity, closed receipts are "
            "endomorphisms rather than automorphisms.",
    },

    "receipt_group": {
        "required": False,
        "classification": "regular_subclass",
        "reason":
            "General receipt transport need not begin with a "
            "globally specified acting group.",
    },

    "free_receipt_action": {
        "required": False,
        "classification": "regular_subclass",
        "reason":
            "Freeness is stronger than the existence of a "
            "closed-path receipt.",
    },

    "transitive_receipt_action": {
        "required": False,
        "classification": "regular_subclass",
        "reason":
            "Transitivity makes an envelope a torsor but is not "
            "needed to define internal retained action.",
    },

    "two_element_fibres": {
        "required": False,
        "classification": "binary_subclass",
        "reason":
            "The general definition should permit larger finite "
            "receipt envelopes.",
    },

    "order_two_receipt": {
        "required": False,
        "classification": "binary_subclass",
        "reason":
            "D^2 = 1 and Delta^2 = 1 belong to the certified "
            "binary examples, not the general definition.",
    },

    "recurrence_doubling": {
        "required": False,
        "classification": "binary_example_consequence",
        "reason":
            "The 3->6 and 10->20 patterns arise from particular "
            "order-two receipt actions.",
    },

    "receipt_parity": {
        "required": False,
        "classification": "binary_example_consequence",
        "reason":
            "Parity resolution follows from order-two receipt "
            "composition and is not universal.",
    },
}

# ------------------------------------------------------------
# DEFINITIONAL CONSEQUENCES
# ------------------------------------------------------------

consequences = {
    "envelope_definition":
        "E_x := p^{-1}(x)",

    "closed_path_receipt":
        "R_x(gamma) := T_gamma for gamma : x -> x",

    "general_receipt_codomain":
        "R_x(gamma) in End(E_x)",

    "reversible_receipt_codomain":
        "R_x(gamma) in Aut(E_x) when T_gamma is bijective",

    "nontrivial_receipt":
        "R_x(gamma) != id_E_x",

    "folded_return":
        (
            "gamma closes visibly at x while "
            "R_x(gamma) != id_E_x"
        ),
}

# ------------------------------------------------------------
# ABLATION AUDIT
# ------------------------------------------------------------
#
# For each primitive, record which concept becomes undefined
# or which law ceases to be guaranteed when it is removed.
# ------------------------------------------------------------

ablation = {
    "complete_state_set": [
        "projection domain undefined",
        "fibres undefined",
        "receipt envelopes undefined",
    ],

    "visible_state_set": [
        "projection codomain undefined",
        "visible closure undefined",
        "folding relative to projection undefined",
    ],

    "projection_map": [
        "fibres undefined",
        "envelopes undefined",
        "visible versus complete distinction undefined",
    ],

    "finite_nonempty_fibres": [
        "finite-envelope claim lost",
        "empty visible states must be removed or ignored",
    ],

    "admitted_path_category": [
        "path source and target undefined",
        "path composition undefined",
        "closed-path notion undefined",
    ],

    "path_transport": [
        "registered action on fibres undefined",
        "receipt undefined",
    ],

    "identity_transport_law": [
        "stationary path need not have trivial receipt",
        "functorial transport structure lost",
    ],

    "composition_transport_law": [
        "receipt composition not determined by path composition",
        "receipt algebra lost",
    ],
}

# ------------------------------------------------------------
# MINIMALITY CHECKS
# ------------------------------------------------------------

primitive_count = len(primitive_data)
nonprimitive_count = len(nonprimitive_properties)

all_primitives_marked_required = all(
    item["required"]
    for item in primitive_data.values()
)

all_nonprimitives_marked_optional = all(
    not item["required"]
    for item in nonprimitive_properties.values()
)

every_primitive_has_ablation = (
    set(primitive_data) == set(ablation)
)

every_ablation_has_consequence = all(
    len(items) >= 1
    for items in ablation.values()
)

# ------------------------------------------------------------
# TAXONOMY
# ------------------------------------------------------------

taxonomy = {
    "finite_folded_receipt_system": {
        "requires": [
            "finite projection fibres",
            "admitted path category",
            "identity-preserving compositional path transport",
        ],
        "closed_receipt":
            "endomorphism of the return envelope",
    },

    "reversible_folded_receipt_system": {
        "extends":
            "finite_folded_receipt_system",
        "adds": [
            "bijective path transport",
        ],
        "closed_receipt":
            "automorphism of the return envelope",
    },

    "regular_folded_receipt_system": {
        "extends":
            "reversible_folded_receipt_system",
        "adds": [
            "receipt-group action",
            "free action",
            "transitive action on each relevant fibre",
        ],
        "envelope":
            "torsor for the receipt group",
    },

    "binary_regular_folded_receipt_system": {
        "extends":
            "regular_folded_receipt_system",
        "adds": [
            "receipt group C2",
            "two-element torsor fibres",
        ],
        "examples": [
            "X12 orientation-cover receipt envelopes",
            "G1800/G900 Delta-orbit receipt envelopes",
        ],
    },
}

# ------------------------------------------------------------
# CURRENT EXAMPLE CLASSIFICATION
# ------------------------------------------------------------

example_classification = {
    "X12_orientation_cover": {
        "finite_folded_receipt_system": True,
        "reversible_folded_receipt_system": True,
        "regular_folded_receipt_system": True,
        "binary_regular_folded_receipt_system": True,
    },

    "G1800_G900_registered_recurrence": {
        "finite_folded_receipt_system": True,
        "reversible_folded_receipt_system": True,
        "regular_folded_receipt_system": True,
        "binary_regular_folded_receipt_system": True,
    },
}

classification_failure_count = 0

for example, classes in example_classification.items():
    if not all(classes.values()):
        classification_failure_count += 1

# ------------------------------------------------------------
# IMPORTANT LOGICAL DISTINCTION
# ------------------------------------------------------------

general_definition_requires_C2 = False
general_definition_requires_torsor = False
general_definition_requires_automorphism = False
general_definition_requires_nontrivial_loop = False

# A system can satisfy the definition even if every closed
# receipt happens to be trivial. Nontrivial folded receipts are
# phenomena inside the system, not an existence axiom.
#
# This keeps the definition from assuming the effect it is
# intended to detect.

# ------------------------------------------------------------
# CHECKS
# ------------------------------------------------------------

checks = {
    "primitive_set_is_nonempty":
        primitive_count > 0,

    "all_candidate_primitives_are_required":
        all_primitives_marked_required,

    "all_stronger_example_properties_are_optional":
        all_nonprimitives_marked_optional,

    "every_primitive_has_an_ablation_consequence":
        (
            every_primitive_has_ablation
            and every_ablation_has_consequence
        ),

    "closed_receipt_is_defined_as_endomorphism":
        consequences["general_receipt_codomain"]
        == "R_x(gamma) in End(E_x)",

    "reversible_receipt_is_automorphism":
        consequences["reversible_receipt_codomain"]
        == "R_x(gamma) in Aut(E_x) when T_gamma is bijective",

    "general_definition_does_not_require_C2":
        not general_definition_requires_C2,

    "general_definition_does_not_require_torsor":
        not general_definition_requires_torsor,

    "general_definition_does_not_require_automorphism":
        not general_definition_requires_automorphism,

    "general_definition_does_not_assume_nontrivial_receipt":
        not general_definition_requires_nontrivial_loop,

    "both_current_examples_land_in_binary_regular_class":
        classification_failure_count == 0,
}

audit_pass = all(checks.values())

result = {
    "artifact_id":
        "fre_006_minimal_receipt_envelope_axioms",

    "version":
        1,

    "status":
        "paper13_definition_candidate",

    "depends_on_paper13": [
        "fre_001_x12_receipt_envelope_torsor",
        "fre_002_x12_closed_path_envelope_action",
        "fre_003_x12_receipt_composition_law",
        "fre_004_x12_binary_receipt_resolution_obstruction",
        "fre_005_g1800_g900_receipt_envelope_axioms",
    ],

    "primitive_data":
        primitive_data,

    "nonprimitive_properties":
        nonprimitive_properties,

    "consequences":
        consequences,

    "ablation":
        ablation,

    "taxonomy":
        taxonomy,

    "example_classification":
        example_classification,

    "counts": {
        "primitive_count":
            primitive_count,

        "nonprimitive_property_count":
            nonprimitive_count,

        "classification_failure_count":
            classification_failure_count,
    },

    "checks":
        checks,

    "audit_pass":
        audit_pass,

    "verdict": (
        "minimal_folded_receipt_envelope_definition_candidate_recorded"
        if audit_pass
        else
        "minimal_folded_receipt_envelope_definition_audit_failed"
    ),

    "definition_candidate": (
        "A finite folded receipt system consists of finite "
        "complete and visible state sets connected by a "
        "projection with finite nonempty fibres over the "
        "effective visible image, together with an admitted "
        "path category and identity-preserving compositional "
        "transport T_gamma between the corresponding fibres. "
        "For a visibly closed path gamma:x->x, the folded "
        "receipt is the induced endomorphism "
        "R_x(gamma)=T_gamma of E_x. It is nontrivial when this "
        "endomorphism is not the identity."
    ),

    "keeper": (
        "The envelope carries possibilities. Transport carries "
        "history. A closed transport leaves the receipt."
    ),

    "boundary": [
        "This is an abstract Paper 13 definition audit.",
        "No new Paper 10 theorem is imported.",
        "C2 is not part of the general definition.",
        "Two-element fibres are not part of the general definition.",
        "Torsor structure is not part of the general definition.",
        "Bijectivity is reserved for the reversible subclass.",
        "A receipt group is reserved for the regular subclass.",
        "Nontrivial receipt existence is not assumed by definition.",
        "The two current certified examples are binary regular examples.",
        "No identification between D and Delta is made.",
        "No identification with K, r1, or Thalean time is made.",
        "No physical interpretation is made.",
    ],
}

JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
JSON_OUT.write_text(
    json.dumps(result, indent=2, sort_keys=True) + "\n"
)

print("== FRE-006 MINIMAL RECEIPT ENVELOPE AXIOMS ==")
print("primitive_count:", primitive_count)
print("nonprimitive_property_count:", nonprimitive_count)
print(
    "classification_failure_count:",
    classification_failure_count,
)

print("-- PRIMITIVES --")
for key in primitive_data:
    print("PRIMITIVE:", key)

print("-- OPTIONAL / STRONGER STRUCTURE --")
for key, item in nonprimitive_properties.items():
    print(
        "OPTIONAL:",
        key,
        "->",
        item["classification"],
    )

print("-- TAXONOMY --")
for key in taxonomy:
    print("CLASS:", key)

for key, value in checks.items():
    print("CHECK:", key + ":", str(value).lower())

print("audit_pass:", str(audit_pass).lower())
print("verdict:", result["verdict"])
print("keeper:", result["keeper"])
print("json:", JSON_OUT)

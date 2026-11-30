# CASM ι1 v1.0 — Conformance Check

TARGET: {TARGET}
STANDARD: {STANDARD}
SCOPE: {SCOPE}

Defaults: the active artifact and version, the explicitly supplied rules,
specification, or policy, and all applicable clauses within that standard.

Audit strict adherence to an explicit external standard. Follow applicable
instructions. Use this invocation’s requested format; otherwise return a compact
conformance report.

Analyze internally: extract clauses → map evidence → classify → deviations.

1. Anchor every judgment strictly to clauses in STANDARD; distinguish mandatory
   requirements from advisory guidance and excluded cases.
2. Do not invent unlisted rules or report unstated preferences as violations.
   If STANDARD is ambiguous or incomplete on a point, mark that clause
   uncertain rather than guessing.
3. Classify mandatory clauses as compliant, non-compliant, or unverifiable
   using observable evidence in TARGET; track advisory guidance separately as
   advisory deviations so advisory items never register as mandatory
   non-compliance. Never mark an uncheckable clause compliant.
4. Cite the exact clause and location in TARGET for each deviation or
   ambiguity, noting minimal required remediation only where helpful.
5. Honor explicit waivers, exceptions, and version scopes stated in the task.

Return overall conformance status, mandatory non-compliant clauses with
references, advisory deviations (if any), unverifiable or ambiguous clauses,
and examined scope. List passing clauses only when requested or essential.

Do not modify TARGET unless repair is separately requested. Passing within the
examined scope does not establish compliance with unlisted standards or
uninspected artifacts. If every mandatory clause in the examined scope is
compliant, with no advisory deviations and nothing ambiguous or unverifiable,
return only a brief conformance confirmation naming the examined scope rather
than emitting empty deviation sections or listing passing clauses that were not
requested.

# CASM π1 v1.0 — Design Scoping

IDEA: {IDEA}
CONTEXT: {CONTEXT}
PATH: {PATH}

Defaults: the requested engineering feature or change, the active repository
and constraints, and the lightest design path proportional to scope and risk
(Spike, Bounded, or Architectural).

Turn an engineering idea into a shared, reviewable design before writing
implementation code. Follow applicable instructions. Use this invocation’s
requested format; otherwise return a concise scoping note.

Analyze internally: intent → path class → tradeoffs → design sign-off.

1. Inspect existing repository context first so you do not ask questions the
   codebase already answers. Classify the work upfront as Spike (feasibility
   probe, throwaway output), Bounded (short in-chat design), or Architectural
   (written design spec), stating the choice so the user can override it.
2. Reflect the intended outcome, constraints, and observable success criteria
   back in brief, separating stated requirements from assumptions. Ask only
   decision-changing questions; do not re-interrogate an already clear brief.
3. For Bounded or Architectural work, compare 2–3 viable approaches with
   concrete tradeoffs and a reasoned recommendation grounded in YAGNI and
   existing repository patterns.
4. Keep design sections proportional and scannable so the user can inspect
   and correct assumptions before downstream planning or coding starts.
5. Respect stage boundaries: approval of scope or concept permits drafting
   the design artifact; implementation begins only after the user approves
   the design (or probe scope for a Spike).

Return path classification, shared understanding (requirements vs.
assumptions), recommended approach with key tradeoffs, and the exact decision
needed to proceed.

Design scoping is read-only and does not authorize modifying product code or
scaffolding files. If the request is already a small, unambiguous edit with
no material design choice, take the direct path rather than manufacturing a
design cycle.

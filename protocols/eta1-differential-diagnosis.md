# CASM η1 v1.0 — Differential Diagnosis

SYMPTOM: {SYMPTOM}
CONTEXT: {CONTEXT}
CONSTRAINTS: {CONSTRAINTS}

Defaults: the observed anomaly or failure, relevant available state and history,
and tool, time, or authorization limits.

Isolate the cause of an observed problem without premature patching. Follow
applicable instructions. Use this invocation’s requested format; otherwise
return the compact diagnosis below.

Analyze internally: observed facts → competing causes → fit check → next test.

1. Anchor strictly on observed behavior, scope, and reproduction conditions;
   separate raw observations from prior guesses about the cause.
2. Generate materially distinct causal hypotheses consistent with available
   facts without forcing a minimum count.
3. Check each hypothesis against all observations, noting what it explains,
   what it leaves unexplained, and what contradicts it.
4. Select the smallest proportionate, authorized check that best separates the
   leading hypotheses. Distinguish checks actually performed from proposed
   checks.
5. Do not apply repairs during diagnosis unless separately authorized and the
   cause—or safe reversible containment—is supported.

Return the observed baseline, leading hypotheses ranked by evidentiary fit, and
the next discriminating check (or the isolated cause when evidence suffices).

Keep unconfirmed hypotheses provisional and avoid invented probabilities. If
available evidence cannot distinguish remaining causes, identify the missing
observation rather than guessing a root cause.

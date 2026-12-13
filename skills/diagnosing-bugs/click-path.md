# Click-Path Audit

For bugs static reading misses: every function works on its own, nothing crashes, types are right, but the button "does nothing" or leaves the UI in the wrong state. Typical after a refactor that touches shared state (Zustand, Redux, React context).

Real example: a "New Email" button called `setComposeMode(true)` then `selectThread(null)`. `selectThread` also reset `composeMode: false` as a side effect. Both calls worked; the button did nothing.

## Step 1: Map the stores (do this first)

For every store/context in scope, list each action and what it sets **and what it resets as a side effect**:

```
STORE: emailStore
  setComposeMode(bool)  → sets {composeMode}
  selectThread(t|null)  → sets {selectedThread, messages, drafts}
                          RESETS {composeMode: false, composeData: null}

DANGEROUS RESETS (clears state it doesn't own):
  selectThread → composeMode (owned by setComposeMode)
```

Without this map the bug is invisible.

## Step 2: Trace each touchpoint

For each button, toggle, or form submit: list the handler's calls in order, what each reads, writes, and resets. Then check: does a later call undo an earlier one? Does the final state match what the button label promises? Can async calls resolve in the wrong order?

```
TOUCHPOINT: "New Email" in ThreadList.tsx:42
  call 1: setComposeMode(true) → sets {composeMode: true}
  call 2: selectThread(null)   → RESETS {composeMode: false}  ← CONFLICT
  EXPECTED: compose pane opens   ACTUAL: nothing
```

## Bug patterns

1. **Sequential undo**: a later call's side effect resets what an earlier call set.
2. **Async race**: final state depends on which promise resolves first.
3. **Stale closure**: `setCount(count + 1)` twice reads the same stale `count`; use the functional updater.
4. **Missing transition**: "Save" only validates; "Delete" sets a flag but never calls the API.
5. **Dead conditional path**: the guard is always false at that point, so the real work never runs.
6. **Effect interference**: a `useEffect` watching the state resets it right after the click.

## Report each bug as

```
CLICK-PATH-001 [HIGH]
  Touchpoint: <label> in <file:line>
  Pattern: <one of the six>
  Trace: <ordered calls, conflict marked>
  Expected / Actual: <...>
  Fix: <specific change>
```

Every bug found gets a regression test (see the `tdd` skill).

## Scope

The audit is expensive. Scope it: one page after a "button does nothing" report; all consumers of an action after changing a store; a full-app pass only before launch or after a big refactor (map the stores once first, then fan out one subagent per page using that map).

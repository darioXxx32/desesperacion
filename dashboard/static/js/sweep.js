// Sweep expansion: cartesian product with meaningless combinations removed. Pure.
// traditional ignores alpha, method and policy; cenfl ignores policy.
export const MAX_RUNS = 50;

// sel: {datasets, seeds, paradigms, alphas, methods, policies} (arrays); base: RunConfig-like values.
export function expandSweep(sel, base) {
  const out = [];
  for (const dataset of sel.datasets ?? []) {
    for (const seed of sel.seeds ?? []) {
      for (const paradigm of sel.paradigms ?? []) {
        if (paradigm === "traditional") {
          out.push({ ...base, dataset, seed, paradigm });
          continue;
        }
        for (const alpha of sel.alphas ?? []) {
          for (const method of sel.methods ?? []) {
            if (paradigm === "cenfl") {
              out.push({ ...base, dataset, seed, paradigm, alpha, method });
              continue;
            }
            for (const policy of sel.policies ?? []) {
              out.push({ ...base, dataset, seed, paradigm, alpha, method, policy });
            }
          }
        }
      }
    }
  }
  return out;
}

export function sweepCount(sel) {
  return expandSweep(sel, {}).length;
}

export function sweepStatus(count) {
  if (count === 0) return "empty";
  return count > MAX_RUNS ? "too-many" : "ok";
}

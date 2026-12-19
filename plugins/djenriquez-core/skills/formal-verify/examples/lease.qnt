// One job, arbitrarily many reassignments. Only the current attempt can
// commit. The store checks the epoch and writes the result atomically.
// Epochs never repeat. This abstracts away clocks, crashes and progress.
//
// Without the epoch check, reassign then complete(1) commits result 1
// while epoch is 2. lateResponseTest replays that race and checks that
// the rightful worker can still finish.
//
// The test, 100 samples and six-step check passed. Induction proved fresh
// for all execution lengths under the assumptions above.
//
// Run from the directory containing lease.qnt with Quint 0.35.0,
// Apalache 0.62.4 and Java 21. Each failed command must fail the job.
//   set -e
//   quint typecheck lease.qnt
//   quint test lease.qnt --backend=typescript
//   quint run lease.qnt --backend=typescript --seed=0x5 --max-samples=100 --max-steps=6 --invariant=fresh
//   quint verify lease.qnt --backend=apalache --apalache-version=0.62.4 --max-steps=6 --invariant=fresh
//   quint verify lease.qnt --backend=apalache --apalache-version=0.62.4 --inductive-invariant=IndInv --invariant=fresh
module lease {
  var epoch: int
  var result: int  // Zero while pending, then the epoch that committed.

  action init = all { epoch' = 1, result' = 0 }

  action reassign = all {
    result == 0,
    epoch' = epoch + 1,
    result' = result,
  }

  action complete(token: int): bool = all {
    result == 0,
    result' = if (token == epoch) token else result,
    epoch' = epoch,
  }

  action step = any {
    reassign,
    {
      // Any previously issued token may arrive, however late.
      nondet token = 1.to(epoch).oneOf()
      complete(token)
    },
    all { result != 0, result' = result, epoch' = epoch },
  }

  val fresh = result == 0 or result == epoch
  val IndInv = all {
    epoch.in(Nat),
    result.in(Nat),
    epoch >= 1,
    fresh,
  }

  run lateResponseTest = init
    .then(reassign)
    .then(complete(1))
    .then(complete(2))
    .then(all { assert(result == 2), result' = result, epoch' = epoch })
}

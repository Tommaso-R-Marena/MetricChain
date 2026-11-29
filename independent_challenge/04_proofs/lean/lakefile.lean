import Lake
open Lake DSL

/-!
Lean sources of the independent mathematical challenge (branch
`research/independent-mathematical-challenge`).  Mathlib is pinned to the same release tag as the
main MetricChain project (v4.31.0).
-/

package imc where
  leanOptions := #[
    ⟨`autoImplicit, false⟩,
    ⟨`relaxedAutoImplicit, false⟩
  ]

require mathlib from git
  "https://github.com/leanprover-community/mathlib4.git" @ "v4.31.0"

@[default_target]
lean_lib IMC where
  srcDir := "."

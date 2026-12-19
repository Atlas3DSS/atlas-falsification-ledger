# FRM Falsified-Maybes: Top-Page Summary

## Executive Summary

### Categories

- **Thin Links-Only Index:** Credits Vivien Cheng (Stanford Hazy Research) first and indexes `PRIOR_P01` plus four audited entries (`FM-01`..`FM-04`) linking directly to live GitHub and Hugging Face artifacts without data folders or stock weights.
- **Survived vs. Falsified Split:** Separates surviving speech-to-speech rigid `O(d)` prosody maps and `17/17` sparse SwiGLU switches from falsified dense nonlinear, global text-manifold, 1-hop `Text->TTS`, and write-steering claims.

### Facts

- **SwiGLU & Script (`FM-01`):** Dense `L27` speech (`+0.0087`) and dense text (`+0.0220`) collapse to ridge, `Gemma-4 L24` drops to `0.6386` AUROC on `167` Latin-free lexemes, and `17/17` sparse switches survive (`+0.9159` vs `+0.6007`, Holm `p = 4.58e-05`).
- **Text Manifolds (`FM-02`):** `M1` Lorentz Tree, `M4` WALS, and `M5/M6` Dual-`H3` (`26,796` languages) falsify (`BOTH_H3_NULL`); `M3` near-misses (`+0.60..+0.81` beating Ridge `6/6` banks, `p_holm = 0.0519`, `n = 12`).
- **1-Hop `Text->TTS` vs Mosaic (`FM-03`, `FM-04`):** Direct `4B -> TTS` falsifies (`+0.1225/+0.1407`), while Speech-to-Speech survives (`0.6B <-> 1.7B` `+0.8884/+0.9238`; Stage 0 carrier `+0.3312`, `p = 0.0042`, `GPA +0.6423/+0.7248`, voiceless `F0=0` seam pinned).

### Candidate Universals

- Rigid `O(d)` alignment survives across speech encoders and talkers under constant carriers, whereas global text manifolds, 1-hop `Text->TTS`, and dense nonlinear pullbacks falsify under pre-registered controls.
  - **Kill condition:** Falsified if byte-matched linear probes match `DualWeight_SwiGLU` within `+0.05` on switches, speech-mosaic pairs miss `r >= +0.25` (Holm `p < 0.05`), or larger corpora overturn text nulls.

**Backing links:** [README](README.md) | [REGISTRY.json](REGISTRY.json) | [Verifier](verify_registry.py)

## Layer 1: Integrity and License

### Categories

- **Zero-Dependency Verification:** Stdlib checks enforce Apache-2.0 `LICENSE`, zero subdirectories, zero structural leaks, and `SHA256SUMS.txt` parity.

### Facts

- **Intermediate Checkpoint:** All linked GitHub and Hugging Face repos pass Codex `0`-critical audit; the unified paper draft stays local for owner review.

**Backing links:** [Unit Tests](test_registry.py) | [LICENSE](LICENSE) | [SHA256SUMS.txt](SHA256SUMS.txt)

## What We Cannot Say

This thin index records an intermediate checkpoint of active investigation and links to remote repositories whose external availability is not certified offline. Local checks cannot exclude unmodeled confounds.

- `certifies_zero_unknowns: false`

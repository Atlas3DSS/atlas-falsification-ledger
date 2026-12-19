# FRM Falsified-Maybes Registry (Thin Links-Only Index)

> **Credit First:** First and foremost, we thank **Vivien Cheng** (Stanford Hazy Research) — whose public post on X/Twitter announcing *Plato's Key* sparked this entire line of investigation — together with co-authors **Jerry Liu, Morris Yau, and Chris Ré** (Cheng, Liu, Yau, & Ré, 2026) and `areu01or00/qwen-tts-neuron-mapping` (2026).

This is a thin, **links-only** registry (zero bulky data folders, zero redistributed weights) tracking pre-registered falsifications, partial-survival near-misses, and exact empirical kill boundaries across our *Plato's Key* / *Plato's Flashlight* intermediate checkpoint.

## Executive Summary

### Categories

- **Links-Only Index:** Tracks one prior-art anchor (`PRIOR_P01`) and four audited empirical entries (`FM-01`..`FM-04`) pointing to live GitHub and Hugging Face artifacts.
- **Honest Falsification Split:** Separates surviving speech-to-speech rigid `O(d)` prosody alignment and `17/17` sparse SwiGLU switches from falsified dense nonlinear, global text-manifold, 1-hop `Text->TTS`, and write-steering claims.

### Facts

- **`FM-01` (SwiGLU Pullback & Script/Write Seams):** Dense `L27` speech (`+0.0087`) and dense text (`+0.0220`) collapse to linear ridge, `Gemma-4 L24` drops to `0.6386` AUROC on `167` Latin-free WOLD lexemes, while `17/17` sparse switches survive (`+0.9159` vs `+0.6007`, Holm `p = 4.58e-05`).
- **`FM-02` (Global Text Manifolds & Dual-`H3`):** `M1` Lorentz Tree, `M4` WALS typology, and `M5/M6` Dual-`H3` (`26,796` languages) all falsify (`BOTH_H3_NULL`), while `M3_PANPHON_PROSODY_4D` near-misses at `p_holm = 0.0519` (`n = 12` OOD families, Rigid `+0.60..+0.81` beating Ridge `6/6` banks).
- **`FM-03` & `FM-04` (1-Hop `Text->TTS` vs Speech Mosaic):** Direct 1-hop `Text->TTS` falsifies (`+0.1225/+0.1407`, `BOTH_NULL`), whereas Speech-to-Speech survives rigidly (`0.6B <-> 1.7B` `+0.8884/+0.9238`, RSA `+0.9748`; Stage 0 unseen carrier `+0.3312`, `p = 0.0042`, `Simultaneous-GPA +0.6423/+0.7248`, voiceless `F0=0` seam pinned).

### Candidate Universals

- Zero-skew rigid `O(d)` alignment survives across frozen speech encoders and talkers under constant carriers, while global text-to-manifold, direct 1-hop `Text->TTS`, and dense-unit nonlinear pullbacks falsify under pre-registered controls.
  - **Kill condition:** Falsified if byte-matched linear probes match `DualWeight_SwiGLU` within `+0.05` on sparse switches, if speech-mosaic pairs fail ambient `r >= +0.25` (Holm `p < 0.05`), or if larger family-disjoint corpora overturn `M1/M4/M5/M6` or 1-hop `Text->TTS` nulls.

**Backing links:** [Top-Page Summary](TOP_PAGE_SUMMARY.md) | [Machine Registry JSON](REGISTRY.json) | [Verifier](verify_registry.py) | [Unit Tests](test_registry.py)

## Layer 1: Verification and Packaging Policy

### Categories

- **Zero Bulky Subfolders:** Only top-level registry files, stdlib verification tests, verbatim Apache-2.0 `LICENSE`, and `SHA256SUMS.txt` live in this repository.

### Facts

- **Live Backing Pointers:** Full reproducible CSVs, audio showcases, derived orthogonal `O(d)` keys, and figures live in `Atlas3DSS/platos-key-swiglu-pullback` and `Atlas3D/platos-flashlight-speech-stage0-keys`.

**Backing links:** [REGISTRY.json](REGISTRY.json) | [LICENSE](LICENSE) | [SHA256SUMS.txt](SHA256SUMS.txt)

---

## 1. Registry Table (Links Only)

| ID | Status | Exact Audited Result & Failure Shape | Canonical Live Artifact |
|---|---|---|---|
| `PRIOR_P01` | `PRIOR_ART_ANCHOR` | Credits Vivien Cheng, Jerry Liu, Morris Yau, & Chris Ré (Stanford Hazy Research, *Plato's Key*), `areu01or00/qwen-tts-neuron-mapping` (`417` speech neurons), and foundational stitching/gated-MLP literature (Lenc & Vedaldi 2015; Moschella et al. 2022; Dravid et al. 2023; Huh et al. 2024; Pearce et al. 2025; Chen et al. 2025; Barua et al. 2026; Xu 2026). | [platos-key-swiglu-pullback](https://github.com/Atlas3DSS/platos-key-swiglu-pullback) |
| `FM-01` | `PARTIAL_SURVIVAL_AND_FALSIFICATIONS` | Dense `L27` speech (`+0.0087`) and dense text (`+0.0220`) collapse to linear ridge; `Gemma-4 L24` strict Latin-free AUROC dips to `0.6386` (`G_SCRIPT` falsified; `L28` `0.7839` exploratory); text write fails `15/15` cells (`405B_NO_GO_READ_ONLY`); Write-Diag v2 `61.4 KB` Arm C cuts Edit400 WER `15.4x` (overall WER `0.0091`, Edit400 WER `0.0089`, `4/5` native) yet fails `4/5` prereg gate (`3/5`, `Whispering` stays `87.5%` voiced while `1980s LPC` + Reverse `Tok-12Hz` keeps `0.0%` voicing & `0.0` WER); **`17/17` sparse speech switches survive read-side** (`+0.9159` vs `+0.6007`, Holm `p = 4.58e-05`, `12.5 Hz`, `8.2 KB/neuron`, donor evicted). | [platos-key-swiglu-pullback](https://github.com/Atlas3DSS/platos-key-swiglu-pullback) |
| `FM-02` | `FALSIFIED_WITH_NEAR_MISS` | Global text phylogeny (`M1` Lorentz Tree), WALS prosody (`M4`), and Dual-`H3` (`M5` hyperbolic / `M6` Goldberg-`S2` `26,796` languages) all falsify (`BOTH_H3_NULL`, partial Mantel `p_holm = 1.0000`). Honest `M3_PANPHON_PROSODY_4D` near-miss: rigid Stiefel (`+0.5983..+0.8070`) beats Ridge on `6/6` banks yet misses alpha=0.05 (`p_holm = 0.0519`, `n = 12` OOD families). | [Exp 06 (GitHub)](https://github.com/Atlas3DSS/platos-key-swiglu-pullback/tree/main/experiments/06_global_text_manifold_dual_h3_part1) · [Stage 0 Keys (HF)](https://huggingface.co/Atlas3D/platos-flashlight-speech-stage0-keys) |
| `FM-03` | `FALSIFIED_1HOP_SURVIVED_ANCHOR` | Direct 1-hop `Text -> TTS` falsifies (`G_TEXT_TO_TTS_PROSODY = FALSIFIED_ORTHOGONAL_SPEECH_SUBSPACE`: `4B -> 0.6B/1.7B` Stiefel `+0.1225 / +0.1407`, `BOTH_NULL`, RSA `+0.4463/+0.4864`, isolated switch hints `L26#281 +0.4612`, `L21#1474 +0.4866`), while Speech-to-Speech Talker Anchor (`0.6B <-> 1.7B`) survives rigidly (`+0.8884 / +0.9238`, RSA `+0.9748`, skew tax `+0.0009`). | [Exp 05 (GitHub)](https://github.com/Atlas3DSS/platos-key-swiglu-pullback/tree/main/experiments/05_speech_talker_vs_text_tts_part2) · [Stage 0 Keys (HF)](https://huggingface.co/Atlas3D/platos-flashlight-speech-stage0-keys) |
| `FM-04` | `SURVIVED_WITH_PHYSICS_SEAM` | Stage 0 v4 constant-carrier (`eenah`) ambient rigid `O(d)` speech prosody mosaic survives across `Whisper-small.en`, `WavLM-base-plus-sv`, and `Qwen3-TTS-Tokenizer-12Hz` (`0.0` text null, `+0.3312` unseen carrier `p=0.0042`, `+0.8431` unseen seed `p=0.0030`, `+0.3392` double-OOD, `Simultaneous-GPA +0.6423/+0.7248`, `100%` contour LOO), while voiceless `F0=0` (`shfsh`) pins the exact physics seam (`WavLM vs Qwen-Tok` `+0.2105`, `p = 0.1722`). | [Exp 04 (GitHub)](https://github.com/Atlas3DSS/platos-key-swiglu-pullback/tree/main/experiments/04_speech_prosody_mosaic_stage0) · [Stage 0 Keys (HF)](https://huggingface.co/Atlas3D/platos-flashlight-speech-stage0-keys) |

## 2. Pure-CPU Verification

```bash
python3 -B verify_registry.py
python3 -B -W error -m unittest discover -s . -p "test_*.py" -v
sha256sum --strict -c SHA256SUMS.txt
```

## What We Cannot Say

This links-only registry indexes intermediate Codex-audited results (`0` critical findings) while broader multi-architecture experiments remain active. Passing local schema and checksum checks verifies registry integrity only and cannot exclude unmodeled confounds.

- `certifies_zero_unknowns: false`

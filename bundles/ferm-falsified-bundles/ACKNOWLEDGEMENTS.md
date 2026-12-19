# Acknowledgements

This repository builds on, breaks, and recombines work published in the open by other people. Independent builders and open-source contributors are listed first; public scientific archives follow; major labs and institutional releases are listed at the bottom. Nothing below is copied into this repository unless explicitly stated in a bundle; upstream licences and attribution travel with any referenced artifact.

---

## Independent Builders, Solo Researchers & Open-Source Contributors

- **Lyra-326M (Base & Instruct) — `luka0x12`** — independent from-scratch 326M custom Transformer pair (`24` layers, `d = 1024`, RMSNorm without FP32 upcast, SwiGLU `2816`, per-head QK-Norm, `16,384`-token SentencePiece) built completely outside standard lab model families, supplying an independent out-of-distribution falsification testbed across non-commercial evaluations.
  - Code (`Apache-2.0`): https://github.com/luka0x12/Lyra
  - Base weights (`CC-BY-NC-4.0`, non-commercial research): https://huggingface.co/luka0x12/Lyra-326M-base
  - Instruct weights (`CC-BY-NC-4.0`, non-commercial research): https://huggingface.co/luka0x12/Lyra-326M-Instruct
- **`lyramakesmusic` — `neuron-explorer`** (`MIT`, https://github.com/lyramakesmusic/neuron-explorer) — steering-first `Qwen3.5-4B` neuron explorer and catalog informing cross-architecture read-only interpretability checks.
- **`@mw00` — Project Maya (`maya-ik2`, `MIT`)** — matched external inference serving comparator and measurement-hygiene patterns (`Path.home()` redaction to block local user-path leakage, strict `allow_nan=False` JSON serialization, crash-isolated NVML child polling, and `LoopGuard` repetition-loop protection).
- **StrataEngine** — external inference serving comparator designated alongside Project Maya, `ingine`, `vLLM`, and `llama.cpp` for labeled side-by-side evaluations in Experiment 3.C and 3.D charters.
- **Unsloth (`unslothai/unsloth`)** (https://github.com/unslothai/unsloth; core library `Apache-2.0`, optional Studio UI `AGPL-3.0`) — Unsloth Dynamic GGUF quantizations and BF16 Per-Layer Embedding (`PLE`) comparator baselines cited in Experiment 3.C and 3.D charters.
- **`satellitedown` — `ingine`** (https://github.com/satellitedown/ingine) — upstream serving engine from which `Atlas3DSS/atlas-ingine` (https://github.com/Atlas3DSS/atlas-ingine) forks.
- **`ggml-org` / `llama.cpp` contributors** (`MIT`, https://github.com/ggml-org/llama.cpp) — open inference engine, GGUF quantization, and perplexity/KL-divergence measurement tooling referenced as external baselines.
- **Divyansh Agrawal (`divagr18`) — Qwenputer** (`MIT`, https://github.com/divagr18/qwenputer; write-up: https://divagr.com/blog/qwenputer) — architectural inspiration for separating exact program/state execution from batched language steps.
- **Andrew Sutherland (MIT) — Lean 4 `abc` Multi-Kernel Verification Report** (https://math.mit.edu/~drew/abc/) — independent multi-kernel build logs, SHA-256 export manifests, and `mathlib-identity.txt` closure checks audited in Bundle 27.
- **Lean 4 & Mathlib Contributors / Lean FRO** (`Apache-2.0`, https://github.com/leanprover/lean4, https://github.com/leanprover-community/mathlib4) — proof kernels, `leanchecker`, and Mathlib formalizations referenced in Bundles 04 and 27.
- **Kartik Tandon, Julian Gould, Tanishq Bhatia, Francesca Dominici, Alejandro Ribeiro & Claudio Battiloro — HilbNet** (`MIT`, https://github.com/clabat9/hilbnet, `arXiv:2605.06395`) — orthogonal bundle cellular sheaf Laplacians and Householder-reflection edge transport.
- **Stanford Hazy Research — *Plato's Key*** — closed-form cross-model subspace alignment framework evaluated on CPU in Bundle 27 (Poincaré EM Stack Area 5) and designated as a multimodal baseline contract in Experiment 3.C.
- **Riccardo Grazzi et al.** (`arXiv:2411.12537`, *Unlocking State-Tracking in Linear RNNs Through Negative Eigenvalues*) — $\beta \in [0, 2]$ Householder state-tracking baseline tested and audited in Bundles 26–27.
- **Björn Ottosson — `OKLab` / `OKLCH`** (`MIT` / Public Domain, https://bottosson.github.io/posts/oklab/) — perceptually uniform color space referenced for colorblind-safe chart palettes.
- **Astrophysics Survey & Citizen-Science Authors** — Matías Suazo et al. (2024, Project Hephaistos II, *MNRAS* 531, 695, `arXiv:2405.02927`), Gabriella Contardo & David W. Hogg (2024, `arXiv:2403.18941`), Steven M. Silverberg et al. (2018, Disk Detective), G. Marton et al. (2016, *MNRAS* 458, 3479), A. N. Heinze et al. (2018, *AJ* 156, 241), Xiaodian Chen et al. (2020, *ApJS* 249, 18), and public discovery archive `pharaouk/elg-discoveries` (`ELG-4`), alongside public posts by `@chiefofautism` and `@unbug` whose concrete claims supplied falsification targets in Bundles 06–25 and 27.
- **Statistical & Verification Foundations** — E. B. Wilson (1927), R. A. Fisher (1922), Q. McNemar (1947), I. J. Good & A. M. Turing (1953), S. Holm (1979), R. Rosenthal (1979), and Y. Benjamini & Y. Hochberg (1995).

---

## Public Scientific Archives & Open Benchmarks

- **Astronomical Archives:** ESA Gaia DR3, NASA/IPAC IRSA (AllWISE, CatWISE2020, 2MASS, NEOWISE-R, ZTF DR23, SFD/IRAS), STScI MAST (TESS, Pan-STARRS, JWST GO 8301), DESI Legacy Survey DR10 & unWISE, CDS VizieR / SIMBAD, and NASA/IPAC NED.
- **Public Policy & Regulatory Data:** U.S. National Library of Medicine (`ClinicalTrials.gov` API v2, https://clinicaltrials.gov/api/v2/studies), Centers for Medicare & Medicaid Services (CMS) Medical Loss Ratio (MLR) public filings, and FCC Amateur Radio technical standards (`47 CFR § 97.307`).
- **Evaluation Benchmarks:** GSM8K (`MIT`, https://github.com/openai/grade-school-math), MBPP (`CC-BY-4.0`, https://github.com/google-research/google-research/tree/master/mbpp), MMLU (`MIT`, https://github.com/hendrycks/test), and MMLU-Pro (`Apache-2.0` / `MIT`, https://github.com/TIGER-AI-Lab/MMLU-Pro, https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro).

---

## Major Labs, Large Model Releases & Core Infrastructure

- **Alibaba / Qwen Team** — open-weight models already evaluated in Bundles 26–27 (`Qwen3.5-0.8B`, `Qwen3.5-4B`) and anchored as a verified baseline in Experiment 3.C (`Qwen4-35B-A3B`), alongside pre-registered Experiment 3 targets (`Qwen3.8-27B`, `Qwen3.8-Flash`) specified in Bundle 27 charters.
- **Google / Gemma & Research** — `gemma-4-E4B-it` evaluated in Bundles 26–27; `google-deepmind/formal-conjectures` upstream Lean statement lineage audited in Bundle 27.
- **IBM Research** — *Activated LoRA (`aLoRA`)* (`arXiv:2504.12397`), evaluated in Bundle 26.
- **NVIDIA** — `Qwen3.8-27B-NVFP4` (https://huggingface.co/nvidia/Qwen3.8-27B-NVFP4), NVFP4 quantization format, and CUDA runtime referenced as pre-registered targets and baseline anchors in Bundle 27 charters.
- **DeepSeek** — *Engram* (`arXiv:2601.07372`, https://github.com/deepseek-ai/Engram), scalable lookup-memory lineage informing the Verified Ledger / n-gram memory architecture in Bundle 26–27 charters.
- **OpenAI** — `openai/math` commit `0a7d702ba75db81ba09de7600adeefcd637588c1`, Lean 4 `abc` formalization audited via MIT's public verification logs in Bundle 27.
- **PyTorch, NumPy, Matplotlib & Hugging Face (`tokenizers`, `safetensors`)** (https://github.com/pytorch/pytorch, https://github.com/numpy/numpy, https://github.com/huggingface/tokenizers, https://github.com/huggingface/safetensors) — core open-source scientific Python and ML runtime libraries.

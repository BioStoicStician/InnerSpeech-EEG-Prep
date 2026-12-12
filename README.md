# InnerSpeech-EEG-Prep — BIDS Inner Speech EEG Epoch & Paradigm Preprocessing Pipeline

[![License: MIT](https://img.shields.io/badge/License-MIT-teal.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![MNE-Python](https://img.shields.io/badge/EEG-MNE--Python-indigo.svg)](https://mne.tools/)

**InnerSpeech-EEG-Prep** is a configurable Python CLI and OOP preprocessing pipeline for the **Thinking Out Loud / Inner Speech** BIDS EEG dataset (Nieto et al., *Scientific Data* 2022, DOI: [10.1038/s41597-022-01147-2](https://doi.org/10.1038/s41597-022-01147-2)). It reads MNE epoch files (`*eeg-epo.fif`), handles absent runs cleanly, exports channel metadata, and organizes epochs into ML-ready NumPy tensors (`.npy`) split across 3 speech paradigms (**Pronounced**, **Inner**, **Visualized**) and 4 directional classes (`up`, `down`, `right`, `left`).

> **Free to Use:** Released under the [MIT License](LICENSE) — free to use, modify, and distribute.

---

## Output Layout

```text
<save_dir>/sub-03/ses-02/
├── ch_list_subject_03_session_02.txt
├── pronounce/  (up.npy, down.npy, right.npy, left.npy)
├── inner/      (up.npy, down.npy, right.npy, left.npy)
└── visual/     (up.npy, down.npy, right.npy, left.npy)
```

## Installation

```bash
pip install -e .
```

## Usage

**1. Generate a starter JSON configuration:**
```bash
innerspeechprep init-config -o sub03_ses02.json
```

**2. Run from CLI flags or JSON config:**
```bash
innerspeechprep run \
  --read-dir /path/to/data_inner_speech/derivatives \
  --save-dir /path/to/processed_inner_speech \
  --subject 03 \
  --session 02
```
Or with custom run counts / absent runs:
```bash
innerspeechprep run --config sub03_ses02.json
```

## License

MIT License — free to use, modify, and redistribute. See [LICENSE](LICENSE).

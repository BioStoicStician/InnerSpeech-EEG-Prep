import os
from operator import add
import numpy as np


class Inner_Speech_Preprocessor_Class:
    """Separates BIDS Inner Speech MNE epochs (.fif) into paradigm x directional-class .npy tensors."""

    PARADIGMS = ("pronounce", "inner", "visual")

    def __init__(self, config_dict):
        self.config = dict(config_dict)
        self.subject = str(self.config["subject"])
        self.session = str(self.config["session"])
        self.read_parent_dir = os.path.abspath(
            os.path.expanduser(self.config["read_parent_dir_location"])
        )
        self.save_parent_dir = os.path.abspath(
            os.path.expanduser(self.config["save_parent_dir_location"])
        )
        self.read_type = self.config.get("read_type", "eeg-epo.fif")
        self.class_names = list(self.config.get("class_names", ["up", "down", "right", "left"]))
        self.absent_run_index = set(self.config.get("absent_run_index", []))
        self.run_counts = self.config["run_counts"]
        self.ch_list_key = self.config.get("ch_list_key", "ch_names")

    def get_read_dir(self):
        return os.path.join(self.read_parent_dir, f"sub-{self.subject}", f"ses-{self.session}")

    def get_write_dir(self):
        return os.path.join(self.save_parent_dir, f"sub-{self.subject}", f"ses-{self.session}")

    def make_write_dirs(self):
        for paradigm_local in self.PARADIGMS:
            os.makedirs(os.path.join(self.get_write_dir(), paradigm_local), exist_ok=True)

    def _find_fif_file(self):
        read_dir = self.get_read_dir()
        if not os.path.isdir(read_dir):
            raise FileNotFoundError(f"Subject/session directory not found: {read_dir}")
        for fname in sorted(os.listdir(read_dir)):
            if self.read_type in fname and not fname.startswith("."):
                return os.path.join(read_dir, fname)
        raise FileNotFoundError(f"No file matching '{self.read_type}' found in {read_dir}")

    def save_channel_list(self, fif_path):
        import mne
        info_local = mne.io.read_info(fif_path)
        ch_names = list(info_local[self.ch_list_key])
        out_path = os.path.join(
            self.get_write_dir(),
            f"ch_list_subject_{self.subject}_session_{self.session}.txt",
        )
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(ch_names) + "\n")
        print(f"  [InnerSpeech-EEG-Prep] Saved {len(ch_names)} channel names -> {out_path}")
        return out_path

    def separate_runs(self, raw_epochs_np):
        """Slice concatenated epoch tensor into per-run arrays and drop absent runs."""
        run_keys = sorted(self.run_counts.keys(), key=lambda k: int(k.split("_")[-1]))
        run_arrays = []
        active_run_keys = []
        cursor = 0

        for idx, run_key in enumerate(run_keys):
            n_samples = sum(self.run_counts[run_key])
            chunk = raw_epochs_np[cursor : cursor + n_samples]
            cursor += n_samples
            if idx in self.absent_run_index:
                print(f"  [SKIP] Absent run index {idx} ({run_key})")
                continue
            print(f"  [RUN] {run_key}: {n_samples} epochs -> shape {chunk.shape}")
            run_arrays.append(chunk)
            active_run_keys.append(run_key)

        return run_arrays, active_run_keys

    def split_class_by_paradigm(self, run_arrays, active_run_keys, class_index):
        """Extract all epochs for one directional class and split into pronounce/inner/visual."""
        per_run_class = []
        for run_arr, run_key in zip(run_arrays, active_run_keys):
            counts = self.run_counts[run_key]
            start_idx = sum(counts[:class_index])
            end_idx = sum(counts[: class_index + 1])
            per_run_class.append(run_arr[start_idx:end_idx])

        stacked = np.vstack(per_run_class)

        run_seq = self.config.get(
            "run_sequence", ["pronounce", "inner", "inner", "visual", "visual"]
        )
        paradigm_counts = {p: 0 for p in self.PARADIGMS}
        for run_key in active_run_keys:
            run_idx = int(run_key.split("_")[-1]) - 1
            paradigm_name = run_seq[run_idx]
            paradigm_counts[paradigm_name] += self.run_counts[run_key][class_index]

        p_end = paradigm_counts["pronounce"]
        i_end = p_end + paradigm_counts["inner"]
        v_end = i_end + paradigm_counts["visual"]

        return {
            "pronounce": stacked[0:p_end],
            "inner": stacked[p_end:i_end],
            "visual": stacked[i_end:v_end],
        }

    def run_on_array(self, raw_epochs_np):
        """Run splitting and export directly on an in-memory NumPy epoch array (also useful for testing)."""
        self.make_write_dirs()
        run_arrays, active_run_keys = self.separate_runs(raw_epochs_np)

        saved_files = []
        for class_idx, class_name in enumerate(self.class_names):
            print(f"\n  [CLASS] {class_name.upper()} (index {class_idx})")
            paradigm_arrays = self.split_class_by_paradigm(run_arrays, active_run_keys, class_idx)
            for paradigm_name, arr in paradigm_arrays.items():
                out_path = os.path.join(self.get_write_dir(), paradigm_name, f"{class_name}.npy")
                np.save(out_path, arr)
                print(f"    Saved {paradigm_name}/{class_name}.npy  shape={arr.shape}")
                saved_files.append(out_path)

        return saved_files

    def make_single_session_single_subject(self):
        """Load the MNE .fif epochs file once, save channel metadata, and export all 12 class tensors."""
        import mne

        self.make_write_dirs()
        fif_path = self._find_fif_file()
        print(f"[InnerSpeech-EEG-Prep] Reading {fif_path}")
        self.save_channel_list(fif_path)

        epochs = mne.read_epochs(fif_path, verbose="WARNING")
        raw_epochs_np = epochs.get_data()
        return self.run_on_array(raw_epochs_np)

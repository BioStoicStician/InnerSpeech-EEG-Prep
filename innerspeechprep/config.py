import json
import os


def default_config():
    """Return a clean default configuration template for a single subject/session."""
    return {
        "subject": "01",
        "session": "01",
        "read_parent_dir_location": "",
        "save_parent_dir_location": "",
        "read_type": "eeg-epo.fif",
        "run_sequence": ["pronounce", "inner", "inner", "visual", "visual"],
        "run_counts": {
            "run_1": [10, 10, 10, 10],
            "run_2": [10, 10, 10, 10],
            "run_3": [10, 10, 10, 10],
            "run_4": [10, 10, 10, 10],
            "run_5": [10, 10, 10, 10],
        },
        "absent_run_index": [],
        "class_names": ["up", "down", "right", "left"],
        "ch_list_key": "ch_names",
    }


def load_config(json_path):
    """Load and merge a JSON config file with defaults."""
    cfg = default_config()
    with open(os.path.abspath(os.path.expanduser(json_path)), "r", encoding="utf-8") as fh:
        user_cfg = json.load(fh)
    cfg.update(user_cfg)
    return cfg

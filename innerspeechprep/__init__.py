"""InnerSpeech-EEG-Prep: BIDS Inner Speech EEG epoch & paradigm preprocessing pipeline."""

from innerspeechprep.config import default_config, load_config
from innerspeechprep.preprocessor_class import Inner_Speech_Preprocessor_Class

__all__ = [
    "Inner_Speech_Preprocessor_Class",
    "default_config",
    "load_config",
]

__version__ = "1.0.0"

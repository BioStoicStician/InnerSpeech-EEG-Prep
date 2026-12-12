import argparse
import json
import sys
from innerspeechprep import __version__
from innerspeechprep.config import default_config, load_config
from innerspeechprep.preprocessor_class import Inner_Speech_Preprocessor_Class


def build_parser():
    parser = argparse.ArgumentParser(
        prog="innerspeechprep",
        description="InnerSpeech-EEG-Prep: BIDS Inner Speech EEG epoch & paradigm preprocessing pipeline.",
    )
    parser.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")

    subparsers = parser.add_subparsers(dest="command", required=True)

    p_run = subparsers.add_parser("run", help="Process a subject/session from CLI flags or JSON config.")
    p_run.add_argument("--config", default=None, help="Path to JSON configuration file.")
    p_run.add_argument("--read-dir", default=None, help="Root derivatives directory containing sub-XX/ses-YY/.")
    p_run.add_argument("--save-dir", default=None, help="Output root directory for .npy paradigm tensors.")
    p_run.add_argument("--subject", default=None, help="Subject ID (e.g. '03').")
    p_run.add_argument("--session", default=None, help="Session ID (e.g. '02').")

    p_tmpl = subparsers.add_parser("init-config", help="Write a starter JSON configuration file.")
    p_tmpl.add_argument("-o", "--output", default="inner_speech_config.json", help="Destination JSON file path.")

    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)

    if args.command == "init-config":
        with open(args.output, "w", encoding="utf-8") as fh:
            json.dump(default_config(), fh, indent=2)
            fh.write("\n")
        print(f"[InnerSpeech-EEG-Prep] Wrote starter config to {args.output}")
        sys.exit(0)

    cfg = load_config(args.config) if args.config else default_config()
    if args.read_dir:
        cfg["read_parent_dir_location"] = args.read_dir
    if args.save_dir:
        cfg["save_parent_dir_location"] = args.save_dir
    if args.subject:
        cfg["subject"] = args.subject
    if args.session:
        cfg["session"] = args.session

    if not cfg["read_parent_dir_location"] or not cfg["save_parent_dir_location"]:
        print("[ERROR] Both --read-dir and --save-dir (or a --config JSON) are required.", file=sys.stderr)
        sys.exit(1)

    processor = Inner_Speech_Preprocessor_Class(cfg)
    processor.make_single_session_single_subject()
    sys.exit(0)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3.11
"""Ask the operator through TeleKlaus without starting Claude."""
import argparse
import json
from pathlib import Path
import re
import sys
import time
from urllib.error import URLError
from uuid import uuid4

from tk_claude import Failure, POLL_SECONDS, call, load_environment


def duration(value):
    match = re.fullmatch(r"([1-9][0-9]*)([smh]?)", value)
    if not match:
        raise argparse.ArgumentTypeError("Wartezeit als positive Zahl mit s, m oder h angeben.")
    amount, unit = match.groups()
    return int(amount) * {"": 1, "s": 1, "m": 60, "h": 3600}[unit]


def ask(name, wait, prompts):
    session = str(uuid4())
    path = f"/sessions/{session}"
    deadline = time.time() + wait
    batch = {"id": str(uuid4()), "summary": name[:160],
             "questions": [{"id": str(uuid4()), "prompt": prompt} for prompt in prompts]}
    call("/sessions/upsert", {"id": session, "project": name[:160], "mode": "autonomous"}, deadline)
    failed = False
    try:
        call(path + "/batches", batch, deadline)
        while time.time() < deadline:
            decisions = call(path + "/decisions", None, deadline)
            decision = next((item for item in decisions if item["batch"] == batch["id"]), None)
            if decision is not None:
                answers = {item["question_id"]: item for item in decision["answers"]}
                if set(answers) != {question["id"] for question in batch["questions"]}:
                    raise Failure("Der Dispatcher lieferte Antworten für andere Fragen.")
                result = [answers[question["id"]] for question in batch["questions"]]
                call(path + f"/decisions/{decision['id']}/ack", {}, max(deadline, time.time() + 15))
                return result
            time.sleep(max(0, min(POLL_SECONDS, deadline - time.time())))
        raise Failure("Zeitüberschreitung beim Warten auf eine Antwort.", 3)
    except BaseException:
        failed = True
        raise
    finally:
        try:
            call(path + "/close", {}, time.time() + 15)
        except Failure as error:
            if not failed:
                raise
            print(f"tk-ask: Sitzung konnte nicht geschlossen werden: {error}", file=sys.stderr)


class AskParser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(1, f"tk-ask: {message}\n")


def main(argv=None):
    parser = AskParser(description=__doc__)
    parser.add_argument("--name", default=Path.cwd().name or "TeleKlaus")
    parser.add_argument("--wait", type=duration, default="30m")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("questions", nargs="+")
    args = parser.parse_args(argv)
    try:
        if not args.name.strip() or len(args.questions) > 20 or any(
            not question.strip() or len(question) > 2000 for question in args.questions
        ):
            raise Failure("Einen Namen und 1 bis 20 Fragen mit je höchstens 2000 Zeichen angeben.")
        load_environment()
        answers = ask(args.name, args.wait, args.questions)
        if args.json:
            print(json.dumps(answers, ensure_ascii=False))
        else:
            for answer in answers:
                value = {"approve": "Ja", "decline": "Nein"}.get(answer["action"], answer["text"])
                print(" ".join(value.splitlines()))
        return 0
    except Failure as error:
        print(f"tk-ask: {error}", file=sys.stderr)
        return error.code
    except (OSError, URLError) as error:
        print(f"tk-ask: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

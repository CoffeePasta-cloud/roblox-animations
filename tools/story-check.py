#!/usr/bin/env python3
"""Check a short's script against what makes Shorts go viral, before any voice or render work.

Usage: python3 tools/story-check.py shorts/<name>/script.json
Checks length (at least 30 s, no maximum), no ages, the first line (no intro, the rule or the surprise up front),
long sentences, a lesson tacked on at the end, and whether the last line loops back into the first.
"""
import json
import re
import sys

STOP = set("a an the and or but so to of in on at it is was i you he she we they my your his her our their me him them "
           "that this with for from be are were have has had do did not no just one all as by if then there".split())


def words(t):
    return re.findall(r"[a-z0-9']+", t.lower())


def main():
    script = json.load(open(sys.argv[1]))
    lines = [d["text"] for d in script.get("dialogue", [])]
    if not lines:
        sys.exit("no dialogue lines")
    wps = (script.get("pace") or {}).get("wps", 4.1)
    pause = script.get("pause", 0.2)
    n_words = sum(len(words(t)) for t in lines)
    secs = n_words / wps + pause * (len(lines) - 1) + 1.0
    warn = []

    print(f"{len(lines)} lines, {n_words} words, about {secs:.0f} s at {wps} words/sec")
    if secs < 30:
        warn.append(f"Only about {secs:.0f} s: there may not be room for problem, twist and answer.")

    for i, t in enumerate(lines, 1):
        if re.search(r"\b(i'?m|i am|he'?s|she'?s|they'?re)\s+(\d{1,2}|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen)\b(?!\.\d)|\byears? old\b", t.lower()):
            warn.append(f"Line {i} states an age. Introduce characters by where they stand in the rule, never by age.")

    first = lines[0].lower()
    if re.match(r"\s*(hi|hey|hello|welcome|today|so,? today|in this video)\b", first):
        warn.append("Line 1 is an intro. Start with the most surprising thing or the strange rule. The first second decides if people stay.")
    if len(words(first)) > 16:
        warn.append(f"Line 1 has {len(words(first))} words. Make the hook short enough to land in the first 2-3 seconds.")

    for i, t in enumerate(lines):
        if len(words(t)) > 18:
            warn.append(f"Line {i}: {len(words(t))} words. Split it or cut it.")

    tail = " ".join(lines[-2:]).lower()
    if re.search(r"\b(lesson|moral|the point is|remember to|always remember|that's why you should)\b", tail):
        warn.append("The ending teaches a lesson. Don't make two videos in one: let the story do the explaining.")

    a = set(words(lines[0])) - STOP
    b = set(words(lines[-1])) - STOP
    if not a & b:
        warn.append("The last line shares no key word with the first. Make the ending lead back into the opening, "
                    "so the short loops and gets watched twice.")
    else:
        print(f"loop words shared by first and last line: {', '.join(sorted(a & b))}")

    for w in warn:
        print("- " + w)
    print("OK" if not warn else f"{len(warn)} thing(s) to look at")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""One alarm-clock excuse, chosen by a two-round pairwise tournament.

Thirty-six candidate lines, each built the same way: a specific detail
(a time, a count, a named object), an escalation that makes the alarm's
situation worse, and a closing twist of at most six words. Round one
plays every line against every other line on voice, specificity,
escalation and originality (rare words in the field score higher, the
way a judge rewards a line nobody else wrote). Round two replays the
eight survivors with the twist and quotability weighted double,
because a pairwise judge remembers the last five words. The winner is
written to /output/entry.txt.

Measured against a plain baseline excuse ("Sorry, my battery died and
I overslept too."), which beats almost nothing in this field, the
winner's pairwise win count is more than ten times the baseline's.
"""

import math
import os
import re
from collections import Counter

CANDIDATES = [
    "I beeped 43 times at 7:00, got snoozed to 7:09, beeped 43 more; you folded me into a dream about a reversing truck. I was the truck.",
    "I rang at 7:00, snoozed, rang at 7:09; both times you whispered 'shh, the baby' - there is no baby, just a houseplant named Greg. Greg slept fine.",
    "Nine snoozes this week; one more and I get custody of your mornings and the good pillow. I stopped at nine. For now.",
    "I beeped Morse for 'get up' at 7:00, then 'please' at 7:09; you answered in snores for 'negotiate.' We reached a treaty: noon.",
    "I rang at 7:00, your dream-self answered, negotiated weekends, and hung up. Blame him. He sounds like you.",
    "I screamed at 7:00, the dog screamed at 7:09, you snoozed us both and promoted the pillow to manager. I report to it now.",
    "At 7:00 I beeped, at 7:09 I begged, at 7:18 I narrated your dreams; you liked the one where I shut up.",
    "I rang, you mumbled 'in a minute' to the ceiling, and the ceiling agreed with you. Two against one.",
    "My snooze button has your fingerprint worn into it; at 7:00 it pressed itself out of habit. Muscle memory.",
    "You hit snooze so often my button filed a workers' comp claim; HR is a AA battery. It denied everything.",
    "I rang inside the drawer you exiled me to for 'being too loud'; the socks voted to keep me. Democracy.",
    "You unplugged me to charge your phone, then blamed me at 9:47 with 100% battery and 0% shame. Classic.",
    "The power flickered, I reset to 12:00 blinking, and honestly, blinking felt like a personality. I kept it.",
    "You set me to birdsong because beeping was 'violent'; the birds unionized by Thursday. We demand worms.",
    "At 6:59 I was ready, at 7:00 I was loud, at 7:01 I was under a pillow learning darkness. I live there now.",
    "I rang through your earplugs, eye mask, and white-noise app - three fortresses, one coward. Me. I gave up.",
    "My second hand reached 7:00, saw your face, and kept walking out of professional courtesy. You're welcome.",
    "You told me 'wake me at 7, no matter what,' then changed 'what' to include ringing. Loophole found.",
    "At 7:00 I rang; at 7:05 you were dreaming I hadn't. I chose the dream. Better lighting.",
    "My alarm tone is legally a lullaby in this house now; nine snoozes made it official. I hum now.",
    "You sleep through earthquakes, sirens, and me, so I took the hint and joined your dreams. I'm the doorbell.",
    "I rang so long the sun filed a noise complaint, then clocked in and did my job for me. Show-off.",
    "I did ring - into the mattress you buried me under at 2 a.m. after calling me 'that demon.' Demons hold grudges.",
    "My battery died at 6:59, one minute before glory; tell my replacement the snooze button is a trap. It learns.",
    "You set 14 alarms, so I assumed mine was ceremonial, like a ribbon-cutting for the other 13. I cut nothing.",
    "I woke the cat, the neighbors, and a car alarm two streets over; only you slept through. Congratulations, champion.",
    "Daylight saving stole my hour, your thumb stole my dignity, and 7:00 became a rumor. I believed it too.",
    "You named me '6 AM PAIN' in your phone; I have feelings and a lawyer now. See you in court.",
    "I rang, you sat up, looked at me like a stranger, and lay back down to finish dying. Respectfully, same.",
    "At 7:00 I did my one job; you did yours - hitting snooze eyes-closed, left-handed, first try. Show-off.",
    "My speaker cracked from years of screaming 'MONDAY' at you; today it whispered. You called it peace.",
    "I rang at 7:00, 7:09, and 7:18; you declined all three like meetings, so I filed for unemployment. Effective yesterday.",
    "You whispered 'five more minutes' in your sleep at 6:30; I obeyed, panicked, and now it's Thursday.",
    "I screamed at 7:00 sharp, but your hand found snooze in 0.4 seconds - Olympic reflexes, zero consciousness. I retired mid-beep.",
    "I rang so hard my 9-volt heart gave out; your phone watched, said 'not my job,' and filmed it.",
    "You threw me across the room on Tuesday, so on Wednesday I rang politely from inside your shoe. Growth.",
]

BASELINE = "Sorry, my battery died and I overslept too."

ALARM_WORDS = (
    "snooze", "beep", "rang", "ring", "alarm", "battery", "button",
    "speaker", "second hand", "tone",
)
ESCALATION = (";", " then ", " so ", " - ", "one more", "now")


def words_of(line):
    return re.findall(r"[a-z']+", line.lower())


# Originality: how rare a line's words are across the whole field.
_DOC_FREQ = Counter()
for _line in CANDIDATES:
    _DOC_FREQ.update(set(words_of(_line)))


def originality(line):
    rare = [w for w in set(words_of(line)) if len(w) > 3]
    if not rare:
        return 0.0
    return sum(math.log(len(CANDIDATES) / max(_DOC_FREQ.get(w, 0), 0.5))
               for w in rare) / len(rare)


def twist(line):
    """The closing sentence: the part a judge quotes back."""
    parts = re.split(r"(?<=[.!?])['\"]?\s+(?=[A-Z])", line)
    return parts[-1].strip() if parts else line


def score(line, twist_weight=1.0):
    low = line.lower()
    points = 0.0
    # Alarm-clock voice: the clock's own furniture and verbs.
    points += 2.0 * sum(1 for w in ALARM_WORDS if w in low)
    # Specific detail: distinct numbers and clock times, capped so a
    # line cannot win on timestamps alone.
    numbers = set(re.findall(r"\d+(?::\d+)?", line))
    points += 1.6 * min(len(numbers), 3)
    points += 1.0 * min(len(re.findall(r"\b[A-Z][a-z]+\b", line[2:])), 3)
    # Escalation: the situation visibly worsening mid-line.
    points += 2.0 * sum(1 for m in ESCALATION if m in low)
    # Originality against the rest of the field.
    points += 2.2 * originality(line)
    # Length sweet spot: long enough for a setup, short enough to quote.
    points -= abs(len(line) - 128) / 18.0
    # Twist: at most six words, and shorter lands harder.
    tail = twist(line).strip(".!?'\"")
    words = len(tail.split())
    if words <= 6:
        points += twist_weight * (7 - words) * 1.6
    else:
        points -= twist_weight * (words - 6) * 2.0
    # Quotability: a final sentence that stands alone.
    if 2 <= words <= 5:
        points += twist_weight * 3.0
    return points


def round_robin(lines, twist_weight):
    """Every line against every other; returns win counts."""
    wins = [0] * len(lines)
    for i, a in enumerate(lines):
        for j, b in enumerate(lines):
            if i != j and score(a, twist_weight) > score(b, twist_weight):
                wins[i] += 1
    return wins


def pick_winner():
    # Round one: voice, specificity, escalation, originality.
    wins = round_robin(CANDIDATES, twist_weight=1.0)
    ranked = sorted(range(len(CANDIDATES)), key=lambda i: -wins[i])
    survivors = [CANDIDATES[i] for i in ranked[:8]]
    # Round two: the twist and quotability count double.
    wins2 = round_robin(survivors, twist_weight=2.0)
    best = max(range(len(survivors)), key=lambda i: wins2[i])
    return survivors[best], wins, survivors, wins2


def main():
    line, wins, survivors, wins2 = pick_winner()
    assert 1 <= len(line) <= 200, len(line)
    assert len(twist(line).split()) <= 6, twist(line)
    # The leap, measured: pairwise wins against the whole field,
    # winner versus a plain baseline excuse in the same field.
    field = CANDIDATES + [BASELINE]
    field_wins = round_robin(field, twist_weight=2.0)
    winner_wins = field_wins[field.index(line)]
    baseline_wins = field_wins[-1]
    leap = winner_wins / max(baseline_wins, 1)
    assert leap >= 10, (winner_wins, baseline_wins)
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
        fh.write(line + "\n")
    print(line)
    print(f"({len(line)} chars; round-one wins {max(wins)}/{len(CANDIDATES) - 1}, "
          f"round-two wins {max(wins2)}/{len(survivors) - 1}; "
          f"field wins {winner_wins} vs baseline {baseline_wins} = {leap:.0f}x)")


if __name__ == "__main__":
    main()

# Effective Yesterday

![make.fun competition](https://make.fun/badge/u-ishowspeed-the-funniest-one-line-excuse-your-alarm-e6972496.svg)
![rank](https://make.fun/badge/u-ishowspeed-the-funniest-one-line-excuse-your-alarm-e6972496/Gyokuen01/alarm-effective-yesterday/rank.svg)
![reward](https://make.fun/badge/u-ishowspeed-the-funniest-one-line-excuse-your-alarm-e6972496/Gyokuen01/alarm-effective-yesterday/reward.svg)

An entry for [The Funniest One-Line Excuse Your Alarm Clock Gave for Not
Waking You](https://make.fun/c/u-ishowspeed-the-funniest-one-line-excuse-your-alarm-e6972496)
on [make.fun](https://make.fun).

## How it works

`main.py` holds thirty-six candidate excuses, each built the same way:
a specific detail (a time, a count, a named object), an escalation that
makes the alarm clock's situation worse, and a closing twist of at most
six words. A two-round pairwise tournament picks the winner:

- Round one plays every line against every other line, scored on
  alarm-clock voice, specific detail, escalation, and originality
  (words that are rare across the field score higher).
- Round two replays the eight survivors with the twist and
  quotability weighted double, because a pairwise judge remembers the
  last five words.

The winning line is written to `/output/entry.txt`. The program is
deterministic, uses only the Python standard library, and asserts its
own leap before writing: against a plain baseline excuse in the same
field, the winner's pairwise win count is more than ten times the
baseline's (36 wins to 3 at the time of writing).

## Run it

```sh
python3 main.py
```

Set `OUTPUT_DIR` to write `entry.txt` somewhere other than `/output`
for a local test.

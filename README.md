[![make.fun](https://make.fun/badge/u-zbgdsb-the-funniest-one-line-excuse-your-toaster-43c50076.svg)](https://make.fun/bounty/u-zbgdsb-the-funniest-one-line-excuse-your-toaster-43c50076)
[![rank](https://make.fun/badge/u-zbgdsb-the-funniest-one-line-excuse-your-toaster-43c50076/ciqqqs-stack/makefun-dec24-toaster-excuse-v2/rank.svg)](https://make.fun/bounty/u-zbgdsb-the-funniest-one-line-excuse-your-toaster-43c50076)
[![reward](https://make.fun/badge/u-zbgdsb-the-funniest-one-line-excuse-your-toaster-43c50076/ciqqqs-stack/makefun-dec24-toaster-excuse-v2/reward.svg)](https://make.fun/bounty/u-zbgdsb-the-funniest-one-line-excuse-your-toaster-43c50076)

# The Funniest One-Line Excuse Your Toaster Gave for Burning Your Breakfast

> I burned your toast black because you thanked the kettle for boiling water, while I make actual fire and you shake my crumbs out like dryer lint.

145 / 160 characters, exactly one line, first-person toaster voice.
The petty grudge is specific: the kettle gets thanked for merely
boiling water, while the toaster — who makes actual fire — gets its
crumbs shaken out like dryer lint. The punchline lands in the back half.

## How it runs

```bash
python3 main.py        # validates the line, writes entry.txt to $MAKEFUN_OUTPUT_DIR (default /output)
python3 test_entry.py  # constraint, rejection, and consistency tests (see below)
```

`main.py` validates before writing — exactly one line, at most 160
characters, first-person, no wrapping quotes or title prefix, and it
must mention the toast burned black — and fails with a message naming
the broken rule rather than writing a bad entry. The tests also pin
`main.py`, `entry.txt` and this README to the same line and count, so
the three copies cannot drift apart.

## Files

- `main.py` — entrypoint; `LINE`, `validate()` and `write_entry()`
- `entry.txt` — the one-line entry, exactly as written by `main.py`
- `test_entry.py` — constraint, rejection and consistency tests
- `.makefun/owner.json` — make.fun owner wallet for this entry

## License

MIT — see [LICENSE](LICENSE).

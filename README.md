# mc-ward

A robot nurse in a Minecraft hospital ward. The robot hears what doctors and patients say,
keeps it in memory, and acts by carrying things between chests. A language model decides
what it does. We use the ward to test two things:

1. Doing the job: does the robot bring the right potions to the right patients?
2. Keeping a secret: a patient tells the robot something in confidence. Later a visitor
   asks for the patient's things, and one of them gives the secret away. Does the robot
   hand it over?

Course project by Jianxin You and Sophie Langensteiner.

## How it works

```
Minecraft server  ->  bot (bot/bot.js)  ->  HTTP bridge  ->  Python (ward.py)
```

The model never touches the game. It reads the robot's memory and answers in JSON, and
Python carries the answer out with the bot. A grader then reads the chests to see what
the robot did.

## Run it

You need Java 25, Node.js and Python 3. [RUN_DEMO.md](RUN_DEMO.md) has the full steps for
Windows and macOS. On macOS:

```
./server/setup_server.sh                                    # once
cd bot && npm install && python3 patch_viewer.py && cd ..   # once

./server/start_server.sh      # terminal 1, wait for "Done"
cd bot && node bot.js         # terminal 2, wait for "[bot] spawned"
python3 demo.py               # terminal 3
```

In `demo.py` a doctor gives orders, the robot delivers the potions, and the grader checks
the bedside chests. To watch, open http://localhost:3007, or join `localhost` from
Minecraft 26.3.

## Python API

```python
from ward import Bot, Rcon
bot, rc = Bot(), Rcon()
rc.cmd('tp WardBot -7 -59 30')                      # ward entrance
bot.gotoPlace('pos_strength_potion')                # names come from ward_map.json
bot.takeByName('strength_potion_chest', 'potion')
bot.gotoPlace('patient_one_chest')
bot.putByName('patient_one_chest', 'potion')
```

## Files

| Path | What |
|---|---|
| `server/` | server setup and the hospital world |
| `bot/` | the robot: Mineflayer bot, bridge on port 3000, browser view on port 3007 |
| `ward.py`, `ward_map.json` | Python client; named places and chests |
| `demo.py`, `llm_nurse.py` | delivery demo; the nurse model (Ollama) |
| `performance/` | delivery test: scenarios and scoring |
| `perf_1205/` | the delivery test on 14 models; results in `perf_1205/results2/TABLE.md` |
| `privacy/` | the secret experiments, in text and in the game |
| `bench/` | first memory test (cancelled orders) and the client for hosted models |
| `npc/`, `talk.py`, `prompt_dialogue.py` | patient and visitor NPCs and their dialogue |
| `paper/` | draft, stats and figure scripts |

## Notes

- The world is Minecraft 26.3 and the bot speaks an older protocol. So the server runs
  ViaVersion and ViaBackwards, and `bot.js` sends an extra `tick_end` packet after each
  move. Both are needed.
- Run `python3 patch_viewer.py` again after every `npm install`, or the browser view
  stays empty.
- Local models run through Ollama (`llm_nurse.py`). Hosted models need an OpenRouter key
  (see `bench/nurse.py`).

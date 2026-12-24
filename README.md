# Disk Detective

A small local model that answers one kind of question: what is filling this disk?

It runs on a CPU. No API key is needed for the model. Every run is traced with Sentry.

| Version | Prompt | Tools |
| --- | --- | --- |
| v1 | has the current time, to the second | raw listing, file names only |
| v2 | clock removed | same as v1 |
| v3 | same as v2 | totals, counts and sorting done in Python |

The disk is made up. `disk.py` builds it from a fixed seed, so everyone gets the same files. Nothing on your own disk is read.

## Run it

1. Get [llama.cpp](https://github.com/ggml-org/llama.cpp) and a GGUF file of [Qwen3.5-2B](https://huggingface.co/unsloth/Qwen3.5-2B-GGUF) (I used Q4_K_M).
2. Start the server:

       llama-server -m Qwen3.5-2B-Q4_K_M.gguf --port 18431 -c 16384 -np 1 --jinja --reasoning-budget 0

3. Ask the eight questions:

       pip install -r requirements.txt
       set SENTRY_DSN=your-dsn
       python agent.py v1
       python agent.py v3 largest-file

Without `SENTRY_DSN` the spans are saved in `spool/`. Send them later with `python send_spool.py <run>`.

## Files

| File | What it does |
| --- | --- |
| `agent.py` | the loop, with one span per run, model call and tool call |
| `trace_spans.py` | Sentry setup and span helper |
| `tools_v1.py` `tools_v2.py` `tools_v3.py` | the three versions |
| `questions.py` | the questions, with answers computed from the disk |
| `report.py` | totals per run |
| `build_demo.py` | builds the replay page in `docs/` |
| `runs/` | the recorded runs quoted in the post: `v1-b`, `v2-b`, `v3-b`, and `v1-a`, a repeat of version 1 with another number of CPU threads |

MIT license.

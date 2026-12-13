# Timi: the AI agent for Tito Systems

Timi is the AI assistant for **Tito Systems**, founded by **Tito M**. Tito Systems offers AI Automation, AI Agents, Workflow Engineering and Business Systems, and sells AI tools, automation templates and business software.

Built by following *The Complete Guide to Build Advanced AI Agents*: uv, LangChain v1, Claude, Chroma RAG, multi-agent patterns, LiveKit voice and Twilio phone calls.

```
text-agent/    Parts 2-5 and 7: chat agent, tools, memory, RAG, multi-agent, tests, web API
voice-agent/   Part 6: voice agent, web Call button, phone (Twilio SIP), outbound calls
```

## 1. One-time setup

1. Install uv (book Part One):
   - Windows: `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`
   - Mac/Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
2. Get a Claude API key at console.anthropic.com (API Keys) and add a little credit.
3. In `text-agent/`, copy `.env.example` to `.env` and put your key in it. Set `NAIRA_PER_DOLLAR` to today's rate.
4. Install everything:
   ```
   cd text-agent
   uv sync
   ```

## 2. Teach Timi about Tito Systems (RAG)

Timi's knowledge lives in `text-agent/documents/`. Edit `tito-systems-handbook.txt`, or drop in more `.txt` or `.pdf` files. **Fill in the missing facts:** prices, opening hours, address, payment methods, refund policy and delivery timelines. Until you do, Timi says she is not sure and offers a follow-up from Tito M. She never makes them up.

After every change to the documents:
```
uv run index.py
uv run search.py "What services do you offer?"   # check what comes back
```
The first run downloads a small embedding model (about 70 MB). After that it works offline.

## 3. Run the text agent

| Command | Book part | What it does |
|---|---|---|
| `uv run p2_first_call.py` | 2 | First call to Claude |
| `uv run p2_chat_memory.py` | 2 | Streaming chat that remembers (a hand-kept list) |
| `uv run p2_structured_inquiry.py` | 2 | Turns a messy client message into a clean `Inquiry` object |
| `uv run chat.py` | 3-4 | **The full Timi**: tools, handbook search, memory, call limit, approval before saving a lead |
| `uv run front_desk.py "your question"` | 5 | Timi routes to a knowledge expert and a solutions architect |
| `uv run pipeline.py "topic"` | 5 | Planner, then writer: a LinkedIn post for Tito M |
| `uv run debate.py "task"` | 5 | Writer and strict critic, up to 3 rounds |
| `uv run test_timi.py` | 7 | Regression tests. Run after every prompt or tool change |
| `uv run uvicorn api:app --port 8000` | 7 | Timi as a web service (`POST /chat`) |

Timi's tools: `search_knowledge` (handbook), `get_time`, `calculate`, `convert_currency` (NGN/USD) and `request_consultation`. In `chat.py`, `request_consultation` saves the lead to `leads.csv` only after **you approve it**.

Try the web API:
```
curl -X POST localhost:8000/chat -H "Content-Type: application/json" \
  -d '{"thread_id": "aisha", "message": "What does Tito Systems do?"}'
```

Guardrails built in: a call limit of 8 model calls per question, summarising of long chats with a cheaper model, a 4000-character input limit, handbook-only answers for company facts, an on-topic rule, approval before saving leads in the terminal, and a polite error instead of a stack trace in the API.

## 4. Voice, web call and phone (Part Six)

Needs a LiveKit Cloud account (free tier) and, for phone calls, a Twilio account.

```
cd voice-agent
uv sync
lk cloud auth            # link the LiveKit CLI to your project
lk app env -w            # writes .env.local; then add ANTHROPIC_API_KEY (see .env.local.example)
uv run agent.py download-files
uv run agent.py console  # talk to Timi in your terminal
```

**Web Call button.** Run two terminals:
```
uv run agent.py dev
uv run uvicorn server:app --port 8000
```
Then open http://localhost:8000 and press Call.

**Phone (incoming).**
1. In Twilio, buy a number with Voice. Under Elastic SIP Trunking, create a trunk and set its Origination URI to your LiveKit SIP URI (LiveKit dashboard, Settings, Project) with `;transport=tcp` added to the end. Attach the number to the trunk.
2. Put your number in `sip/inbound-trunk.json`, then run:
   ```
   lk sip inbound create sip/inbound-trunk.json
   lk sip dispatch create sip/dispatch-rule.json
   ```
3. With `uv run agent.py dev` running, call your number. Timi answers.

**Phone (outgoing).**
1. In Twilio, open the trunk's Termination tab and add a credential list.
2. Fill in `sip/outbound-trunk.json`, then run:
   ```
   lk sip outbound create sip/outbound-trunk.json --auth-user <user> --auth-pass "<password>"
   ```
   Put the printed `ST_...` id in `.env.local` as `SIP_OUTBOUND_TRUNK_ID`.
3. Run `uv run outbound.py dev`, then:
   ```
   lk dispatch create --agent-name timi-outbound --room followup-1 \
     --metadata '{"phone_number": "+234XXXXXXXXXX", "reason": "follow up on their enquiry"}'
   ```

Note: with this LiveKit version, one server runs one agent type. So answering calls (`agent.py`, agent name `timi`) and placing calls (`outbound.py`, agent name `timi-outbound`) are two separate processes.

## 5. Deploy (Part Seven)

- **Text agent:** `text-agent/Dockerfile` builds the index and runs the API. Deploy it to Railway, Render or Fly, and set `ANTHROPIC_API_KEY` and `NAIRA_PER_DOLLAR` in the platform's secrets screen. Never put `.env` in an image.
- **Voice agent:** run `lk agent create` from `voice-agent/`. It loads secrets from `.env.local`. Afterwards, stop the copy running in your terminal.
- **Tracing:** add the `LANGSMITH_*` lines from `.env.example` to see every model call and tool call.

## Launch checklist

- [ ] `.env` and `.env.local` are not committed (both are in `.gitignore`)
- [ ] A monthly spending cap is set in the Anthropic console
- [ ] The handbook has real prices, hours and policies, or Timi correctly says "not sure"
- [ ] `uv run test_timi.py` passes
- [ ] You have called the phone number from someone else's phone in a noisy place
- [ ] You review `leads.csv` regularly

## Models

All agents use `claude-opus-5-5`. Long-chat summaries use `claude-haiku-5-5`. To change them, set `TIMI_MODEL` / `TIMI_SMALL_MODEL` in `.env`, or `TIMI_VOICE_MODEL` in `.env.local` (`claude-sonnet-5-5` makes the voice agent faster).

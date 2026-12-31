# incident-agent

An agent-discoverable production-incident knowledge base by
[Abdullah Bin Amin](https://abdullahbinamin.dev), DevOps Engineer, Lahore.
Built for the **Open Agentic Web Challenge** (Devpost).

Real production-incident patterns from my published Production Incident
series (#001–#007), structured so AI agents can discover and query them
without scraping prose: symptom, likely cause, and first checks for each.

## Live site

**https://abdullahbinamin.github.io/incident-agent/**

## How agents discover and use it

1. Fetch the discovery manifest:
   `GET https://abdullahbinamin.github.io/incident-agent/.well-known/agent.json`
   — name, description, and every capability with its URL.
2. List all incidents:
   `GET https://abdullahbinamin.github.io/incident-agent/api/incidents.json`
3. Get one incident:
   `GET https://abdullahbinamin.github.io/incident-agent/api/incidents/006.json`
4. Keyword search: fetch
   `GET https://abdullahbinamin.github.io/incident-agent/api/search-index.json`
   (keyword → incident ids), then fetch the matching incident JSON.
   Humans can use https://abdullahbinamin.github.io/incident-agent/search.html?q=connections

Each incident object: `id`, `title`, `symptom`, `likely_cause`,
`first_checks[]`, and `source` (link to the full published article).

## Run the dynamic version locally

`incident_agent.py` is the original single-file Python server
(standard library only, no installs):

```
python3 incident_agent.py        # http://localhost:8000  (or PORT=xxxx)
```

Routes: `/`, `/.well-known/agent.json`, `/api/incidents`,
`/api/incidents/006`, `/api/search?q=connections`.

The public site is a static GitHub Pages mirror of the same data, so it
stays up with no server to run.

## What's inside

- `index.html` — human page: ask-the-agent chat plus live search
- `agent-manifest.json` — site manifest: networks, front agent, definition location
- `incident-agent.network.json` — resolved agent-network definition (JSON)
- `runtime.js` — browser runtime: loads/validates manifest + network, runs the front agent against the catalogue, no server or key needed
- `links.json` — peer-network link map (no peer bindings yet)
- `search.html` — keyword search page (`?q=`)
- `.well-known/agent.json` — agent discovery manifest
- `api/incidents.json`, `api/incidents/{id}.json` — incident catalogue
- `api/search-index.json` — keyword index for agent-side search
- `incident_agent.py` — dynamic server version

Linux for DevOps lessons: [AAA Tech on YouTube](https://www.youtube.com/@AAA-Tech-1)

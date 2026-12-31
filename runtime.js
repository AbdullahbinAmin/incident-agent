// incident-agent browser runtime (no server, no key required).
// Loads agent-manifest.json + the network definition, validates them,
// then runs the front agent's routing deterministically against the
// published catalogue: symptom keywords -> matching incidents with
// likely cause and first checks. Answers are grounded only in the
// catalogue; nothing is invented. An LLM router/BYOK layer can sit on
// top of the same network definition, but is not required to run it.
(function () {
  "use strict";
  const base = new URL(".", document.currentScript.src);
  const url = (p) => new URL(p, base).href;
  let catalogue = null, manifest = null, network = null;

  async function load() {
    if (catalogue) return;
    const [m, c] = await Promise.all([
      fetch(url("agent-manifest.json")).then(r => r.json()),
      fetch(url("api/incidents.json")).then(r => r.json())
    ]);
    manifest = m; catalogue = c.incidents;
    const entry = manifest.networks.find(n => n.name === "incident-agent");
    if (!entry) throw new Error("network incident-agent not in manifest");
    network = await fetch(url(entry.hocon)).then(r => r.json());
    const names = network.tools.map(t => t.name);
    if (!names.includes(entry.front_man)) throw new Error("front agent missing from network");
    for (const t of network.tools)
      for (const ref of (t.tools || []))
        if (!names.includes(ref)) throw new Error("unresolved agent reference: " + ref);
  }

  function search(query) {
    const terms = query.toLowerCase().split(/[^a-z0-9]+/).filter(w => w.length > 2);
    return catalogue
      .map(i => {
        const hay = (i.title + " " + i.symptom + " " + i.likely_cause).toLowerCase();
        const score = terms.filter(t => hay.includes(t)).length;
        return { i, score };
      })
      .filter(x => x.score > 0)
      .sort((a, b) => b.score - a.score)
      .map(x => x.i);
  }

  async function ask(question) {
    await load();
    const hits = search(question);
    if (!hits.length)
      return { answer: "No catalogue incident matches that yet. Try symptom keywords like: disk full, connections, alarm, ImagePullBackOff, CrashLoopBackOff.", incidents: [] };
    const top = hits[0];
    return {
      answer: `Closest match: Production Incident #${top.id} — ${top.title}. ` +
        `Likely cause: ${top.likely_cause} First checks: ${top.first_checks.join("; ")}.`,
      incidents: hits
    };
  }

  window.IncidentAgent = { ask, load, search,
    get manifest() { return manifest; }, get network() { return network; } };

  // Wire the chat box if present on the page.
  document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("agent-form");
    if (!form) return;
    const input = document.getElementById("agent-q");
    const out = document.getElementById("agent-out");
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      out.textContent = "incident_guide is checking the catalogue…";
      try {
        const r = await ask(input.value);
        out.innerHTML = "";
        const p = document.createElement("p"); p.textContent = r.answer; out.appendChild(p);
        for (const i of r.incidents) {
          const d = document.createElement("div"); d.className = "card";
          d.innerHTML = `<h3>#${i.id} ${i.title}</h3><p><strong>Symptom:</strong> ${i.symptom}</p>` +
            `<p><strong>Likely cause:</strong> ${i.likely_cause}</p>` +
            `<p><a href="${i.source}">Full article</a> · <a href="api/incidents/${i.id}.json">JSON</a></p>`;
          out.appendChild(d);
        }
      } catch (err) { out.textContent = "Runtime error: " + err.message; }
    });
  });
})();

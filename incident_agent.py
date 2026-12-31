#!/usr/bin/env python3
"""incident-agent: agent-discoverable production-incident knowledge site.
Standard library only. Run: python3 incident_agent.py  (port 8000, or $PORT)
Seed for the Open Agentic Web Challenge (Devpost, deadline 11 Jan 2027).
Incidents #001-#007 are Abdullah's published Production Incident series;
#008 is excluded until he approves and publishes it.
"""
import json, os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

INCIDENTS = [
 {"id":"001","title":"Disk 100% Full, Writes Failing, CPU Normal",
  "symptom":"Writes fail and services error while CPU looks calm; disk at 100%.",
  "likely_cause":"A volume filled by logs, images, or data growth; CPU was never the constraint.",
  "first_checks":["df -h and inode check (df -i)","Largest directories on the full mount","Log rotation and image/cache pruning"],
  "source":"https://abdullahbinamin.hashnode.dev/production-incident-001-disk-100-full-writes-failing-cpu-normal"},
 {"id":"002","title":"The Deployment Succeeded. Users Still Saw the Old Version",
  "symptom":"Deploy reports success but users keep seeing the previous release.",
  "likely_cause":"Mutable 'latest' tag: running tasks still hold the old image digest.",
  "first_checks":["Compare running task image digest vs registry digest","Pin immutable tags/digests in task definitions","Force a new deployment after tag changes"],
  "source":"https://abdullahbinamin.hashnode.dev/production-incident-002-the-deployment-succeeded-users-still-saw-the-old-version"},
 {"id":"003","title":"The EC2 Instance Was Running. Nobody Could Reach It.",
  "symptom":"Instance shows running but connections time out.",
  "likely_cause":"Network path, not the instance: security group, NACL, route, or public IP/DNS.",
  "first_checks":["Security group inbound rules for the port","Subnet route table and NACL","Instance status checks and system log"],
  "source":"https://abdullahbinamin.hashnode.dev/production-incident-003-the-ec2-instance-was-running-nobody-could-reach-it"},
 {"id":"004","title":"The Config Change Was Small. The Pods Never Came Back.",
  "symptom":"Pods enter CrashLoopBackOff right after a ConfigMap/Secret change.",
  "likely_cause":"A bad config value or missing key crashes the app at startup.",
  "first_checks":["kubectl logs --previous on a crashing pod","Diff the ConfigMap/Secret against the last working version","Roll back config before debugging code"],
  "source":"https://abdullahbinamin.hashnode.dev/production-incident-004-the-config-change-was-small-the-pods-never-came-back"},
 {"id":"005","title":"The Image Existed. The Pods Could Not Pull It.",
  "symptom":"ImagePullBackOff even though the image is in the registry.",
  "likely_cause":"ECR auth/tag mistake; kubelet pulls with the node role, not pod IRSA. Read Events: 403 vs 404 vs manifest unknown.",
  "first_checks":["kubectl describe pod — read the exact Events error","Node IAM role ECR permissions","Exact tag/digest exists in the repository"],
  "source":"https://abdullahbinamin.hashnode.dev/production-incident-005-the-image-existed-the-pods-could-not-pull-it"},
 {"id":"006","title":"The Database Was Healthy. There Were No Connections Left.",
  "symptom":"RDS rejects connections during a traffic spike while CPU looks fine.",
  "likely_cause":"Connection exhaustion: replicas x workers x pool size multiplies behind autoscaling.",
  "first_checks":["pg_stat_activity grouped by state","Pool math: replicas x workers x pool vs max_connections","Connection pooling / RDS Proxy before raising max_connections"],
  "source":"https://abdullahbinamin.hashnode.dev/production-incident-006-the-database-was-healthy-there-were-no-connections-left"},
 {"id":"007","title":"Traffic Doubled. No New Instances Launched.",
  "symptom":"Traffic spikes, latency rises, Auto Scaling group does not scale out.",
  "likely_cause":"Scaling on CPU instead of demand; desired vs in-service gap, suspended processes, or long alarm periods.",
  "first_checks":["Desired capacity vs in-service count","Suspended ASG processes (Launch/AlarmNotification)","Alarm metric and period vs the traffic shape"],
  "source":"https://abdullahbinamin.hashnode.dev/production-incident-007-traffic-doubled-no-new-instances-launched"},
]

AGENT = {"name":"incident-agent","version":"0.1.0",
 "description":"Agent-discoverable production-incident knowledge base by Abdullah Bin Amin. Query real DevOps incident patterns: symptom, likely cause, and first checks.",
 "author":"Abdullah Bin Amin","website":"https://abdullahbinamin.dev",
 "capabilities":[
   {"name":"list_incidents","method":"GET","path":"/api/incidents","description":"List all incident patterns"},
   {"name":"get_incident","method":"GET","path":"/api/incidents/{id}","description":"One incident by id, e.g. 006"},
   {"name":"search_incidents","method":"GET","path":"/api/search?q={keyword}","description":"Keyword search over title, symptom, and cause"}]}

class H(BaseHTTPRequestHandler):
    def _json(self, obj, code=200):
        body = json.dumps(obj, indent=2).encode()
        self.send_response(code); self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        u = urlparse(self.path); path = u.path.rstrip("/") or "/"
        if path == "/":
            html = ("<h1>incident-agent</h1><p>Agent-discoverable production-incident "
                    "knowledge base by Abdullah Bin Amin.</p><ul>"
                    "<li><a href='/.well-known/agent.json'>/.well-known/agent.json</a></li>"
                    "<li><a href='/api/incidents'>/api/incidents</a></li>"
                    "<li>/api/search?q=alarm</li></ul>").encode()
            self.send_response(200); self.send_header("Content-Type","text/html")
            self.send_header("Content-Length",str(len(html))); self.end_headers(); self.wfile.write(html)
        elif path == "/.well-known/agent.json":
            self._json(AGENT)
        elif path == "/api/incidents":
            self._json({"count":len(INCIDENTS),"incidents":INCIDENTS})
        elif path.startswith("/api/incidents/"):
            iid = path.rsplit("/",1)[-1]
            hit = [i for i in INCIDENTS if i["id"]==iid]
            self._json(hit[0] if hit else {"error":"not found","id":iid}, 200 if hit else 404)
        elif path == "/api/search":
            q = (parse_qs(u.query).get("q",[""])[0]).lower()
            hits = [i for i in INCIDENTS if q and q in (i["title"]+" "+i["symptom"]+" "+i["likely_cause"]).lower()]
            self._json({"query":q,"count":len(hits),"incidents":hits})
        else:
            self._json({"error":"not found","path":path},404)
    def log_message(self,*a): pass

if __name__ == "__main__":
    port = int(os.environ.get("PORT","8000"))
    print(f"incident-agent on http://localhost:{port}")
    HTTPServer(("0.0.0.0",port), H).serve_forever()

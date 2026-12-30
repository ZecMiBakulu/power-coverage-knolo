"""Build and query the isolated original pack. Never reads a user's home or sends a network request."""
import json, os, re, subprocess, sys, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
env={"PATH":os.environ["PATH"],"HOME":str(ROOT/"isolated-empty"),"LANG":"C.UTF-8"}
BIN=ROOT/"node_modules"/".bin"
def cli(*args):
    return subprocess.check_output([str(BIN/args[0]), *args[1:]],env=env,text=True)
if __name__=="__main__":
    print(cli("knolo-box","build","--config","box.config.json"))
    p=subprocess.Popen([str(BIN/"knolo-mcp"),"--config",str(ROOT/"build/knolo-mcp.json")],env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=sys.stderr,text=True)
    def send(payload):
        p.stdin.write(json.dumps(payload)+"\n"); p.stdin.flush()
    def req(i,method,params):
        send({"jsonrpc":"2.0","id":i,"method":method,"params":params})
        while True:
            line=p.stdout.readline()
            if not line: raise RuntimeError("MCP server closed")
            response=json.loads(line)
            if response.get("id")==i:
                if "error" in response: raise RuntimeError(response["error"])
                return response["result"]
    try:
        req(1,"initialize",{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"energy-coverage-demo","version":"0.1.0"}})
        send({"jsonrpc":"2.0","method":"notifications/initialized"})
        proof=ROOT/"proof"; proof.mkdir(exist_ok=True)
        for i,(query,skill) in enumerate([("interval weighting","interval-weighting"),("coverage gaps","coverage-report"),("distinguish direction","signed-flows"),("power coverage energy","power-coverage")],2):
            r=req(i*2,"tools/call",{"name":"knolo_search","arguments":{"query":query,"imageIds":["skills"],"limit":4}})["structuredContent"]
            hit=r["hits"][0]
            assert hit["match"]=="all" and f"skills/{skill}/SKILL.md" in hit["excerpt"], hit
            got=req(i*2+1,"tools/call",{"name":"knolo_get","arguments":{k:hit[k] for k in ("imageId","objectId","stateRoot")}})["structuredContent"]
            assert all(got[k] == hit[k] for k in ("imageId", "objectId", "stateRoot"))
            # Match the exact retrieved Markdown body to its declared source lines.
            match = re.fullmatch(r"source: skills/" + re.escape(skill) + r"/SKILL\.md\nlocator: lines (\d+)-(\d+)\n\n([\s\S]+)", got["content"])
            assert match, got
            first, last = map(int, match.group(1, 2))
            source = (ROOT / "skills" / skill / "SKILL.md").read_text().splitlines()
            assert 0 < first <= len(source) and first <= last <= len(source) + 1
            assert match.group(3).strip() == "\n".join(source[first-1:last]).strip()
            (proof/f"{skill}.get.json").write_text(json.dumps(got,indent=2)+"\n")
            rid=r["receipts"][0]["receiptId"]
            dest=proof/f"{skill}.receipt.json"
            cli("knolo","receipt","export",rid,"--config","build/knolo-mcp.json","--redact","--out",str(dest))
            verify=cli("knolo","receipt","verify",str(dest),"--pack","pack/skills.v5")
            cite=cli("knolo","receipt","cite",str(dest),"--pack","pack/skills.v5")
            v = json.loads(verify)
            assert v["ok"] is True and v["redactedCaller"] is True
            assert v["stateRoot"] == got["stateRoot"]
            assert v["byteSha256"] == hashlib.sha256((ROOT/"pack/skills.v5").read_bytes()).hexdigest()
            assert json.loads(cite)["version"]=="knolo-verified-answer-v1"
            (proof/f"{skill}.verify.json").write_text(verify)
            (proof/f"{skill}.cite.json").write_text(cite)
            print(skill, "verified", rid)
    finally:
        p.stdin.close(); p.wait(timeout=10)

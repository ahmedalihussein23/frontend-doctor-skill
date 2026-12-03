"""Run actual Chromium checks against three local HTML fixtures."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from frontend_doctor import audit

class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(ROOT/"examples"),**kwargs)
    def log_message(self,*args):pass

def main():
    server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    base=f"http://127.0.0.1:{server.server_port}"
    try:
        clean=audit(base+"/clean.html");overflow=audit(base+"/overflow.html");unnamed=audit(base+"/unnamed-controls.html")
        clean_rules={x["rule"] for x in clean["findings"]}
        bad_rules={x["rule"] for x in overflow["findings"]+unnamed["findings"]}
        assert "horizontal-overflow" not in clean_rules,clean_rules
        assert {"horizontal-overflow","fragment-target","button-name","input-name"}.issubset(bad_rules),bad_rules
        assert {x["viewport"] for x in clean["runs"]}=={"desktop","tablet","mobile"}
        print("PASS: clean sample and intentional responsive/name defects across 3 viewports")
    finally:server.shutdown();server.server_close();thread.join(timeout=2)

if __name__=="__main__":main()

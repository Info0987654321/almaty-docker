import os
import time, threading, requests
from datetime import datetime
from fastapi import FastAPI, Request

app = FastAPI()

FRAPPE_URL = os.getenv("FRAPPE_URL", "").rstrip("/")
FRAPPE_KEY = os.getenv("FRAPPE_API_KEY", "")
FRAPPE_SECRET = os.getenv("FRAPPE_API_SECRET", "")
SENAITE_URL = "http://localhost:8081/senaite/@@API/senaite/v1"
SENAITE_AUTH = (os.getenv("SENAITE_USER", "admin"), os.getenv("SENAITE_PASSWORD", ""))

F_HEADERS = {"Authorization": f"token {FRAPPE_KEY}:{FRAPPE_SECRET}"}
S_HEADERS = {"X-Requested-With": "XMLHttpRequest", "Origin": "http://localhost:8081", "Referer": "http://localhost:8081/senaite"}

@app.post("/webhook/lab-order")
async def lab_order(req: Request):
    data = await req.json()
    doc_id = data.get("name")
    tmpl_name = data.get("template") or ""
    code = tmpl_name
    if tmpl_name:
        r_tmpl = requests.get(f"{FRAPPE_URL}/api/resource/Lab Test Template/{tmpl_name}", headers=F_HEADERS)
        if r_tmpl.status_code == 200:
            code = r_tmpl.json().get("data", {}).get("lab_test_code") or tmpl_name
    kw = code.replace("-", "_").replace(" ", "_")
    cl = requests.get(f"{SENAITE_URL}/search?catalog=senaite_catalog_client&portal_type=Client&title=Almaty+Hospital", auth=SENAITE_AUTH).json().get("items", [])
    srv = requests.get(f"{SENAITE_URL}/search?catalog=senaite_catalog_setup&portal_type=AnalysisService&getKeyword={kw}", auth=SENAITE_AUTH).json().get("items", [])
    st = requests.get(f"{SENAITE_URL}/search?catalog=senaite_catalog_setup&portal_type=SampleType", auth=SENAITE_AUTH).json().get("items", [])
    ct = requests.get(f"{SENAITE_URL}/search?portal_type=Contact", auth=SENAITE_AUTH).json().get("items", [])
    if not cl or not srv or not st:
        msg = f"Missing: cl={len(cl)}, srv({kw})={len(srv)}, st={len(st)}"
        print(msg)
        return {"status": "error", "reason": msg}
    payload = {"portal_type": "AnalysisRequest", "parent_uid": cl[0]["uid"], "ClientSampleID": doc_id, "SampleType": st[0]["uid"], "DateSampled": datetime.now().strftime("%Y-%m-%d %H:%M"), "Remarks": data.get("patient_name", ""), "Analyses": [srv[0]["uid"]]}
    if ct: payload["Contact"] = ct[0]["uid"]
    res = requests.post(f"{SENAITE_URL}/create", auth=SENAITE_AUTH, headers=S_HEADERS, json=payload)
    print(f"Senaite create {doc_id} ({kw}):", res.status_code, res.text[:200])
    return {"status": "ok", "code": res.status_code}

def poll_results():
    while True:
        try:
            r = requests.get(f"{SENAITE_URL}/search?catalog=senaite_catalog_sample&complete=1", auth=SENAITE_AUTH, timeout=15).json()
            all_an = {x["uid"]: x for x in requests.get(f"{SENAITE_URL}/search?catalog=senaite_catalog_analysis&complete=1", auth=SENAITE_AUTH, timeout=15).json().get("items", [])}
            for s in r.get("items", []):
                fid = s.get("ClientSampleID") or ""
                if not fid.startswith("HLC-LAB") or s.get("review_state") != "published":
                    continue
                doc_r = requests.get(f"{FRAPPE_URL}/api/resource/Lab Test/{fid}", headers=F_HEADERS).json().get("data", {})
                if doc_r.get("docstatus") == 0 and doc_r.get("normal_test_items"):
                    items = doc_r["normal_test_items"]
                    for idx, a_ref in enumerate(s.get("Analyses", [])):
                        a_det = all_an.get(a_ref["uid"], {})
                        val = a_det.get("Result") or a_det.get("result")
                        if idx < len(items) and val:
                            items[idx]["result_value"] = str(val)
                    r1 = requests.put(f"{FRAPPE_URL}/api/resource/Lab Test/{fid}", headers=F_HEADERS, json={"normal_test_items": items})
                    print(f"PUT {fid}: {r1.status_code}", flush=True)
                    if r1.status_code == 200:
                        r2 = requests.post(f"{FRAPPE_URL}/api/method/frappe.client.submit", headers=F_HEADERS, json={"doc": r1.json()["data"]})
                        print(f"SUBMIT {fid}: {r2.status_code}", flush=True)
        except Exception as e:
            print("Poll err:", e, flush=True)
        time.sleep(20)

threading.Thread(target=poll_results, daemon=True).start()

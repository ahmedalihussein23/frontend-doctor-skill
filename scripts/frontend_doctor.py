#!/usr/bin/env python3
"""Safe single-route, three-viewport frontend smoke audit using Playwright."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

VIEWPORTS=[("desktop",1440,900,False),("tablet",768,1024,False),("mobile",390,844,True)]
SNAPSHOT_JS="""() => {
 const named = el => Boolean((el.getAttribute('aria-label')||'').trim() || el.getAttribute('aria-labelledby') || (el.innerText||el.value||'').trim() || (el.querySelector('img[alt]')&&el.querySelector('img[alt]').alt));
 const links=[...document.querySelectorAll('a[href^="#"]')].filter(a=>{const id=decodeURIComponent(a.getAttribute('href').slice(1));return id&&!document.getElementById(id)}).length;
 return {title:document.title,h1:document.querySelectorAll('h1').length,missingAlt:[...document.images].filter(i=>!i.hasAttribute('alt')).length,unnamedButtons:[...document.querySelectorAll('button,[role="button"]')].filter(e=>!named(e)).length,unnamedLinks:[...document.querySelectorAll('a[href]')].filter(e=>!named(e)).length,unnamedInputs:[...document.querySelectorAll('input:not([type="hidden"]),select,textarea')].filter(e=>!named(e)&&!document.querySelector('label[for="'+CSS.escape(e.id)+'"]')).length,brokenFragments:links,overflow:document.documentElement.scrollWidth>document.documentElement.clientWidth,clientWidth:document.documentElement.clientWidth,scrollWidth:document.documentElement.scrollWidth,reducedMotionQuery:matchMedia('(prefers-reduced-motion: reduce)').media!=='not all'};
}"""


def safe_url(url:str)->str:
    parsed=urlsplit(url)
    if parsed.scheme not in {"http","https"} or not parsed.netloc:raise ValueError("URL must be an absolute HTTP(S) address")
    if parsed.username or parsed.password:raise ValueError("URLs containing credentials are not accepted")
    return urlunsplit((parsed.scheme,parsed.netloc,parsed.path or "/","",""))


def snapshot_findings(snapshot:dict,viewport:str)->list[dict]:
    findings=[]
    def add(rule,severity,message):findings.append({"viewport":viewport,"rule":rule,"severity":severity,"message":message})
    if snapshot.get("overflow"):add("horizontal-overflow","warning",f"Document width {snapshot.get('scrollWidth')} exceeds viewport {snapshot.get('clientWidth')}.")
    if snapshot.get("h1",0)!=1:add("h1-count","warning",f"Found {snapshot.get('h1',0)} level-one headings on the loaded route.")
    for key,rule,msg in [("missingAlt","image-alt","Images without an alt attribute were found."),("unnamedButtons","button-name","Buttons without a detectable accessible name were found."),("unnamedLinks","link-name","Links without a detectable accessible name were found."),("unnamedInputs","input-name","Form controls without a detectable accessible label were found."),("brokenFragments","fragment-target","In-page links point to missing fragment targets.")]:
        if snapshot.get(key,0):add(rule,"warning",f"{snapshot[key]} {msg}")
    if not snapshot.get("title"):add("document-title","warning","The page title is empty.")
    if not snapshot.get("reducedMotionQuery"):add("reduced-motion-check","info","The browser did not expose the standard reduced-motion media query; this check does not inspect animation behavior.")
    return findings


def audit(url:str,screenshots:Path|None=None,executable_path:str|None=None)->dict:
    try:from playwright.sync_api import sync_playwright
    except ImportError as exc:raise RuntimeError("Install requirements.txt to use the browser audit") from exc
    target=safe_url(url);reports=[]
    with sync_playwright() as p:
        launch={"headless":True}
        if executable_path:launch["executable_path"]=executable_path
        browser=p.chromium.launch(**launch)
        try:
            for name,width,height,mobile in VIEWPORTS:
                errors=[]
                context=browser.new_context(viewport={"width":width,"height":height},is_mobile=mobile,has_touch=mobile,reduced_motion="no-preference")
                page=context.new_page();page.on("pageerror",lambda err:errors.append(str(err)[:300]));page.on("console",lambda msg:errors.append(msg.text[:300]) if msg.type=="error" else None)
                try:
                    response=page.goto(target,wait_until="domcontentloaded",timeout=20000)
                    page.wait_for_timeout(250)
                    snapshot=page.evaluate(SNAPSHOT_JS)
                    findings=snapshot_findings(snapshot,name)
                    if errors:findings.append({"viewport":name,"rule":"browser-error","severity":"high","message":f"{len(errors)} page/console error(s) observed; details omitted from report to limit page-data exposure."})
                    if response and response.status>=400:findings.append({"viewport":name,"rule":"http-status","severity":"high","message":f"Initial route returned HTTP {response.status}."})
                    if screenshots:
                        screenshots.mkdir(parents=True,exist_ok=True);page.screenshot(path=str(screenshots/f"{name}.png"),full_page=True)
                    reports.append({"viewport":name,"http_status":response.status if response else None,"snapshot":snapshot,"browser_error_count":len(errors),"findings":findings})
                except Exception as exc:
                    reports.append({"viewport":name,"error":type(exc).__name__,"findings":[{"viewport":name,"rule":"navigation-failed","severity":"high","message":"Navigation or page inspection failed; page text and exception detail are omitted."}]})
                finally:context.close()
        finally:browser.close()
    return {"url":target,"scope":"single initial route; no forms submitted; no links followed","browser":"Playwright Chromium","viewports":[{"name":n,"width":w,"height":h,"mobile":m} for n,w,h,m in VIEWPORTS],"findings":[f for r in reports for f in r["findings"]],"runs":reports,"limitations":["Not a full WCAG audit or accessibility certification.","No Lighthouse/Core Web Vitals, SEO, auth routes, form submission, or full-site crawl.","Static heuristics can produce false positives and miss defects."]}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("url");parser.add_argument("--output",type=Path);parser.add_argument("--screenshots",type=Path);parser.add_argument("--browser-path");args=parser.parse_args()
    try:report=audit(args.url,args.screenshots,args.browser_path)
    except (ValueError,RuntimeError) as exc:parser.error(str(exc))
    rendered=json.dumps(report,indent=2,ensure_ascii=False)+"\n"
    if args.output:args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(rendered,encoding="utf-8")
    print(rendered,end="")
    return 1 if any(x["severity"]=="high" for x in report["findings"]) else 0


if __name__=="__main__":raise SystemExit(main())

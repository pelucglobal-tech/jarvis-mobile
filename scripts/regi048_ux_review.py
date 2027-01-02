"""A060 / D41: static review of actual public UI source; no browser/device claims."""
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import hashlib

BASE=Path("preview/v0835")
FILES=("index.html","regi-hq-directory.js","regi-hq-loader.js","regi-org-catalog-v1.json")
REQUIRED_NAV=set("inicio sede3d resultados hablar tareas planificador departamentos agentes ideas objetivos memoria decisiones actividad conexiones propietario gobierno evolucion seguridad informes diagnostico conocimiento tallerprompts coordia produccion investigacion finanzas".split())
FLOOR_CONTROLS=set("overview ground mezzanine crown research strategy production innovation".split())
VIEW_MODES={"regiHQArt","regiHQCampus","regiHQExplore"}
VOID=set("area base br col embed hr img input link meta param source track wbr".split())

def read_source(root,name):
    rel=BASE/name
    if any((root/Path(*rel.parts[:i])).is_symlink() for i in range(1,len(rel.parts)+1)):
        raise ValueError("ux_source_symlink")
    path=root/rel
    if not path.is_file() or path.stat().st_size>4_000_000:
        raise ValueError("ux_source_missing_oversize")
    with path.open("rb") as f:raw=f.read(4_000_001)
    if len(raw)>4_000_000:raise ValueError("ux_source_oversize")
    return raw.decode("utf-8"),hashlib.sha256(raw).hexdigest()

class Markup(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack=[];self.nodes=[]
    def handle_starttag(self,tag,attrs):
        node={"tag":tag,"attrs":dict(attrs),"attrs_unique":len(attrs)==len(dict(attrs)),
              "parents":list(self.stack),"text":""}
        self.nodes.append(node)
        if tag not in VOID:self.stack.append(node)
    def handle_startendtag(self,tag,attrs):
        self.handle_starttag(tag,attrs)
        if tag not in VOID:self.handle_endtag(tag)
    def handle_endtag(self,tag):
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i]["tag"]==tag:
                del self.stack[i:];break
    def handle_data(self,data):
        if any(n["tag"] in {"script","style"} for n in self.stack):return
        for n in self.stack:n["text"]+=data

def attrs(node):return node["attrs"]
def by_id(nodes,value):return [n for n in nodes if attrs(n).get("id")==value]
def children_of(nodes,parent):return [n for n in nodes if any(p is parent for p in n["parents"])]
def named(n):return bool((attrs(n).get("aria-label") or n["text"] or "").strip())
def enabled(n):
    return n["attrs_unique"] and all("hidden" not in attrs(p) and "disabled" not in attrs(p)
        and attrs(p).get("aria-hidden")!="true" and attrs(p).get("aria-disabled")!="true" and attrs(p).get("tabindex")!="-1"
        and not re.search(r"(?:display\s*:\s*none|visibility\s*:\s*hidden)",attrs(p).get("style") or "",re.I)
        and "inert" not in attrs(p) for p in [n]+n["parents"])
def native_button(n):return n["tag"]=="button" and attrs(n).get("type")=="button" and attrs(n).get("role","button")=="button" and named(n) and enabled(n)
def local_asset(root,src):
    if not isinstance(src,str) or not re.fullmatch(r"\./[a-zA-Z0-9._-]+",src):return False
    rel=BASE/src[2:]
    return not any((root/Path(*rel.parts[:i])).is_symlink() for i in range(1,len(rel.parts)+1)) and (root/rel).is_file()
def strip_comments(source):
    # Source markers are structural checks, not executable JS validation.
    # Preserve quoted strings while dropping both standalone and inline comments.
    tokens=re.compile(r"""("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`)|/\*.*?\*/|//[^\n]*""",re.S)
    return tokens.sub(lambda m:m.group(1) or " ",source)
def includes(source, expressions):
    return all(re.search(expression,source) is not None for expression in expressions)

def ux_review(root,fixture):
    sources={};hashes={}
    for name in FILES:sources[name],hashes[name]=read_source(root,name)
    parser=Markup();parser.feed(sources["index.html"]);parser.close();nodes=parser.nodes
    nav=by_id(nodes,"nav")
    routes=[];nav_ok=len(nav)==1 and nav[0]["tag"]=="nav"
    if nav_ok:
        route_nodes=[n for n in children_of(nodes,nav[0]) if "data-view" in attrs(n)]
        routes=[attrs(n)["data-view"] for n in route_nodes]
        nav_ok=(len(routes)==len(set(routes)) and REQUIRED_NAV.issubset(routes)
            and all(isinstance(route,str) and re.fullmatch(r"[a-z0-9_-]+",route) for route in routes)
            and all(native_button(n) and attrs(n).get("onclick")==f"showView('{attrs(n)['data-view']}')" for n in route_nodes))
    targets_ok=bool(routes) and all(len(by_id(nodes,route))==1 and by_id(nodes,route)[0]["tag"]=="section"
        and "view" in (attrs(by_id(nodes,route)[0]).get("class") or "").split() for route in routes)
    hq=by_id(nodes,"sede3d");hq_nodes=children_of(nodes,hq[0]) if len(hq)==1 else []
    mode_nodes=[n for n in hq_nodes if attrs(n).get("id") in VIEW_MODES]
    mode_ok=(len(mode_nodes)==3 and {attrs(n)["id"] for n in mode_nodes}==VIEW_MODES
        and all(len(by_id(nodes,attrs(n)["id"]))==1 and native_button(n) and attrs(n).get("aria-pressed") in ("true","false") for n in mode_nodes)
        and sum(attrs(n).get("aria-pressed")=="true" for n in mode_nodes)==1)
    floor_nodes=[n for n in hq_nodes if "data-regi-floor" in attrs(n)]
    floor_ok=(len(floor_nodes)==len(FLOOR_CONTROLS) and {attrs(n)["data-regi-floor"] for n in floor_nodes}==FLOOR_CONTROLS
              and all(native_button(n) for n in floor_nodes))
    groups=[n for n in hq_nodes if attrs(n).get("role")=="group"]
    group_ok=all(any(p in groups and (attrs(p).get("aria-label") or "").strip() for p in n["parents"]) for n in mode_nodes+floor_nodes) and bool(mode_nodes) and bool(floor_nodes)
    imgs=[n for n in hq_nodes if n["tag"]=="img" and "regi-hq-art" in (attrs(n).get("class") or "").split()]
    img_ok=(len(imgs)==1 and bool((attrs(imgs[0]).get("alt") or "").strip()) and local_asset(root,attrs(imgs[0]).get("src")))
    canvas=by_id(nodes,"regi-tower-3d");status=by_id(nodes,"regi3dStatus")
    canvas_ok=len(canvas)==1 and canvas[0]["tag"]=="canvas" and bool((attrs(canvas[0]).get("aria-label") or "").strip())
    status_ok=len(status)==1 and attrs(status[0]).get("role")=="status" and named(status[0])
    catalog=json.loads(sources["regi-org-catalog-v1.json"]);departments=catalog.get("departments",[])
    ids=[d.get("id") for d in departments];names=[d.get("name") for d in departments]
    catalog_ok=(catalog.get("schemaVersion")==1 and len(ids)==42 and set(ids)=={f"D{i:02d}" for i in range(1,43)}
                and all(isinstance(n,str) and n.strip() for n in names)
                and len({n.strip().casefold() for n in names})==42)
    directory=strip_comments(sources["regi-hq-directory.js"])
    directory_ok=includes(directory,[r'make\(\s*"select"\s*\)',r'select\.id\s*=\s*"regi-hq-department"',r'select\.setAttribute\("aria-label"\s*,\s*"[^"]+"\)',
       r'card\.append\([^;]*\bselect\b[^;]*\)',r'view\.appendChild\(card\)',r'select\.replaceChildren\(\.\.\.data\.map\(row=>',
       r'make\("option"\s*,[^;]*row\.name',r'option\.value\s*=\s*row\.id',r'select\.addEventListener\("change"',r'info\.setAttribute\("aria-live"\s*,\s*"polite"\)',
       r'root\.fetch\("\./regi-org-catalog-v1\.json"\)',r'departments\s*=\s*catalog\.departments',r'api\.summarize\(departments,',
       r'return list\(departments\)\.map\('])
    directory_ok=directory_ok and sum(1 for n in nodes if attrs(n).get("id")=="regi-hq-department")==0
    loader=strip_comments(sources["regi-hq-loader.js"])
    loader_ok=includes(loader,[r'artButton\.setAttribute\(\x27aria-pressed\x27',r'campusButton\.setAttribute\(\x27aria-pressed\x27',
       r'explore\.setAttribute\(\x27aria-pressed\x27',r'function unavailable\(\)\{[^}]*interactive=false[^}]*paint\(\)',r'addEventListener\(\x27regi:hq-unavailable\x27\s*,\s*unavailable\)',
       r'image\.alt\s*=',r'artButton\.addEventListener\(\x27click\x27',r'campusButton\.addEventListener\(\x27click\x27',r'explore\.addEventListener\(\x27click\x27'])
    images=re.findall(r"['\"](\./[^'\"]+\.webp)['\"]",loader)
    loader_ok=loader_ok and len(set(images))>=2 and all(local_asset(root,src) for src in images)
    scripts=[attrs(n).get("src") for n in nodes if n["tag"]=="script"]
    wiring_ok=all(scripts.count("./"+name)==1 and local_asset(root,"./"+name) for name in ("regi-hq-directory.js","regi-hq-loader.js"))
    expected={"captions_present":True,"contrast_checked":False,"plain_language":True,"alt_text_present":False}
    fixture_ok=(isinstance(fixture,dict) and set(fixture)=={"agent","status","checks","missing_checks","publication_authorized","external_actions","owner_review_required","fixture_only"}
      and fixture.get("agent")=="A083_accessibility_review" and fixture.get("fixture_only") is True
      and fixture.get("status")=="blocked_accessibility_gaps" and isinstance(fixture.get("checks"),dict) and set(fixture["checks"])==set(expected)
      and all(fixture["checks"][k] is v for k,v in expected.items()) and isinstance(fixture.get("missing_checks"),list)
      and all(isinstance(x,str) for x in fixture["missing_checks"]) and sorted(fixture["missing_checks"])==["alt_text_present","contrast_checked"]
      and fixture.get("publication_authorized") is False and fixture.get("owner_review_required") is True
      and type(fixture.get("external_actions")) is int and fixture["external_actions"]==0)
    checks={"native_unique_navigation_buttons":bool(nav_ok),"navigation_targets_unique_views":bool(targets_ok),
       "hq_native_mode_buttons_and_pressed_state":bool(mode_ok),"hq_native_floor_buttons_unique":bool(floor_ok),
       "hq_control_groups_labeled":bool(group_ok),"static_hq_image_has_alt_and_local_asset":bool(img_ok),
       "canvas_and_status_labeled":bool(canvas_ok and status_ok),"catalogue_42_unique_id_and_names":bool(catalog_ok),
       "directory_native_select_and_catalogue_mapping_markers":bool(directory_ok),
       "loader_fallback_source_markers_and_assets":bool(loader_ok),"directory_and_loader_wired_once":bool(wiring_ok),
       "fixture_017_remains_blocked_and_synthetic":bool(fixture_ok)}
    details={"mode":"offline_static_public_ui_source_review","source_sha256":hashes,"navigation_targets_count":len(routes),
             "department_count":len(ids),"native_mode_controls_count":len(mode_nodes),"native_floor_controls_count":len(floor_nodes),
             "scope":"Actual versioned markup, catalogue and JS source markers. JS behaviors not executed; no image content, CSS contrast, focus order, touch, screen reader or real fallback behavior assessed.",
             "fixture_scope":"REGI-INT-017 synthetic accessibility checks, not runtime/UI evidence.",
             "pending_checks":["actual contrast and zoom","keyboard focus order and visibility","screen reader labels and announcements","WebGL failure fallback and touch on Android/PC"],
             "wcag_compliance_verified":False,"browser_test_performed":False,"physical_device_verified":False,"publication_authorized":False,
             "owner_review_required":True,"ai_calls":0,"external_actions":0,"spending_eur":0}
    return checks,details

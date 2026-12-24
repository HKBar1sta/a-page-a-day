"""A small driver for the system's WebKit (Safari's engine), used by the tests and for screenshots.

This computer cannot run Playwright's Chromium: its memory allocator stops it. WebKitGTK works.
    from browser import Page
    p = Page(390, 780); p.goto(url); p.tap('[data-g=hint]'); p.js('document.title'); p.shot('shots/a.png')
"""
import json, os, time
os.environ.setdefault("WEBKIT_DISABLE_DMABUF_RENDERER", "1")
os.environ.setdefault("LIBGL_ALWAYS_SOFTWARE", "1")
os.environ.setdefault("TZ", "America/Toronto")  # dates must follow Hong Kong, whatever the phone's zone
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("WebKit2", "4.1")
from gi.repository import Gio, GLib, Gtk, WebKit2
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()
ERRORS = """window.__errs=[];addEventListener('error',e=>__errs.push((e.message||'error')+' @'+e.lineno+':'+e.colno));
addEventListener('unhandledrejection',e=>__errs.push('promise: '+e.reason));"""
CLOCK = """(()=>{const R=Date,at=R.parse(%s),t0=R.now();class D extends R{constructor(...a){a.length?super(...a):super(D.now())}
static now(){return at+(R.now()-t0)}}window.Date=D})();"""


class Page:
    def __init__(self, width=390, height=780, init="", clock=None, dark=False, still=False):
        """init: script run before the page's own. clock: an ISO time to start from. dark: the phone is set to dark.
        still: the phone asks for reduced motion (also for measuring a page at rest)."""
        self.context = WebKit2.WebContext.new_ephemeral()
        content = WebKit2.UserContentManager()
        start = ERRORS + (CLOCK % json.dumps(clock) if clock else "") + init
        content.add_script(WebKit2.UserScript(start, WebKit2.UserContentInjectedFrames.TOP_FRAME,
                                              WebKit2.UserScriptInjectionTime.START, None, None))
        Gtk.Settings.get_default().set_property("gtk-application-prefer-dark-theme", dark)
        Gtk.Settings.get_default().set_property("gtk-enable-animations", not still)
        self.view = WebKit2.WebView(web_context=self.context, user_content_manager=content)
        self.view.get_settings().set_enable_write_console_messages_to_stdout(True)
        self.window = Gtk.OffscreenWindow()
        self.window.set_default_size(width, height)
        self.view.set_size_request(width, height)
        self.window.add(self.view)
        self.window.show_all()

    def _until(self, done, seconds, what):
        loop, end = GLib.MainContext.default(), time.monotonic() + seconds
        while not done():
            if time.monotonic() > end:
                raise TimeoutError(what)
            if not loop.iteration(False):
                time.sleep(.002)

    def wait(self, ms):
        end = time.monotonic() + ms / 1000
        self._until(lambda: time.monotonic() >= end, ms / 1000 + 5, "wait")

    def _load(self, start):
        state = {}
        handler = self.view.connect("load-changed", lambda v, e: state.update(done=e == WebKit2.LoadEvent.FINISHED))
        start()
        self._until(lambda: state.get("done"), 60, "page load")
        self.view.disconnect(handler)
        # asking for the layout makes the fonts start; the status is polled, as the ready promise can stay open here
        self.wait_for("document.body.offsetHeight>0&&document.fonts.status==='loaded'", 60)

    def goto(self, url):
        """A change of the part after # does not load the page again, as in a real browser."""
        now = self.view.get_uri() or ""
        if now.split("#")[0] == url.split("#")[0] and "#" in url:
            self.js(f"void (location.hash={json.dumps(url.split('#', 1)[1])})")
            self.wait(60)
        else:
            self._load(lambda: self.view.load_uri(url))

    def reload(self):
        self._load(self.view.reload)

    def js(self, code, timeout=60):
        """The value of a JavaScript expression, through JSON. A returned promise is waited for."""
        box = {}

        def finished(view, result):
            try:
                box["value"] = view.call_async_javascript_function_finish(result).to_string()
            except GLib.Error as error:
                box["error"] = error.message
        body = f"const v=await ({code});return JSON.stringify(v===undefined?null:v)"
        self.view.call_async_javascript_function(body, -1, None, None, None, None, finished)
        self._until(lambda: box, timeout, f"script: {code[:80]}")
        if "error" in box:
            raise RuntimeError(f"{box['error']} in: {code[:200]}")
        return json.loads(box["value"])

    def run(self, code, timeout=60):
        """Run statements; `return` gives a value back."""
        return self.js("(async()=>{%s})()" % code, timeout)

    def wait_for(self, condition, seconds=15):
        end = time.monotonic() + seconds
        while not self.js(condition):
            if time.monotonic() > end:
                raise TimeoutError(condition)
            self.wait(20)

    def tap(self, selector):
        """A click on the middle of the element, which must be what a finger there would really hit."""
        hit = self.run(f"""const e=document.querySelector({json.dumps(selector)});if(!e)return 'not found';
            let r=e.getBoundingClientRect();if(e.closest('.pbars,.ptop,nav')&&(r.top<-1||r.bottom>innerHeight+1||r.left<-1||r.right>innerWidth+1))return 'off the screen';const nv=document.querySelector('nav'),low=nv&&nv.offsetHeight&&!e.closest('nav')?nv.getBoundingClientRect().top:innerHeight;if(r.top<0||r.bottom>low){{e.scrollIntoView({{block:'center'}});r=e.getBoundingClientRect()}}
            const h=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);
            if(!h||!(e===h||e.contains(h)))return 'covered by '+(h?h.tagName+'.'+(h.getAttribute('class')||''):'nothing');
            if(e.disabled)return 'disabled';h.dispatchEvent(new MouseEvent('click',{{bubbles:true,cancelable:true,view:window}}));return ''""")
        if hit:
            raise AssertionError(f"tap {selector}: {hit}")

    def text(self, selector="#app"):
        return self.js(f"document.querySelector({json.dumps(selector)}).innerText")

    def errors(self):
        return self.js("window.__errs")

    def shot(self, path, full=False):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.wait(120)
        box = {}
        region = WebKit2.SnapshotRegion.FULL_DOCUMENT if full else WebKit2.SnapshotRegion.VISIBLE
        self.view.get_snapshot(region, WebKit2.SnapshotOptions.NONE, None,
                               lambda v, r: box.update(surface=v.get_snapshot_finish(r)))
        self._until(lambda: box, 30, "screenshot")
        box["surface"].write_to_png(str(path))
        return path

    def close(self):
        self.window.destroy()

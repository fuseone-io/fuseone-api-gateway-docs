# Copyright 2026 FuseOne
# SPDX-License-Identifier: Apache-2.0
"""Draws the flow diagrams of the docs as SVG, in the style of the
architecture diagram: python3 scripts/diagrams.py writes src/assets/diagrams/.

Each diagram is a function below; edit it and run the script again.
"""

import math
import os
from xml.sax.saxutils import escape

OUT = os.path.join(os.path.dirname(__file__), "..", "src", "assets", "diagrams")
FONT = "Inter, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', 'SFMono-Regular', Menlo, Consolas, monospace"

BG, CARD, CARD_LINE = "#0a1628", "#11223d", "#24426e"
TEXT, MUTED, FAINT = "#eef3fc", "#93a7c8", "#5d7396"
COLORS = {
    "blue": "#4f9dff",
    "purple": "#c77dff",
    "gray": "#7387a8",
    "green": "#3ecf8e",
    "amber": "#f5b44a",
    "red": "#ff6b81",
}


def width_of(text, size, weight=400, mono=False):
    """An estimate of the text's width, enough to size boxes."""
    if mono:
        return len(text) * size * 0.6
    per = 0.56 if weight >= 600 else 0.53
    return len(text) * size * per


class Svg:
    def __init__(self, w, h, title, subtitle=""):
        self.w, self.h = w, h
        self.parts = []
        self.title, self.subtitle = title, subtitle

    def add(self, s):
        self.parts.append(s)

    def text(self, x, y, s, size=14, weight=400, fill=TEXT, anchor="start", mono=False, opacity=None, spacing=None):
        extra = ""
        if opacity is not None:
            extra += f' fill-opacity="{opacity}"'
        if spacing is not None:
            extra += f' letter-spacing="{spacing}"'
        family = MONO if mono else FONT
        self.add(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{escape(s)}</text>'
        )

    def group(self, x, y, w, h, label):
        """A dashed zone with a small caps label."""
        self.add(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="#ffffff" '
            f'fill-opacity="0.035" stroke="{MUTED}" stroke-opacity="0.45" stroke-dasharray="6 6"/>'
        )
        self.text(x + 20, y + 28, label.upper(), size=12, weight=700, fill=MUTED, spacing=1.6)

    def node(self, x, y, w, h, title, sub=None, accent="blue", sub2=None):
        """A card with a colored bar; returns its box."""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{CARD}" stroke="{CARD_LINE}"/>')
        bar = min(h - 24, 48)
        self.add(
            f'<rect x="{x}" y="{y + (h - bar) / 2:.1f}" width="4" height="{bar}" rx="2" fill="{COLORS[accent]}"/>'
        )
        lines = [l for l in (sub, sub2) if l]
        top = y + h / 2 - (len(lines) * 10) + 6
        self.text(x + 20, top, title, size=16, weight=600)
        for i, line in enumerate(lines):
            self.text(x + 20, top + 22 + i * 19, line, size=13, fill=MUTED)
        return (x, y, w, h)

    def gateway(self, x, y, w, h, title="fuseone-gw", sub=None, pills=()):
        """The gateway, in the brand gradient, with optional pills."""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="url(#gw)"/>')
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="url(#glow)"/>')
        ty = y + 34 if (sub or pills) else y + h / 2 + 7
        self.text(x + 20, ty, title, size=19, weight=700, fill="#ffffff")
        if sub:
            self.text(x + 20, ty + 22, sub, size=13, fill="#ffffff", opacity=0.85)
        # rows of pills, laid out from the bottom edge up
        rows, row, used = [], [], 0
        for p in pills:
            pw = width_of(p, 13, 500) + 28
            if row and used + pw > w - 36:
                rows.append(row)
                row, used = [], 0
            row.append(p)
            used += pw + 10
        if row:
            rows.append(row)
        py = y + h - 16 - 28 - (len(rows) - 1) * 38
        for row in rows:
            px = x + 20
            for p in row:
                px += self.pill(px, py, p) + 10
            py += 38
        return (x, y, w, h)

    def pill(self, x, y, label, fill="#ffffff", opacity=0.18, color=TEXT, mono=False):
        pw = width_of(label, 13, 500, mono) + 28
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{pw:.1f}" height="28" rx="14" fill="{fill}" fill-opacity="{opacity}"/>')
        self.text(x + pw / 2, y + 19, label, size=13, weight=500, fill=color, anchor="middle", mono=mono)
        return pw

    def arrow(self, points, color="blue", label=None, at=0.5, dashed=False, both=False, label_dy=-10, mono=True, width=2.4):
        """A polyline with an arrow head; the label sits on the segment at `at`."""
        c = COLORS[color]
        d = " ".join(f"{'M' if i == 0 else 'L'}{x:.1f} {y:.1f}" for i, (x, y) in enumerate(points))
        dash = ' stroke-dasharray="7 6"' if dashed else ""
        start = f' marker-start="url(#a-{color})"' if both else ""
        self.add(
            f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{width}" stroke-linejoin="round"{dash}'
            f'{start} marker-end="url(#a-{color})"/>'
        )
        if label:
            # the point at `at` of the whole length
            segs = list(zip(points, points[1:]))
            total = sum(math.dist(a, b) for a, b in segs)
            goal, run = total * at, 0.0
            for a, b in segs:
                L = math.dist(a, b)
                if run + L >= goal:
                    t = (goal - run) / L if L else 0
                    lx, ly = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                    break
                run += L
            self.label(lx, ly + label_dy, label, color, mono)

    def label(self, x, y, s, color="blue", mono=True):
        """A label on a dark chip, so lines behind it do not cross the text."""
        lw = width_of(s, 12.5, 500, mono) + 16
        self.add(
            f'<rect x="{x - lw / 2:.1f}" y="{y - 15:.1f}" width="{lw:.1f}" height="22" rx="6" fill="{BG}" '
            f'fill-opacity="0.92" stroke="{COLORS[color]}" stroke-opacity="0.35"/>'
        )
        self.text(x, y + 1, s, size=12.5, weight=500, fill=COLORS[color], anchor="middle", mono=mono)

    def legend(self, items, y=None):
        """Line colors and what they carry, top right."""
        x = self.w - 40
        y = y or 52
        for color, label in reversed(items):
            tw = width_of(label, 13)
            x -= tw
            self.text(x, y + 5, label, size=13, fill=MUTED)
            x -= 36
            self.add(f'<line x1="{x}" y1="{y}" x2="{x + 28}" y2="{y}" stroke="{COLORS[color]}" stroke-width="2.4"/>')
            x -= 22

    def render(self):
        markers = "".join(
            f'<marker id="a-{n}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
            f'orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{c}"/></marker>'
            for n, c in COLORS.items()
        )
        head = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" '
            f'height="{self.h}" role="img">\n<title>{escape(self.title)}</title>\n<defs>\n'
            '  <linearGradient id="gw" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1673dc"/>'
            '<stop offset="0.55" stop-color="#0f5fb8"/><stop offset="1" stop-color="#950fb8"/></linearGradient>\n'
            '  <radialGradient id="glow" cx="0.2" cy="0.1" r="0.9"><stop offset="0" stop-color="#ffffff" '
            'stop-opacity="0.18"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>\n'
            '  <radialGradient id="bgglow" cx="0.9" cy="0" r="0.8"><stop offset="0" stop-color="#950fb8" '
            'stop-opacity="0.16"/><stop offset="1" stop-color="#950fb8" stop-opacity="0"/></radialGradient>\n'
            '  <radialGradient id="bgglow2" cx="0" cy="1" r="0.8"><stop offset="0" stop-color="#0f5fb8" '
            'stop-opacity="0.2"/><stop offset="1" stop-color="#0f5fb8" stop-opacity="0"/></radialGradient>\n'
            f"  {markers}\n</defs>\n"
            f'<rect width="{self.w}" height="{self.h}" rx="20" fill="{BG}"/>\n'
            f'<rect width="{self.w}" height="{self.h}" rx="20" fill="url(#bgglow)"/>\n'
            f'<rect width="{self.w}" height="{self.h}" rx="20" fill="url(#bgglow2)"/>\n'
        )
        title = (
            f'<text x="40" y="52" font-family="{FONT}" font-size="20" font-weight="700" fill="{TEXT}">'
            f"{escape(self.title)}</text>\n"
        )
        if self.subtitle:
            title += (
                f'<text x="40" y="74" font-family="{FONT}" font-size="13" fill="{MUTED}">'
                f"{escape(self.subtitle)}</text>\n"
            )
        return head + title + "\n".join(self.parts) + "\n</svg>\n"


DIAGRAMS = {}


def diagram(name):
    def register(fn):
        DIAGRAMS[name] = fn
        return fn

    return register


def mid(box):
    x, y, w, h = box
    return x + w / 2, y + h / 2


def right(box, dy=0):
    x, y, w, h = box
    return x + w, y + h / 2 + dy


def left(box, dy=0):
    x, y, w, h = box
    return x, y + h / 2 + dy


def top(box, dx=0):
    x, y, w, h = box
    return x + w / 2 + dx, y


def bottom(box, dx=0):
    x, y, w, h = box
    return x + w / 2 + dx, y + h


# ---------------------------------------------------------------- AI gateway


@diagram("ai-semantic-cache")
def ai_semantic_cache():
    s = Svg(1000, 420, "Semantic cache", "Different words, the same question: one cached answer")
    s.legend([("blue", "request"), ("purple", "embedding"), ("green", "cache hit")])
    q1 = s.node(40, 120, 330, 64, "“How do I reset my password?”", "stored with its answer", "blue")
    q2 = s.node(40, 250, 330, 64, "“I forgot my password, what now?”", "a new request", "blue")
    emb = s.node(440, 185, 180, 64, "Embeddings", "OpenAI or Azure OpenAI", "purple")
    store = s.node(700, 120, 260, 64, "Vector store", "Redis, by vector distance", "purple")
    hit = s.node(700, 270, 260, 74, "Cached answer", "similarity 0.96 ≥ threshold", "green", "no call to the provider")
    s.arrow([right(q1), (405, right(q1)[1]), (405, 205), left(emb, -12)], "blue")
    s.arrow([right(q2), (405, right(q2)[1]), (405, 229), left(emb, 12)], "blue")
    s.arrow([right(emb, -12), (660, 205), (660, 152), left(store)], "purple", "vectors", at=0.55, label_dy=-2)
    s.arrow([bottom(store), top(hit)], "green", "nearest", label_dy=4)
    return s


# ---------------------------------------------------------------- gRPC-Web


@diagram("grpc-web")
def grpc_web():
    s = Svg(1140, 340, "gRPC-Web", "The gateway translates between the browser and a gRPC service")
    s.legend([("blue", "request"), ("green", "response")])
    b = s.node(40, 140, 210, 110, "Browser", "generated gRPC-Web client", "blue", "grpc-web-text")
    g = s.gateway(455, 130, 230, 130, "fuseone-gw", "grpc-web plugin", pills=())
    svc = s.node(890, 140, 210, 110, "gRPC service", "HTTP/2, protobuf", "green", "helloworld.Greeter")
    s.arrow([right(b, -24), left(g, -24)], "blue", "POST /grpc/…/SayHello", label_dy=-12)
    s.arrow([left(g, 28), right(b, 28)], "green", "messages + trailer frame", label_dy=24)
    s.arrow([right(g, -24), left(svc, -24)], "blue", "gRPC request", label_dy=-12)
    s.arrow([left(svc, 28), right(g, 28)], "green", "messages + trailers", label_dy=24)
    s.text(570, 305, "The plugin sends the trailers as a body frame and base64 for grpc-web-text; the service stays plain gRPC",
           size=13, fill=MUTED, anchor="middle")
    return s


# ---------------------------------------------------------------- load balancing


@diagram("chash-ring")
def chash_ring():
    s = Svg(1000, 520, "Consistent hashing ring", "A key goes to the first node point after its own position")
    cx, cy, r = 280, 300, 170
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{CARD_LINE}" stroke-width="14"/>')
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{FAINT}" stroke-width="1.2" stroke-dasharray="2 5"/>')
    pts = [("A", 12), ("B", 40), ("A", 75), ("C", 110), ("B", 150), ("A", 185), ("C", 222), ("B", 255),
           ("C", 290), ("A", 325)]
    color = {"A": "blue", "B": "purple", "C": "green"}

    def at(deg, rad=r):
        a = math.radians(deg - 90)
        return cx + rad * math.cos(a), cy + rad * math.sin(a)

    for n, deg in pts:
        x, y = at(deg)
        s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="{COLORS[color[n]]}"/>')
        lx, ly = at(deg, r + 30)
        s.text(lx, ly + 5, n, size=14, weight=700, fill=COLORS[color[n]], anchor="middle")
    # the key, between C at 90 and its next point clockwise, C at 110
    kx, ky = at(96)
    s.add(f'<circle cx="{kx:.1f}" cy="{ky:.1f}" r="7" fill="{BG}" stroke="{COLORS["amber"]}" stroke-width="3"/>')
    arc = " ".join(f"{'M' if i == 0 else 'L'}{at(d, r - 26)[0]:.1f} {at(d, r - 26)[1]:.1f}" for i, d in enumerate(range(96, 109)))
    s.add(f'<path d="{arc}" fill="none" stroke="{COLORS["amber"]}" stroke-width="2.4" marker-end="url(#a-amber)"/>')
    s.text(cx, cy - 44, "0 … 2³²", size=16, weight=600, fill=TEXT, anchor="middle")
    s.text(cx, cy - 20, "160 points per unit of weight", size=13, fill=MUTED, anchor="middle")
    kl = at(102, r - 48)
    s.text(kl[0] - 4, kl[1] + 4, 'key "42"', size=14, weight=600, fill=COLORS["amber"], anchor="end", mono=True)

    x = 590
    s.node(x, 130, 370, 74, 'crc32("42") → a ring position', "the key: a header, an argument, the client IP…", "amber")
    s.node(x, 222, 370, 74, "Next point clockwise: C", "the request goes to node C", "green")
    s.node(x, 314, 370, 92, "A node leaves: only its keys move", "With three nodes and one removed, about",
           "purple", "a third of the keys move, not two thirds")
    lx = x
    for n in ("A", "B", "C"):
        s.add(f'<circle cx="{lx + 8}" cy="440" r="7" fill="{COLORS[color[n]]}"/>')
        s.text(lx + 22, 445, f"points of node {n}", size=13, fill=MUTED)
        lx += 130
    return s


# ---------------------------------------------------------------- log store


@diagram("log-store")
def log_store():
    s = Svg(1100, 520, "Log store", "Data planes only send; one service writes Parquet to your bucket and answers queries")
    s.legend([("blue", "records"), ("purple", "Parquet"), ("green", "queries")])
    s.group(40, 110, 270, 300, "Data planes")
    dps = [s.node(64, 160 + i * 78, 222, 62, f"fuseone-gw {i + 1}", "stateless, no credentials", "blue") for i in range(3)]
    ls = s.gateway(470, 190, 290, 140, "fuseone-gw logs serve", "write-ahead log · one volume per pod",
                   pills=("ingest :9095", "query"))
    bucket = s.node(900, 190, 175, 130, "Bucket", "S3, GCS, Azure Blob,", "purple", "R2, MinIO, a directory")
    console = s.node(470, 410, 290, 70, "Console", "log search, by environment", "green")
    for d in dps:
        s.arrow([right(d), (350, right(d)[1]), (350, 260), left(ls)], "blue")
    s.label(410, 250, "HTTP", "blue")
    s.arrow([right(ls, -22), (900, 238)], "purple", "Parquet per hour", label_dy=-12)
    s.arrow([(900, 282), right(ls, 22)], "green", "reads", label_dy=24)
    s.arrow([top(console), bottom(ls)], "green", "queries", label_dy=4)
    return s


# ---------------------------------------------------------------- stream proxy


@diagram("stream-tcp")
def stream_tcp():
    s = Svg(1000, 370, "Stream proxy (TCP)", "A stream route picks the upstream by the port the client connected to")
    s.legend([("blue", "connection"), ("gray", "failover")])
    c = s.node(40, 160, 200, 80, "psql", "any TCP client", "blue")
    g = s.gateway(370, 135, 250, 130, "fuseone-gw", "stream route", pills=("server_port 9100",))
    p1 = s.node(750, 110, 210, 80, "postgres-1:5432", "healthy: chosen", "green")
    p2 = s.node(750, 230, 210, 80, "postgres-2:5432", "when postgres-1 is down", "gray")
    s.arrow([right(c), left(g)], "blue", "TCP :9100", label_dy=-12)
    s.arrow([right(g, -20), (690, 180), (690, 150), left(p1)], "blue", "TCP", at=0.3)
    s.arrow([right(g, 20), (690, 220), (690, 270), left(p2)], "gray", dashed=True)
    s.text(500, 340, "ip-restriction, limit-conn and the upstream's health checks apply as for HTTP routes",
           size=13, fill=MUTED, anchor="middle")
    return s


@diagram("stream-tls")
def stream_tls():
    s = Svg(1000, 470, "TLS on stream ports", "Chosen per port: terminate at the gateway, or pass it through")
    s.legend([("purple", "TLS"), ("blue", "TCP or TLS again")])
    s.group(30, 100, 940, 160, "Terminate · --stream-tls-ports")
    c1 = s.node(56, 150, 170, 76, "Client", "TLS", "purple")
    g1 = s.gateway(380, 140, 250, 96, "fuseone-gw", "certificate for the SNI, from the console")
    n1 = s.node(780, 150, 170, 76, "Node", "plain TCP, or TLS", "blue")
    s.arrow([right(c1), left(g1)], "purple", "TLS", label_dy=-12, width=3.4)
    s.arrow([right(g1), left(n1)], "blue", "TCP or TLS", label_dy=-12)
    s.group(30, 280, 940, 160, "Pass through · --stream-passthrough-ports")
    c2 = s.node(56, 330, 170, 76, "Client", "TLS", "purple")
    g2 = s.gateway(380, 320, 250, 96, "fuseone-gw", "reads the SNI in the ClientHello")
    n2 = s.node(780, 330, 170, 76, "Node", "terminates TLS itself", "purple")
    s.arrow([right(c2), left(g2)], "purple", "TLS, untouched", label_dy=-12, width=3.4)
    s.arrow([right(g2), left(n2)], "purple", "the same TLS bytes", label_dy=-12, width=3.4)
    return s


@diagram("stream-udp")
def stream_udp():
    s = Svg(1000, 350, "Stream proxy (UDP)", "Datagrams are proxied by session: one per client address")
    s.legend([("blue", "datagrams"), ("green", "answers")])
    c = s.node(40, 150, 210, 92, "dig", "10.0.0.5:41000", "blue", "one client address")
    g = s.gateway(370, 125, 260, 140, "fuseone-gw", "UDP :9153", pills=("session 10.0.0.5:41000",))
    n = s.node(760, 150, 200, 92, "coredns-1:53", "chosen by the balancer", "green", "for this session")
    s.arrow([right(c, -18), left(g, -18)], "blue", "query", label_dy=-12)
    s.arrow([left(g, 24), right(c, 24)], "green", "answer", label_dy=24)
    s.arrow([right(g, -18), left(n, -18)], "blue", "query", label_dy=-12)
    s.arrow([left(n, 24), right(g, 24)], "green", "answer", label_dy=24)
    s.text(500, 315, "The first datagram opens the session and runs the route's plugins; it ends when idle",
           size=13, fill=MUTED, anchor="middle")
    return s


# ---------------------------------------------------------------- syslog


@diagram("syslog-buffers")
def syslog_buffers():
    s = Svg(1100, 330, "Two stages hold syslog lines", "Lines reach the server only when the second buffer fills")
    r = s.node(40, 140, 170, 76, "Request", "its log line", "blue")
    b = s.node(290, 125, 250, 106, "Batch processor", "hands lines over at batch_max_size", "purple",
               "or after inactive_timeout")
    k = s.node(620, 125, 250, 106, "Socket logger buffer", "sends when it reaches", "amber", "flush_limit (about 4 KB)")
    sv = s.node(950, 140, 120, 76, "Syslog", "server", "green")
    s.arrow([right(r), left(b)], "blue")
    s.arrow([right(b), left(k)], "purple")
    s.arrow([right(k), left(sv)], "amber")
    s.text(550, 290, "No timer sends a buffer that is not full: with little traffic, lines can wait minutes",
           size=13, fill=MUTED, anchor="middle")
    return s


# ---------------------------------------------------------------- tracing


@diagram("tracing")
def tracing():
    s = Svg(1100, 520, "Tracing", "The gateway joins the client's trace, or starts one, and exports its span")
    s.legend([("blue", "request and traceparent"), ("purple", "spans")])
    c = s.node(40, 138, 190, 84, "Client", "traceparent, if it has one", "blue")
    g = s.gateway(340, 110, 380, 140, "fuseone-gw", "a span per request",
                  pills=("opentelemetry", "fuseone-timing"))
    u = s.node(850, 138, 210, 84, "Upstream", "continues the trace", "blue")
    col = s.node(340, 330, 380, 80, "OpenTelemetry Collector", "receives OTLP/HTTP batches", "purple")
    be = s.node(850, 320, 210, 100, "Jaeger · Tempo", "Zipkin, or a SaaS", "purple", "backend")
    s.arrow([right(c), left(g)], "blue", "traceparent?", label_dy=-12)
    s.arrow([right(g), left(u)], "blue", "traceparent", label_dy=-12)
    s.arrow([bottom(g), top(col)], "purple", "OTLP batches", label_dy=4)
    s.arrow([right(col), left(be)], "purple")
    s.text(530, 460, "Span: \u201cGET /orders/:id\u201d, status, attributes; fuseone-timing adds fuseone.rewrite_ms and plugin timings",
           size=13, fill=MUTED, anchor="middle")
    return s


# ---------------------------------------------------------------- event gateway


@diagram("event-gateway")
def event_gateway():
    s = Svg(1180, 660, "Event Gateway", "Topics and subjects as HTTP APIs, published through the API Gateway")
    s.legend([("blue", "HTTP"), ("purple", "Kafka or NATS"), ("green", "webhooks"), ("gray", "configuration")])
    s.group(40, 110, 250, 360, "Clients")
    apps = s.node(62, 158, 206, 70, "Apps and services", "REST produce, consume", "blue")
    web = s.node(62, 248, 206, 70, "Browsers", "SSE stream, WebSocket", "blue")
    dev = s.node(62, 338, 206, 70, "Devices", "REST produce", "blue")
    g = s.gateway(360, 140, 280, 250, "fuseone-gw", "a route per protocol", pills=("key-auth", "jwt-auth", "limit-count", "cors"))
    s.text(380, 222, "/events/orders/produce", size=13, fill="#ffffff", mono=True, opacity=0.9)
    s.text(380, 242, "/events/orders/stream", size=13, fill="#ffffff", mono=True, opacity=0.9)
    eg = s.node(760, 190, 200, 150, "Event Gateway", ":8090, private network", "purple", "the routes' upstream")
    kafka = s.node(1010, 150, 140, 90, "Kafka", "topics", "purple")
    nats = s.node(1010, 290, 140, 90, "NATS", "Core, JetStream", "purple")
    partner = s.node(1000, 430, 150, 80, "Webhook URLs", "your services", "green")
    s.group(40, 510, 760, 120, "Control plane")
    con = s.node(62, 550, 280, 64, "Console and admin API", "Event APIs, deploy", "gray")
    pg = s.node(420, 550, 280, 64, "PostgreSQL", "configuration, delivery log", "gray")
    for n in (apps, web, dev):
        s.arrow([right(n), (322, right(n)[1]), (322, 265), left(g)], "blue")
    s.arrow([right(g), left(eg)], "blue")
    s.arrow([right(eg, -40), (985, 225), (985, 195), left(kafka)], "purple", both=True)
    s.arrow([right(eg, 40), (985, 305), (985, 335), left(nats)], "purple", both=True)
    s.arrow([(930, 340), (930, 470), left(partner)], "green", "signed POST", at=0.62, label_dy=-10)
    s.arrow([top(con), (202, 490), (500, 490), bottom(g)], "gray", "deploy: routes", at=0.55, dashed=True)
    s.arrow([right(pg), (860, 582), bottom(eg, 0)], "gray", "LISTEN/NOTIFY", at=0.62, dashed=True, label_dy=-2)
    return s


@diagram("event-webhooks")
def event_webhooks():
    s = Svg(1180, 420, "Webhook delivery", "One consumer per Event API records each message for each active subscription; senders post them")
    s.legend([("purple", "messages"), ("gray", "delivery log"), ("green", "delivery"), ("red", "failure")])
    t = s.node(40, 150, 150, 84, "Topic", "Kafka or NATS", "purple")
    c = s.node(230, 150, 170, 84, "Consumer group", "…-webhook-<id>", "purple")
    f = s.node(440, 150, 160, 84, "Filter", "status == shipped", "amber")
    log = s.node(640, 150, 170, 84, "Delivery log", "PostgreSQL", "gray", "pending until done")
    snd = s.node(850, 150, 140, 84, "Sender", "every replica", "amber", "circuit open: skip")
    u = s.node(1030, 150, 120, 84, "Your URL", "signed POST", "green", "2xx: delivered")
    s.arrow([right(t), left(c)], "purple")
    s.arrow([right(c), left(f)], "purple")
    s.arrow([right(f), left(log)], "gray")
    s.arrow([right(log), left(snd)], "gray")
    s.arrow([right(snd), left(u)], "green")
    s.arrow([bottom(u), (1090, 300), (725, 300), bottom(log)], "red", "error: retry after 10 s, 30 s, 90 s", at=0.5, label_dy=-2)
    s.text(590, 360, "The message is acknowledged once its deliveries are recorded; each is sent at least once, with one X-Delivery-ID.",
           size=13, fill=MUTED, anchor="middle")
    s.text(590, 384, "After the last attempt a delivery is failed, and can be retried. Several failures in a row open the circuit for 5 minutes.",
           size=13, fill=MUTED, anchor="middle")
    return s


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fn in DIAGRAMS.items():
        with open(os.path.join(OUT, name + ".svg"), "w") as f:
            f.write(fn().render())
        print(name)


if __name__ == "__main__":
    main()

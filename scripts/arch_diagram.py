"""Architecture diagrams with the official Azure icons.

Run:  python3 scripts/arch_diagram.py

Each diagram is a function at the end of this file. It writes one SVG in to
content/<section>/. The icons from public/azure-icons/ are put inside the SVG
as data URIs, because a lesson shows its diagram as an <img>, and an SVG in an
<img> cannot load a second file.
"""
import base64
import pathlib
from xml.sax.saxutils import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
ICONS = ROOT / 'public' / 'azure-icons'
LOGOS = ROOT / 'public' / 'logos'

INK = '#232f3e'
MUTED = '#5f6b7a'
EDGE = '#545b64'
GROUP = {
    'subscription': dict(stroke='#232f3e', width=1.8),
    'resource-group': dict(stroke='#7d8998', width=1.4, fill='#fafafa'),
    'server': dict(stroke='#0f6cbd', width=1.8, fill='#f1f7fd'),
    'ai': dict(stroke='#8c4fff', width=1.8, fill='#f7f3ff'),
    'green': dict(stroke='#7aa116', width=1.4, fill='#f2f6e8'),
    'teal': dict(stroke='#00a4a6', width=1.4, fill='#e6f6f7'),
    'outside': dict(stroke='#7d8998', width=1.4, dash='6 4', fill='#fbfbfb'),
    'box': dict(stroke='#232f3e', width=1.4, fill='#ffffff'),
}


def icon_uri(name):
    for folder in (ICONS, LOGOS):
        p = folder / f'{name}.svg'
        if p.exists():
            return 'data:image/svg+xml;base64,' + base64.b64encode(p.read_bytes()).decode()
    raise FileNotFoundError(name)


class Diagram:
    def __init__(self, w, h, title, aria):
        self.w, self.h = w, h
        self.aria = aria
        self.layers = {k: [] for k in ('groups', 'edges', 'nodes', 'badges', 'notes', 'packets')}
        if title:
            self.layers['notes'].append(
                f'<text x="40" y="44" font-size="22" font-weight="700" fill="{INK}">{escape(title)}</text>')

    def group(self, kind, x, y, w, h, label, sub='', icon=None):
        st = GROUP[kind]
        dash = f' stroke-dasharray="{st["dash"]}"' if st.get('dash') else ''
        out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{st.get("fill", "none")}" '
               f'stroke="{st["stroke"]}" stroke-width="{st["width"]}"{dash}/>']
        lx = x + 14
        if icon:
            out.append(f'<image href="{icon_uri(icon)}" x="{x + 10}" y="{y + 9}" width="24" height="24"/>')
            lx = x + 42
        colour = INK if kind in ('subscription', 'resource-group', 'box', 'outside') else st['stroke']
        s = f'<tspan dx="9" font-size="12.5" font-weight="400" fill="{MUTED}">{escape(sub)}</tspan>' if sub else ''
        out.append(f'<text x="{lx}" y="{y + 26}" font-size="14.5" font-weight="700" fill="{colour}">{escape(label)}{s}</text>')
        self.layers['groups'].append(''.join(out))

    def node(self, x, y, icon, label, sub='', size=56, mono=False):
        """x, y = the centre of the icon. label and sub can have \\n."""
        out = [f'<image href="{icon_uri(icon)}" x="{x - size / 2}" y="{y - size / 2}" width="{size}" height="{size}"/>']
        ty = y + size / 2 + 19
        fam = ' class="m"' if mono else ''
        for line in label.split('\n'):
            out.append(f'<text x="{x}" y="{ty}"{fam} font-size="{13 if mono else 14}" font-weight="700" text-anchor="middle" fill="{INK}">{escape(line)}</text>')
            ty += 17
        ty -= 1
        for line in filter(None, sub.split('\n')):
            out.append(f'<text x="{x}" y="{ty}" font-size="12" text-anchor="middle" fill="{MUTED}">{escape(line)}</text>')
            ty += 15
        self.layers['nodes'].append(''.join(out))

    def chip(self, x, y, lines, w=None, tone='plain'):
        lines = lines.split('\n')
        w = w or max(len(l) for l in lines) * 7.6 + 26
        h = 16 + len(lines) * 17
        fill, stroke = {'plain': ('#ffffff', INK), 'warn': ('#fff8e6', '#d9860a'), 'ok': ('#eef7e9', '#4f8a10')}[tone]
        out = [f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>']
        for i, l in enumerate(lines):
            out.append(f'<text x="{x}" y="{y - (len(lines) - 1) * 8.5 + i * 17 + 4.5}" class="m" font-size="12.5" font-weight="700" text-anchor="middle" fill="{INK}">{escape(l)}</text>')
        self.layers['nodes'].append(''.join(out))

    def edge(self, pts, dashed=False, both=False, colour=EDGE):
        d = 'M' + ' L'.join(f'{x} {y}' for x, y in pts)
        dash = ' stroke-dasharray="6 4"' if dashed else ''
        start = ' marker-start="url(#arr)"' if both else ''
        self.layers['edges'].append(
            f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="1.8"{dash} marker-end="url(#arr)"{start}/>')

    def edge_label(self, x, y, text, anchor='middle'):
        w = len(text) * 6.6 + 14
        x0 = x - w / 2 if anchor == 'middle' else x - 7
        self.layers['badges'].append(
            f'<rect x="{x0}" y="{y - 14}" width="{w}" height="20" rx="4" fill="#ffffff"/>'
            f'<text x="{x}" y="{y}" font-size="12.5" text-anchor="{anchor}" fill="{INK}">{escape(text)}</text>')

    def badge(self, x, y, n):
        self.layers['badges'].append(
            f'<circle cx="{x}" cy="{y}" r="12" fill="{INK}" stroke="#ffffff" stroke-width="2"/>'
            f'<text x="{x}" y="{y + 4.5}" font-size="13" font-weight="700" text-anchor="middle" fill="#ffffff">{n}</text>')

    def packets(self, paths, slot=1.3):
        """Animation: an orange dot moves along each path in turn, then the cycle starts again."""
        total = slot * len(paths)
        for i, pts in enumerate(paths):
            a, b = round(i / len(paths), 4), round((i + 1) / len(paths), 4)
            d = 'M' + ' L'.join(f'{x} {y}' for x, y in pts)
            self.layers['packets'].append(
                f'<circle class="pkt" r="7" fill="#e8590c" stroke="#ffffff" stroke-width="2" opacity="0">'
                f'<animateMotion dur="{total}s" repeatCount="indefinite" calcMode="linear" path="{d}" '
                f'keyPoints="0;0;1;1" keyTimes="0;{a};{b};1"/>'
                f'<animate attributeName="opacity" dur="{total}s" repeatCount="indefinite" calcMode="discrete" '
                f'values="0;1;0" keyTimes="0;{a};{b}"/></circle>')

    def steps(self, x, y, rows, w, gap=34):
        """A numbered list under the picture: rows = [(bold, rest), ...]."""
        for i, (bold, rest) in enumerate(rows):
            cy = y + i * gap
            self.badge(x + 12, cy, i + 1)
            self.layers['notes'].append(
                f'<text x="{x + 36}" y="{cy + 5}" font-size="14" fill="{INK}"><tspan font-weight="700">{escape(bold)}</tspan>'
                f'<tspan dx="8" fill="{MUTED}">{escape(rest)}</tspan></text>')

    def write(self, path):
        body = ''.join(''.join(self.layers[k]) for k in ('groups', 'edges', 'nodes', 'badges', 'notes', 'packets'))
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{escape(self.aria, {chr(34): "&quot;"})}">'
            '<style>text{font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",sans-serif}'
            '.m{font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace}'
            '@media (prefers-reduced-motion: reduce){.pkt{display:none}}</style>'
            f'<defs><marker id="arr" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0 .5L10 5L0 9.5z" fill="{EDGE}"/></marker></defs>'
            f'<rect width="{self.w}" height="{self.h}" fill="#ffffff"/>{body}</svg>\n')
        out = ROOT / path
        out.write_text(svg)
        print('wrote', path, f'{len(svg) // 1024} KB')


# ---------------------------------------------------------------- diagrams

def model_access_chain():
    d = Diagram(1200, 650, 'The database calls a model, with no password', (
        'An Azure subscription with a resource group. In it, an Azure SQL logical server that contains a SQL database, '
        'and a Microsoft Foundry resource that contains a deployment of the model text-embedding-3-small. '
        'Step 1: deploy the model in the Foundry resource. '
        'Step 2: turn on the system-assigned managed identity of the SQL server, not of the database. Microsoft Entra ID holds the identity. '
        'Step 3: on the Foundry resource, in Access control (IAM), give the role Cognitive Services OpenAI User to that identity. '
        'Step 4: the database calls the endpoint of the deployment with a token from Microsoft Entra ID. No key is stored.'))
    d.group('subscription', 40, 66, 1120, 420, 'Subscription', icon='subscription')
    d.group('resource-group', 56, 106, 1088, 364, 'Resource group', 'dp800-rg', icon='resource-group')

    d.group('server', 80, 152, 420, 300, 'Azure SQL logical server', 'dp800-server', icon='sql-server')
    d.node(180, 262, 'sql-database', 'SQL database', 'runs the T-SQL')
    d.node(390, 262, 'managed-identity', 'Managed identity', 'system-assigned\nStatus: On')

    d.group('ai', 700, 152, 420, 300, 'Foundry resource', 'dp800-foundry', icon='foundry')
    d.node(810, 262, 'azure-openai', 'text-embedding-3-small', 'a deployment\nwith an endpoint (URL)', mono=True)
    d.node(1020, 262, 'roles', 'Access control (IAM)', 'Cognitive Services\nOpenAI User')

    d.chip(600, 204, 'Microsoft\nEntra ID', w=112)

    # 2: the identity is an object in Entra ID
    d.edge([(424, 250), (500, 250), (540, 216)], dashed=True)
    # 3: the role on the Foundry resource is for that identity
    d.edge([(1020, 228), (1020, 188), (700, 188), (660, 200)], dashed=True)
    # 4: the call
    d.edge([(180, 344), (180, 420), (810, 420), (810, 362)])
    d.edge_label(600, 424, 'HTTPS call with a token · no key')

    d.badge(772, 230, 1)
    d.badge(428, 222, 2)
    d.badge(984, 230, 3)
    d.badge(180, 386, 4)

    d.steps(56, 520, [
        ('Deploy the model.', 'In Microsoft Foundry. A model in the catalog cannot be called.'),
        ('Turn on the managed identity.', 'On the SERVER: Security › Identity. Not on the database.'),
        ('Give the identity a role.', 'On the FOUNDRY RESOURCE: Access control (IAM) › Cognitive Services OpenAI User.'),
        ('The database calls the model.', 'Entra ID gives a token for the identity. Nothing secret is stored.'),
    ], 1088)
    d.write('content/13-models-and-embeddings/model-3-access-chain.svg')


def model_objects_chain():
    d = Diagram(1200, 600, 'Four T-SQL steps: from a key to a vector', (
        'Inside the SQL database there are three objects. Step 1: a database master key, one for each database, which encrypts the credentials. '
        'Step 2: a database scoped credential. Its name is the URL of the Foundry or Azure OpenAI endpoint, and its identity is Managed Identity. '
        'Step 3: an external model, which has the location, that is the full URL of the deployment in the Foundry resource, the API format, the model type, the model name and the credential. '
        'Step 4: the function AI_GENERATE_EMBEDDINGS with USE MODEL calls the external model and gives a vector.'))
    d.group('server', 40, 66, 720, 340, 'Azure SQL logical server', 'has the managed identity', icon='sql-server')
    d.group('box', 60, 112, 680, 276, 'SQL database', 'not master', icon='sql-database')
    d.chip(150, 216, 'MASTER KEY', w=130)
    d.chip(350, 216, 'DATABASE SCOPED\nCREDENTIAL', w=160)
    d.chip(590, 216, 'EXTERNAL\nMODEL', w=130)
    d.chip(590, 330, 'AI_GENERATE_EMBEDDINGS', w=210, tone='ok')
    d.edge([(215, 216), (268, 216)])
    d.edge_label(242, 198, 'encrypts')
    d.edge([(525, 216), (432, 216)])
    d.edge_label(478, 198, 'uses')
    d.edge([(590, 311), (590, 243)])
    d.edge_label(600, 282, 'USE MODEL', anchor='start')

    d.group('ai', 840, 66, 320, 340, 'Foundry resource', icon='foundry')
    d.node(1000, 206, 'azure-openai', 'text-embedding-3-small', 'the deployment', mono=True)
    d.edge([(655, 216), (966, 216)])
    d.edge_label(800, 198, 'LOCATION = the URL')
    d.edge([(1000, 300), (1000, 330), (697, 330)], dashed=True)
    d.edge_label(850, 348, 'the vector comes back')

    d.badge(150, 172, 1)
    d.badge(350, 172, 2)
    d.badge(590, 172, 3)
    d.badge(468, 330, 4)

    d.steps(56, 440, [
        ('CREATE MASTER KEY', 'One for each database. If the database has one, do not make a second.'),
        ('CREATE DATABASE SCOPED CREDENTIAL', 'Its name is the URL of the endpoint. IDENTITY = \'Managed Identity\'.'),
        ('CREATE EXTERNAL MODEL', 'LOCATION, API_FORMAT, MODEL_TYPE, MODEL, CREDENTIAL.'),
        ('AI_GENERATE_EMBEDDINGS(text USE MODEL name)', 'Calls the model and gives the vector.'),
    ], 1088)
    d.write('content/13-models-and-embeddings/model-5-objects-chain.svg')


def model_chunk_pipeline():
    d = Diagram(1200, 470, 'From a table of text to a table of vectors', (
        'Inside the SQL database. Step 1: the table Reviews goes through AI_GENERATE_CHUNKS with CROSS APPLY. '
        'This runs in the database engine and uses no external model. A short text gives one row, a long text gives many rows. '
        'Step 2: each chunk goes to the embedding model in the Foundry resource with AI_GENERATE_EMBEDDINGS, one vector for each chunk. '
        'Step 3: a new table ReviewChunks stores the id of the review, the chunk and its vector.'))
    d.group('server', 40, 66, 830, 250, 'SQL database', icon='sql-database')
    d.chip(150, 196, 'dbo.Reviews\nid · review', w=150)
    d.chip(400, 196, 'AI_GENERATE_CHUNKS\nwith CROSS APPLY', w=200, tone='ok')
    d.chip(720, 196, 'dbo.ReviewChunks\nid · chunk · vector', w=210)
    d.edge([(225, 196), (298, 196)])
    d.edge([(500, 196), (613, 196)])
    d.edge_label(556, 178, 'chunk rows')
    d.group('ai', 950, 66, 210, 250, 'Foundry', icon='foundry')
    d.node(1055, 176, 'azure-openai', 'embedding model')
    d.edge([(825, 186), (1021, 186)], both=True)
    d.badge(400, 152, 1)
    d.badge(910, 186, 2)
    d.badge(720, 152, 3)
    d.steps(56, 350, [
        ('Divide.', 'AI_GENERATE_CHUNKS runs in the database engine. It needs no external model.'),
        ('Embed.', 'AI_GENERATE_EMBEDDINGS sends each chunk to the model.'),
        ('Store.', 'A new table: the id of the source row, the chunk, and the vector of that chunk.'),
    ], 1088)
    d.write('content/13-models-and-embeddings/model-9-chunk-pipeline.svg')


def model_chatbot_flow():
    d = Diagram(1200, 680, 'One question, six steps: "I am looking for gym shoes"', (
        'The flow of one question in a shopping chat bot. Step 1: the customer writes I am looking for gym shoes in the ordering app. '
        'Step 2: the app calls a stored procedure in the SQL database. '
        'Step 3: the procedure sends the question to the embedding model in the Foundry resource and gets a vector. '
        'Step 4: the procedure does a vector search in the table ProductChunks, joined to the table Products with filters such as in stock, and keeps the five nearest products. '
        'Step 5: the procedure sends the question and those five products to the chat model, which writes an answer from them. '
        'Step 6: the answer goes back to the customer.'))
    d.node(90, 210, 'users', 'Customer', '"I am looking for\ngym shoes"')
    d.node(262, 210, 'app-service', 'Ordering app', 'web or phone')
    d.group('server', 380, 80, 420, 330, 'SQL database', icon='sql-database')
    d.chip(590, 166, 'dbo.FindProducts\nstored procedure', w=200, tone='ok')
    d.chip(488, 326, 'dbo.ProductChunks\nchunk · vector', w=186)
    d.chip(692, 326, 'dbo.Products\nprice · stock · size', w=196)
    d.group('ai', 880, 80, 280, 330, 'Foundry resource', icon='foundry')
    d.node(1020, 160, 'azure-openai', 'embedding model', 'text → vector')
    d.node(1020, 312, 'azure-openai', 'chat model', 'text → answer')

    d.edge([(126, 210), (226, 210)], both=True)
    d.edge([(298, 210), (345, 210), (345, 166), (486, 166)], both=True)
    d.edge([(694, 156), (984, 156)], both=True)
    d.edge([(560, 195), (500, 296)])
    d.edge([(620, 195), (680, 296)])
    d.edge([(694, 178), (840, 178), (840, 312), (984, 312)], both=True)

    d.badge(158, 210, 1)
    d.badge(196, 210, 6)
    d.badge(345, 188, 2)
    d.badge(900, 156, 3)
    d.badge(590, 246, 4)
    d.badge(840, 250, 5)

    d.steps(56, 446, [
        ('The question.', 'Free text, in the words of the customer.'),
        ('The app calls the database.', 'One stored procedure does the work. The app has no model key.'),
        ('Embed the question.', 'The SAME embedding model that made the vectors of the products.'),
        ('Search.', 'Nearest vectors + normal filters (in stock, size, price). Keep the top 5.'),
        ('Generate.', 'The chat model gets the question AND the 5 products, and answers only from them.'),
        ('The answer.', 'Real products, real prices, from the database of today.'),
    ], 1088)
    d.write('content/13-models-and-embeddings/model-11-chatbot-flow.svg')


def search_vector_dimensions():
    d = Diagram(1200, 630, 'The number in vector(n) comes from the model', (
        'Three embedding models in a Foundry resource and the vector column that each one needs in the SQL database. '
        'text-embedding-3-small gives 1,536 numbers, so the column is vector(1536), and it fits. '
        'text-embedding-ada-002 gives 1,536 numbers, so the column is vector(1536), and it fits. '
        'text-embedding-3-large gives 3,072 numbers. A vector column with float32 has a maximum of 1,998 dimensions, so vector(3072) is an error. '
        'Two ways to solve it: ask the model for fewer dimensions, or use float16, a preview feature with a maximum of 3,996 dimensions.'))
    d.group('ai', 40, 66, 340, 440, 'Foundry resource', icon='foundry')
    d.group('server', 560, 66, 600, 440, 'SQL database', 'vector column · float32 · maximum 1,998', icon='sql-database')
    rows = [(150, 'text-embedding-3-small', '1,536 numbers', 'vector(1536)\nfits', 'ok'),
            (280, 'text-embedding-ada-002', '1,536 numbers', 'vector(1536)\nfits', 'ok'),
            (410, 'text-embedding-3-large', '3,072 numbers', 'vector(3072)\nERROR: more than 1,998', 'warn')]
    for y, name, n, chip, tone in rows:
        d.node(210, y, 'azure-openai', name, size=44, mono=True)
        d.chip(860, y, chip, w=300, tone=tone)
        d.edge([(240, y), (704, y)])
        d.edge_label(470, y + 4, n)
    d.steps(56, 546, [
        ('Ask the model for fewer dimensions.', 'For example 1,024. The text-embedding-3 models can give a shorter vector.'),
        ('Or use float16.', 'A preview feature: 2 bytes for each number, and a maximum of 3,996 dimensions.'),
    ], 1088)
    d.write('content/14-intelligent-search/search-1-vector-dimensions.svg')


def search_store_loop():
    d = Diagram(1200, 630, 'The loop that fills the vector column', (
        'An animated loop inside the SQL database, in the stored procedure UpdateReviewEmbeddings. '
        'Step 1: select only the rows that have a review and no embedding. '
        'Step 2: UPDATE TOP (10) takes a batch of ten rows. '
        'Step 3: the embedding model in the Foundry resource gives one vector for each row, and the UPDATE stores them. '
        'Step 4: @@ROWCOUNT gives the number of rows that the UPDATE changed. '
        'Step 5: if it is more than zero, WAITFOR DELAY and then the next batch. If it is zero, the loop stops.'))
    d.group('server', 40, 66, 760, 330, 'SQL database', 'procedure dbo.UpdateReviewEmbeddings', icon='sql-database')
    d.chip(190, 170, 'rows WHERE\nembedding IS NULL', w=200)
    d.chip(520, 170, 'UPDATE TOP (10)\nSET embedding = …', w=230, tone='ok')
    d.chip(520, 320, '@@ROWCOUNT > 0 ?', w=200)
    d.chip(190, 320, 'WAITFOR DELAY', w=170, tone='warn')
    d.chip(735, 320, 'END', w=70)
    d.group('ai', 880, 66, 280, 330, 'Foundry resource', icon='foundry')
    d.node(1020, 172, 'azure-openai', 'embedding model', 'one vector for each row')
    loop = [
        [(292, 170), (402, 170)],
        [(637, 162), (988, 162)],
        [(988, 182), (638, 182)],
        [(520, 197), (520, 301)],
        [(418, 320), (278, 320)],
        [(190, 293), (190, 198)],
    ]
    for pts in loop:
        d.edge(pts)
    d.edge([(622, 320), (697, 320)])
    d.edge_label(660, 304, 'no')
    d.edge_label(385, 304, 'yes')
    d.badge(190, 132, 1)
    d.badge(520, 132, 2)
    d.badge(810, 162, 3)
    d.badge(520, 250, 4)
    d.badge(320, 320, 5)
    d.packets(loop)
    d.steps(56, 436, [
        ('Select the work.', 'Only rows with a review and with no embedding. Rows that are done are not sent again.'),
        ('A small batch.', 'UPDATE TOP (10): ten rows, so ten calls to the model.'),
        ('The model.', 'AI_GENERATE_EMBEDDINGS gives the vector, and the UPDATE stores it in the row.'),
        ('Count.', '@@ROWCOUNT = the number of rows that the last statement changed.'),
        ('Repeat or stop.', 'More than 0: wait, then the next batch. 0: all rows are done.'),
    ], 1088)
    d.write('content/14-intelligent-search/search-3-store-loop.svg')


def search_rowcount_run():
    """105 rows fill in batches of 10. Hand-made animation, no icons."""
    T, n = 12, 11
    seg, parts, css = 92, [], []
    for i in range(n):
        x = 62 + i * (seg + 6)
        w = seg if i < 10 else seg // 2
        a = round((i + 0.6) / (n + 3), 4)
        css.append(f'.b{i}{{animation:b{i} {T}s infinite}}@keyframes b{i}{{0%,{a * 100:.1f}%{{fill:#e9ebed}}{a * 100 + 0.1:.1f}%,100%{{fill:#4f8a10}}}}')
        parts.append(
            f'<rect class="b{i}" x="{x}" y="118" width="{w}" height="46" rx="4" fill="#4f8a10" stroke="#7d8998" stroke-width="1.2"/>'
            f'<text x="{x + w / 2}" y="186" font-size="12" text-anchor="middle" fill="#5f6b7a">pass {i + 1}</text>'
            f'<text x="{x + w / 2}" y="206" class="m" font-size="14" font-weight="700" text-anchor="middle" fill="#232f3e">{10 if i < 10 else 5}</text>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 470" role="img" aria-label="An animation of the loop on a table of 105 rows with batches of 10. Passes 1 to 10 each update 10 rows, so @@ROWCOUNT is 10. Pass 11 updates the last 5 rows, so @@ROWCOUNT is 5. Pass 12 finds no row with an empty embedding, so @@ROWCOUNT is 0 and the loop stops. The start value of the variable must be more than 0. If it starts at 0, the condition WHILE @rows greater than 0 is false at the first test and the loop never runs.">
<style>text{{font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",sans-serif}}.m{{font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace}}{"".join(css)}@media (prefers-reduced-motion: reduce){{rect{{animation:none!important}}}}</style>
<rect width="1200" height="470" fill="#ffffff"/>
<text x="40" y="44" font-size="22" font-weight="700" fill="#232f3e">105 rows, batches of 10: what @@ROWCOUNT gives in each pass</text>
<rect x="40" y="66" width="1120" height="180" rx="6" fill="#fafafa" stroke="#7d8998" stroke-width="1.4"/>
<text x="62" y="98" font-size="13" fill="#5f6b7a">Each box is one pass of the loop. Green = the rows have an embedding. The number is @@ROWCOUNT.</text>
{"".join(parts)}
<rect x="1094" y="118" width="46" height="46" rx="4" fill="#ffffff" stroke="#b3392b" stroke-width="1.6" stroke-dasharray="4 3"/>
<text x="1117" y="186" font-size="12" text-anchor="middle" fill="#8a2a1f">pass 12</text>
<text x="1117" y="206" class="m" font-size="14" font-weight="700" text-anchor="middle" fill="#8a2a1f">0</text>
<text x="1117" y="230" font-size="12" font-weight="700" text-anchor="middle" fill="#8a2a1f">stop</text>
<rect x="40" y="266" width="550" height="180" rx="6" fill="#fde8e4" stroke="#b3392b" stroke-width="1.4"/>
<text x="62" y="296" font-size="15" font-weight="700" fill="#8a2a1f">Wrong: the variable starts at 0</text>
<text x="62" y="328" class="m" font-size="13.5" font-weight="700" fill="#232f3e">DECLARE @rows int = 0;</text>
<text x="62" y="350" class="m" font-size="13.5" font-weight="700" fill="#232f3e">WHILE @rows &gt; 0 …</text>
<text x="62" y="388" font-size="13.5" fill="#232f3e">The first test is 0 &gt; 0 = false.</text>
<text x="62" y="412" font-size="13.5" fill="#232f3e">The loop never runs. No error, and no embeddings.</text>
<rect x="610" y="266" width="550" height="180" rx="6" fill="#eef7e9" stroke="#4f8a10" stroke-width="1.4"/>
<text x="632" y="296" font-size="15" font-weight="700" fill="#35600a">Correct: a start value that is more than 0</text>
<text x="632" y="328" class="m" font-size="13.5" font-weight="700" fill="#232f3e">DECLARE @rows int = 1;</text>
<text x="632" y="350" class="m" font-size="13.5" font-weight="700" fill="#232f3e">WHILE @rows &gt; 0 …  SET @rows = @@ROWCOUNT;</text>
<text x="632" y="388" font-size="13.5" fill="#232f3e">The first test is true, so the first batch runs.</text>
<text x="632" y="412" font-size="13.5" fill="#232f3e">After that, the real count decides.</text>
</svg>
'''
    (ROOT / 'content/14-intelligent-search/search-4-rowcount-run.svg').write_text(svg)
    print('wrote search-4-rowcount-run.svg')


def search_enn_ann():
    """Animation: exact search measures every row, approximate search walks a graph."""
    import math
    import random
    rnd = random.Random(11)
    pts = []
    for gy in range(5):
        for gx in range(7):
            pts.append((70 + gx * 68 + rnd.randint(-20, 20), 70 + gy * 62 + rnd.randint(-18, 18)))
    q = (372, 236)
    dist = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])
    order = sorted(range(len(pts)), key=lambda i: dist(pts[i], q))
    top = order[:3]
    n = len(pts)
    T = 12
    css, enn, ann = [], [], []

    def step(name, at):
        css.append(f'.{name}{{animation:{name} {T}s infinite}}@keyframes {name}{{0%,{at:.1f}%{{opacity:0}}{at + 0.3:.1f}%,100%{{opacity:1}}}}')

    # exact: a line to every point, one after the other
    for k, i in enumerate(sorted(range(n), key=lambda i: (pts[i][1] // 62, pts[i][0]))):
        step(f'e{k}', 4 + k * 1.6)
        x, y = pts[i]
        enn.append(f'<line class="e{k}" x1="{q[0]}" y1="{q[1]}" x2="{x}" y2="{y}" stroke="#e8590c" stroke-width="1.3" opacity="1"/>')
    # approximate: a graph, and a greedy walk on it
    nb = {i: sorted((j for j in range(n) if j != i), key=lambda j: dist(pts[i], pts[j]))[:4] for i in range(n)}
    edges = {tuple(sorted((i, j))) for i in nb for j in nb[i]}
    for i, j in sorted(edges):
        ann.append(f'<line x1="{pts[i][0]}" y1="{pts[i][1]}" x2="{pts[j][0]}" y2="{pts[j][1]}" stroke="#c3cad3" stroke-width="1"/>')
    adj = {i: set() for i in range(n)}
    for i, j in edges:
        adj[i].add(j)
        adj[j].add(i)
    cur = max(range(n), key=lambda i: dist(pts[i], q))
    path, seen = [cur], {cur}
    while True:
        seen |= adj[cur]
        best = min(adj[cur], key=lambda j: dist(pts[j], q))
        if dist(pts[best], q) >= dist(pts[cur], q):
            break
        path.append(best)
        cur = best
    for k in range(len(path) - 1):
        step(f'a{k}', 8 + k * 9)
        a, b = pts[path[k]], pts[path[k + 1]]
        ann.append(f'<line class="a{k}" x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#e8590c" stroke-width="3.5"/>')
    step('fin', 70)

    def dots(visited):
        out = []
        for i, (x, y) in enumerate(pts):
            fill = '#0f6cbd' if (visited is None or i in visited) else '#b9c2cc'
            out.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{fill}"/>')
            if i in top:
                out.append(f'<circle class="fin" cx="{x}" cy="{y}" r="12" fill="none" stroke="#4f8a10" stroke-width="3"/>')
        out.append(f'<circle cx="{q[0]}" cy="{q[1]}" r="9" fill="#e8590c" stroke="#fff" stroke-width="2"/>')
        return ''.join(out)

    entry = pts[path[0]]
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 600" role="img" aria-label="An animation that compares two ways to find the nearest vectors. On the left, exact nearest neighbor search, ENN or KNN, with VECTOR_DISTANCE. It draws a line from the question to every one of the {n} rows, one after the other, so it measures all {n} rows, and then the three nearest are marked. The result is always correct, and the work grows with the table. On the right, approximate nearest neighbor search, ANN, with a vector index and VECTOR_SEARCH. The rows are connected in a graph. The search starts at one entry point, and at each step it moves to the connected row that is nearest to the question. After {len(path) - 1} steps it arrives near the question, and it measured only {len(seen)} of the {n} rows. The result is nearly always the same three rows, and it is much faster on a large table.">
<style>text{{font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",sans-serif}}.m{{font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace}}{"".join(css)}@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}</style>
<rect width="1200" height="600" fill="#ffffff"/>
<text x="40" y="44" font-size="22" font-weight="700" fill="#232f3e">Exact or approximate: how many rows does the search measure?</text>
<rect x="40" y="66" width="550" height="510" rx="6" fill="#fafafa" stroke="#7d8998" stroke-width="1.4"/>
<text x="62" y="98" font-size="16" font-weight="700" fill="#232f3e">Exact: ENN / KNN <tspan class="m" font-size="13" dx="8" fill="#5f6b7a">VECTOR_DISTANCE</tspan></text>
<g transform="translate(50,104)">{"".join(enn)}{dots(None)}</g>
<text x="62" y="486" font-size="14" font-weight="700" fill="#b3450a">Measures {n} of {n} rows.</text>
<text x="62" y="512" font-size="13.5" fill="#232f3e">Always the correct nearest rows. No index.</text>
<text x="62" y="536" font-size="13.5" fill="#232f3e">The work grows with the table.</text>
<text x="62" y="560" font-size="13.5" font-weight="700" fill="#232f3e">Use: a small table, or a small set after a filter.</text>
<rect x="610" y="66" width="550" height="510" rx="6" fill="#f1f7fd" stroke="#0f6cbd" stroke-width="1.6"/>
<text x="632" y="98" font-size="16" font-weight="700" fill="#0f6cbd">Approximate: ANN <tspan class="m" font-size="13" dx="8" fill="#5f6b7a">vector index + VECTOR_SEARCH</tspan></text>
<g transform="translate(620,104)">{"".join(ann)}{dots(seen)}
<text x="{entry[0]}" y="{entry[1] - 12}" font-size="12" font-weight="700" text-anchor="middle" fill="#b3450a">start</text></g>
<text x="632" y="486" font-size="14" font-weight="700" fill="#b3450a">Measures {len(seen)} of {n} rows: only along the path.</text>
<text x="632" y="512" font-size="13.5" fill="#232f3e">The index is a graph (DiskANN). The search walks it.</text>
<text x="632" y="536" font-size="13.5" fill="#232f3e">Nearly always the same rows. Sometimes it misses one.</text>
<text x="632" y="560" font-size="13.5" font-weight="700" fill="#232f3e">Use: a large table that needs a fast answer.</text>
</svg>
'''
    (ROOT / 'content/14-intelligent-search/search-8-enn-ann.svg').write_text(svg)
    print('wrote search-8-enn-ann.svg', len(path) - 1, 'hops', len(seen), 'measured of', n)


def search_three_searches():
    # Animation: the same question in three types of search.
    rows = ['Gym shoes, black, size 42', 'Indoor training sneaker', 'Cleaner for gym shoes',
            'Running shoe X-200', 'Yoga mat', 'Coffee machine']
    cols = [
        ('Full-text search', 'the WORDS', '#0f6cbd', '#f1f7fd', {0: 'has "gym shoes"', 2: 'has "gym shoes"'}, 40),
        ('Vector search', 'the MEANING', '#8c4fff', '#f7f3ff', {0: 'near', 1: 'near', 3: 'near'}, 420),
        ('Hybrid search', 'the two, as one list', '#4f8a10', '#eef7e9', {0: 'in the two lists', 1: 'meaning', 2: 'words', 3: 'meaning'}, 800),
    ]
    T, css, body, k = 12, [], [], 0
    for ci, (title, sub, stroke, fill, found, x) in enumerate(cols):
        body.append(f'<rect x="{x}" y="118" width="360" height="356" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>'
                    f'<text x="{x + 20}" y="150" font-size="17" font-weight="700" fill="{stroke}">{title}</text>'
                    f'<text x="{x + 340}" y="150" font-size="12.5" font-weight="700" text-anchor="end" fill="#5f6b7a">looks at {sub}</text>')
        for ri, name in enumerate(rows):
            y = 168 + ri * 49
            body.append(f'<rect x="{x + 14}" y="{y}" width="332" height="42" rx="5" fill="#ffffff" stroke="#d5dbdb" stroke-width="1.2"/>')
            if ri in found:
                at = 6 + ci * 26 + list(found).index(ri) * 5
                css.append(f'.f{k}{{animation:f{k} {T}s infinite}}@keyframes f{k}{{0%,{at}%{{opacity:0}}{at + 1}%,100%{{opacity:1}}}}')
                body.append(f'<g class="f{k}"><rect x="{x + 14}" y="{y}" width="332" height="42" rx="5" fill="#ffffff" stroke="{stroke}" stroke-width="2.4"/>'
                            f'<text x="{x + 334}" y="{y + 26}" font-size="11.5" font-weight="700" text-anchor="end" fill="{stroke}">{found[ri]}</text></g>')
                k += 1
                body.append(f'<text x="{x + 28}" y="{y + 26}" font-size="13.5" font-weight="700" fill="#232f3e">{name}</text>')
            else:
                body.append(f'<text x="{x + 28}" y="{y + 26}" font-size="13.5" fill="#9aa5b1">{name}</text>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 580" role="img" aria-label="An animation of one question, gym shoes, in three types of search on the same six products. Full-text search looks at the words. It finds Gym shoes black size 42 and Cleaner for gym shoes, because the two have the words gym shoes. It does not find Indoor training sneaker. Vector search looks at the meaning. It finds Gym shoes black size 42, Indoor training sneaker and Running shoe X-200. It does not find the cleaner. Hybrid search does the two and joins them in one list: Gym shoes black size 42 is first because it is in the two lists, then the sneaker, the cleaner and the running shoe. For a product code such as GS-4420, full-text search finds the exact code and vector search does not.">
<style>text{{font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",sans-serif}}.m{{font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace}}{"".join(css)}@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}</style>
<rect width="1200" height="580" fill="#ffffff"/>
<text x="40" y="44" font-size="22" font-weight="700" fill="#232f3e">One question, three types of search</text>
<rect x="470" y="62" width="260" height="40" rx="20" fill="#e8590c"/>
<text x="600" y="88" font-size="15" font-weight="700" text-anchor="middle" fill="#ffffff">the question: "gym shoes"</text>
{"".join(body)}
<rect x="40" y="494" width="1120" height="62" rx="6" fill="#fafafa" stroke="#7d8998" stroke-width="1.4"/>
<text x="600" y="520" font-size="14" font-weight="700" text-anchor="middle" fill="#232f3e">A different question: the product code "GS-4420"</text>
<text x="600" y="543" font-size="13" text-anchor="middle" fill="#5f6b7a">Full-text search finds the exact code. Vector search does not: a code has no meaning to compare.</text>
</svg>
'''
    (ROOT / 'content/14-intelligent-search/search-9-three-searches.svg').write_text(svg)
    print('wrote search-9-three-searches.svg')


def search_fulltext_parts():
    d = Diagram(1200, 600, 'Full-text search: a catalog, an index, and a key', (
        'An animated picture of the parts of full-text search inside a SQL database. '
        'Step 1: a full-text catalog is the container. Step 2: a full-text index is in the catalog. It is made on the text column review of the table Reviews, and there is one full-text index for each table. '
        'Step 3: a word breaker and a stemmer for the language of the column divide the text in to words, and the index stores for each word the rows that have it, for example keyboard in rows 1, 7 and 42. '
        'Step 4: the key index, the unique single-column index PK_Reviews, tells the full-text index which row each word comes from. Change tracking keeps the index up to date when the rows change.'))
    d.group('server', 40, 66, 1120, 330, 'SQL database', icon='sql-database')
    d.chip(170, 200, 'dbo.Reviews\nreview (text)', w=190)
    d.chip(440, 200, 'word breaker\n+ stemmer', w=170, tone='warn')
    d.group('box', 640, 112, 490, 250, 'Full-text catalog', 'the container', icon=None)
    d.chip(885, 212, 'FULL-TEXT INDEX\nkeyboard → 1, 7, 42\nslow → 1, 19', w=250, tone='ok')
    d.chip(170, 330, 'PK_Reviews\nthe KEY INDEX', w=190)
    flow = [
        [(266, 200), (353, 200)],
        [(526, 200), (758, 200)],
        [(266, 330), (885, 330), (885, 248)],
    ]
    for pts in flow:
        d.edge(pts)
    d.edge_label(440, 252, 'LANGUAGE 1033')
    d.edge_label(520, 316, 'which row?')
    d.badge(1104, 136, 1)
    d.badge(885, 166, 2)
    d.badge(440, 162, 3)
    d.badge(360, 330, 4)
    d.packets(flow, slot=1.6)
    d.steps(56, 430, [
        ('CREATE FULLTEXT CATALOG', 'The container for full-text indexes. AS DEFAULT makes it the default catalog.'),
        ('CREATE FULLTEXT INDEX ON table (columns)', 'A maximum of ONE full-text index for each table.'),
        ('LANGUAGE', 'Selects the word breaker (word borders) and the stemmer (swim, swims, swam).'),
        ('KEY INDEX', 'A unique, single-column, NOT NULL index. Usually the primary key. Integer is best.'),
    ], 1088)
    d.write('content/14-intelligent-search/search-10-fulltext-parts.svg')


def search_rrf():
    # Animation: two ranked lists become one list with reciprocal rank fusion.
    col = {59: ('#4f8a10', '#eef7e9'), 60: ('#0f6cbd', '#f1f7fd'), 12: ('#d9860a', '#fff8e6'), 31: ('#8c4fff', '#f7f3ff')}
    left = [(1, 12), (3, 59), (11, 60)]
    mid = [(1, 60), (2, 31), (3, 59)]
    res = [(59, '1/63 + 1/63', '0.0317'), (60, '1/71 + 1/61', '0.0305'), (12, '1/61 + 0', '0.0164'), (31, '0 + 1/62', '0.0161')]
    T, css, b = 12, [], []
    for i in range(4):
        at = 8 + i * 20
        css.append(f'.s{i}{{animation:s{i} {T}s infinite}}@keyframes s{i}{{0%,{at}%{{opacity:0}}{at + 1}%,100%{{opacity:1}}}}')
    step = {rid: i for i, (rid, _, _) in enumerate(res)}

    def lst(x, title, sub, rows):
        b.append(f'<rect x="{x}" y="66" width="310" height="330" rx="6" fill="#fafafa" stroke="#7d8998" stroke-width="1.4"/>'
                 f'<text x="{x + 18}" y="96" font-size="15.5" font-weight="700" fill="#232f3e">{title}</text>'
                 f'<text x="{x + 18}" y="116" font-size="12" fill="#5f6b7a">{sub}</text>'
                 f'<text x="{x + 30}" y="142" font-size="11" font-weight="700" letter-spacing=".07em" fill="#5f6b7a">RANK</text>'
                 f'<text x="{x + 120}" y="142" font-size="11" font-weight="700" letter-spacing=".07em" fill="#5f6b7a">ROW</text>')
        for k, (rank, rid) in enumerate(rows):
            y = 152 + k * 56
            st, fl = col[rid]
            b.append(f'<rect x="{x + 14}" y="{y}" width="282" height="46" rx="5" fill="#ffffff" stroke="#d5dbdb" stroke-width="1.2"/>'
                     f'<rect class="s{step[rid]}" x="{x + 14}" y="{y}" width="282" height="46" rx="5" fill="{fl}" stroke="{st}" stroke-width="2.4"/>'
                     f'<text x="{x + 44}" y="{y + 29}" class="m" font-size="15" font-weight="700" text-anchor="middle" fill="#232f3e">{rank}</text>'
                     f'<text x="{x + 120}" y="{y + 29}" class="m" font-size="15" font-weight="700" fill="#232f3e">id {rid}</text>')
        b.append(f'<text x="{x + 155}" y="356" font-size="12.5" text-anchor="middle" fill="#5f6b7a">… the top 15 rows</text>')

    lst(40, 'Full-text search', 'FREETEXTTABLE · rank by [RANK] DESC', left)
    lst(370, 'Vector search', 'VECTOR_SEARCH · rank by distance', mid)
    b.append('<text x="705" y="236" font-size="30" font-weight="700" text-anchor="middle" fill="#545b64">→</text>'
             '<rect x="730" y="66" width="430" height="330" rx="6" fill="#ffffff" stroke="#232f3e" stroke-width="1.8"/>'
             '<text x="748" y="96" font-size="15.5" font-weight="700" fill="#232f3e">Fused: one list</text>'
             '<text x="748" y="116" font-size="12" fill="#5f6b7a">FULL OUTER JOIN on id · ORDER BY score DESC</text>'
             '<text x="760" y="142" font-size="11" font-weight="700" letter-spacing=".07em" fill="#5f6b7a">ROW</text>'
             '<text x="850" y="142" font-size="11" font-weight="700" letter-spacing=".07em" fill="#5f6b7a">FULL-TEXT + VECTOR</text>'
             '<text x="1080" y="142" font-size="11" font-weight="700" letter-spacing=".07em" fill="#5f6b7a">SCORE</text>')
    for k, (rid, calc, score) in enumerate(res):
        y = 152 + k * 56
        st, fl = col[rid]
        b.append(f'<g class="s{k}"><rect x="744" y="{y}" width="402" height="46" rx="5" fill="{fl}" stroke="{st}" stroke-width="2.4"/>'
                 f'<text x="760" y="{y + 29}" class="m" font-size="15" font-weight="700" fill="#232f3e">id {rid}</text>'
                 f'<text x="850" y="{y + 29}" class="m" font-size="14" fill="#232f3e">{calc}</text>'
                 f'<text x="1080" y="{y + 29}" class="m" font-size="15" font-weight="700" fill="#232f3e">{score}</text></g>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 560" role="img" aria-label="An animation of reciprocal rank fusion. The full-text search gives a ranked list: id 12 is rank 1, id 59 is rank 3, id 60 is rank 11. The vector search gives a second ranked list: id 60 is rank 1, id 31 is rank 2, id 59 is rank 3. For each row, each list gives 1 divided by 60 plus the rank, and the two are added. id 59: 1 over 63 plus 1 over 63 is 0.0317. id 60: 1 over 71 plus 1 over 61 is 0.0305. id 12 is only in the full-text list: 1 over 61 plus 0 is 0.0164. id 31 is only in the vector list: 0 plus 1 over 62 is 0.0161. The fused list is sorted by the score from high to low. A row that is in the two lists wins over a row that is first in only one list.">
<style>text{{font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",sans-serif}}.m{{font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace}}{"".join(css)}@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}</style>
<rect width="1200" height="560" fill="#ffffff"/>
<text x="40" y="44" font-size="22" font-weight="700" fill="#232f3e">Reciprocal rank fusion: two ranked lists become one</text>
{"".join(b)}
<rect x="40" y="416" width="1120" height="120" rx="6" fill="#fff8e6" stroke="#d9860a" stroke-width="1.6"/>
<text x="62" y="450" font-size="15" fill="#232f3e"><tspan font-weight="700">score</tspan> = <tspan class="m" font-weight="700">1 / (60 + rank in full-text)</tspan> + <tspan class="m" font-weight="700">1 / (60 + rank in vector)</tspan></text>
<text x="62" y="482" font-size="13.5" fill="#232f3e"><tspan font-weight="700">60</tspan> is the usual constant. <tspan font-weight="700">Not in a list</tspan> = 0 from that list (COALESCE). <tspan font-weight="700">Higher score = better.</tspan></text>
<text x="62" y="512" font-size="13.5" fill="#232f3e">It uses only the RANKS, not the full-text RANK value or the vector distance. Those two have different scales and cannot be added.</text>
</svg>
'''
    (ROOT / 'content/14-intelligent-search/search-13-rrf.svg').write_text(svg)
    print('wrote search-13-rrf.svg')


def rag_flow():
    d = Diagram(1200, 600, 'RAG: retrieve, augment, generate', (
        'An animated picture of retrieval-augmented generation. A user asks: a good laptop for work? '
        'Step 1, retrieve: a stored procedure in the SQL database searches the table Reviews and gets the rows that are relevant to the question. '
        'Step 2, augment: it builds a prompt that has instructions, those rows as context, and the question. '
        'Step 3, generate: it sends the prompt to a chat model in the Foundry resource, and the model writes an answer from the rows. '
        'Step 4, convert: the response is JSON, and the procedure takes the answer text from it and returns it to the user.'))
    d.node(90, 210, 'users', 'User', '"a good laptop\nfor work?"')
    d.group('server', 200, 80, 600, 320, 'SQL database', 'one stored procedure', icon='sql-database')
    d.chip(340, 170, 'RETRIEVE\nsearch the rows', w=190, tone='ok')
    d.chip(640, 170, 'AUGMENT\nbuild the prompt', w=190, tone='warn')
    d.chip(340, 320, 'dbo.Reviews\ntext + vectors', w=190)
    d.chip(640, 320, 'CONVERT\nJSON → answer text', w=200)
    d.group('ai', 880, 80, 280, 320, 'Foundry resource', icon='foundry')
    d.node(1020, 170, 'azure-openai', 'chat model', 'GENERATE')
    flow = [
        [(126, 210), (160, 210), (160, 170), (243, 170)],
        [(340, 197), (340, 293)],
        [(437, 170), (543, 170)],
        [(737, 162), (986, 162)],
        [(986, 184), (850, 184), (850, 320), (742, 320)],
        [(640, 347), (640, 380), (90, 380), (90, 306)],
    ]
    for pts in flow:
        d.edge(pts)
    d.badge(340, 132, 1)
    d.badge(640, 132, 2)
    d.badge(850, 250, 3)
    d.badge(640, 282, 4)
    d.packets(flow, slot=1.2)
    d.steps(56, 436, [
        ('Retrieve.', 'Search YOUR data for the rows that are relevant to the question (vector, full-text or hybrid).'),
        ('Augment.', 'Build a prompt: instructions + the rows as context + the question.'),
        ('Generate.', 'A CHAT model writes the answer from the rows. An embedding model cannot.'),
        ('Convert.', 'The response is JSON. Take the answer text from it.'),
    ], 1088)
    d.write('content/15-rag/rag-1-flow.svg')


def rag_invoke():
    d = Diagram(1200, 600, 'sp_invoke_external_rest_endpoint: send the prompt, get the response', (
        'An animated picture of the call to the chat model. Inside the SQL database: step 1, the payload, a JSON text with the messages, goes to the stored procedure sp_invoke_external_rest_endpoint. '
        'Step 2, the database scoped credential says how to sign in, and its name must be the start of the URL. '
        'Step 3, the procedure sends a POST request to the URL of the chat model deployment in the Foundry resource, which ends with chat/completions. '
        'Step 4, the model sends its answer back, and the procedure puts it in the output parameter response as JSON, with the HTTP status and the result.'))
    d.group('server', 40, 80, 760, 320, 'SQL database', icon='sql-database')
    d.chip(200, 170, '@payload\nmessages: system + user', w=230)
    d.chip(520, 170, 'sp_invoke_external_\nrest_endpoint', w=230, tone='ok')
    d.chip(520, 320, 'DATABASE SCOPED\nCREDENTIAL', w=190)
    d.chip(200, 320, '@response\nJSON', w=150, tone='warn')
    d.group('ai', 880, 80, 280, 320, 'Foundry resource', icon='foundry')
    d.node(1020, 170, 'azure-openai', 'chat model deployment', '…/chat/completions')
    flow = [
        [(316, 170), (403, 170)],
        [(520, 293), (520, 198)],
        [(637, 160), (986, 160)],
        [(986, 182), (638, 182)],
        [(450, 197), (450, 250), (200, 250), (200, 293)],
    ]
    for pts in flow:
        d.edge(pts)
    d.edge_label(810, 144, '@method = POST')
    d.badge(200, 132, 1)
    d.badge(640, 320, 2)
    d.badge(720, 160, 3)
    d.badge(104, 320, 4)
    d.packets(flow, slot=1.3)
    d.steps(56, 436, [
        ('@payload', 'The body of the request, as JSON: the messages for the model.'),
        ('@credential', 'The database scoped credential. Its name must be the START of @url.'),
        ('@url and @method', 'The URL of the chat deployment, and POST to send a prompt.'),
        ('@response OUTPUT', 'A JSON text: the HTTP status, the headers, and the result of the model.'),
    ], 1088)
    d.write('content/15-rag/rag-4-invoke.svg')


def change_cdc_flow():
    d = Diagram(1200, 630, 'Change data capture: from a changed row to a new embedding', (
        'An animated picture of change data capture inside a SQL database, used to keep embeddings up to date. '
        'Step 1: a row of the table Products changes with a normal INSERT, UPDATE or DELETE, and the change is written in the transaction log. '
        'Step 2: the CDC capture process reads the transaction log after the commit, so it is asynchronous. '
        'Step 3: it writes each change in the change table cdc.dbo_Products_CT, with the operation and the column values. '
        'Step 4: a job reads the changes between two log sequence numbers with the function cdc.fn_cdc_get_all_changes_dbo_Products. '
        'Step 5: for each product with a changed description, the job sets the embedding to NULL, and the procedure that fills empty embeddings makes it again.'))
    d.group('server', 40, 80, 1120, 320, 'SQL database', 'CDC is enabled for the database and for the table', icon='sql-database')
    d.chip(180, 170, 'dbo.Products\nthe description changes', w=230)
    d.chip(460, 170, 'transaction\nlog', w=140)
    d.chip(700, 170, 'CDC capture\nreads the log', w=170, tone='warn')
    d.chip(1000, 170, 'cdc.dbo_Products_CT\nthe change table', w=230, tone='ok')
    d.chip(1000, 320, 'fn_cdc_get_all_changes_\ndbo_Products', w=250)
    d.chip(600, 320, 'a job\nSET embedding = NULL', w=220)
    d.chip(200, 320, 'procedure that fills\nempty embeddings', w=230)
    flow = [
        [(296, 170), (388, 170)],
        [(531, 170), (613, 170)],
        [(786, 170), (883, 170)],
        [(1000, 197), (1000, 293)],
        [(874, 320), (712, 320)],
        [(489, 320), (317, 320)],
        [(190, 293), (190, 198)],
    ]
    for pts in flow:
        d.edge(pts)
    d.badge(180, 132, 1)
    d.badge(700, 132, 2)
    d.badge(1000, 132, 3)
    d.badge(790, 320, 4)
    d.badge(400, 320, 5)
    d.packets(flow, slot=1.1)
    d.steps(56, 436, [
        ('A row changes.', 'A normal INSERT, UPDATE or DELETE. The application does nothing special.'),
        ('CDC reads the transaction log.', 'After the commit: it is asynchronous, with a small delay.'),
        ('The change table.', 'One for each tracked table: the operation, and the values of the columns.'),
        ('Read the changes.', 'With the CDC function, between two log sequence numbers (LSN).'),
        ('React.', 'The text changed, so the embedding is stale: set it to NULL and make it again.'),
    ], 1088)
    d.write('content/12-azure-integration/chg-1-cdc-flow.svg')


def change_cdc_operations():
    T = 12
    css = ''.join(f'.s{i}{{animation:s{i} {T}s infinite}}@keyframes s{i}{{0%,{8 + i * 26}%{{opacity:0}}{9 + i * 26}%,100%{{opacity:1}}}}' for i in range(3))
    stm = [('INSERT', "product 9, 'Trail Shoe'", '#4f8a10', '#eef7e9'),
           ('UPDATE', "Name = 'Trail Shoe GTX'", '#0f6cbd', '#f1f7fd'),
           ('DELETE', 'product 9', '#b3392b', '#fde8e4')]
    rows = [(0, '2', 'insert', '9', 'Trail Shoe'), (1, '3', 'update: OLD values', '9', 'Trail Shoe'),
            (1, '4', 'update: NEW values', '9', 'Trail Shoe GTX'), (2, '1', 'delete', '9', 'Trail Shoe GTX')]
    b = []
    for i, (kw, rest, st, fl) in enumerate(stm):
        y = 132 + i * 84
        b.append(f'<g class="s{i}"><rect x="56" y="{y}" width="330" height="64" rx="6" fill="{fl}" stroke="{st}" stroke-width="2"/>'
                 f'<text x="74" y="{y + 28}" class="m" font-size="15" font-weight="700" fill="{st}">{kw}</text>'
                 f'<text x="74" y="{y + 50}" class="m" font-size="12.5" fill="#232f3e">{rest}</text></g>')
    for k, (step, op, meaning, pid, name) in enumerate(rows):
        y = 150 + k * 56
        st, fl = stm[step][2], stm[step][3]
        b.append(f'<g class="s{step}"><rect x="470" y="{y}" width="670" height="46" rx="5" fill="{fl}" stroke="{st}" stroke-width="2"/>'
                 f'<text x="520" y="{y + 30}" class="m" font-size="17" font-weight="700" text-anchor="middle" fill="#232f3e">{op}</text>'
                 f'<text x="590" y="{y + 29}" font-size="13.5" font-weight="700" fill="{st}">{meaning}</text>'
                 f'<text x="830" y="{y + 29}" class="m" font-size="14" fill="#232f3e">{pid}</text>'
                 f'<text x="910" y="{y + 29}" class="m" font-size="14" fill="#232f3e">{name}</text></g>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 560" role="img" aria-label="An animation of three statements and the rows that change data capture writes in the change table. An INSERT of product 9 with the name Trail Shoe gives one row with operation 2, insert. An UPDATE of the name to Trail Shoe GTX gives two rows: operation 3 with the old values, and operation 4 with the new values. A DELETE of product 9 gives one row with operation 1, delete, with the values that the row had. The column for the operation is named __$operation. An update that changes the primary key is stored as a delete, operation 1, and an insert, operation 2.">
<style>text{{font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",sans-serif}}.m{{font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace}}{css}@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}</style>
<rect width="1200" height="560" fill="#ffffff"/>
<text x="40" y="44" font-size="22" font-weight="700" fill="#232f3e">What CDC writes in the change table</text>
<rect x="40" y="66" width="362" height="340" rx="6" fill="#fafafa" stroke="#7d8998" stroke-width="1.4"/>
<text x="58" y="96" font-size="14.5" font-weight="700" fill="#232f3e">A statement on <tspan class="m">dbo.Products</tspan></text>
<text x="424" y="246" font-size="28" font-weight="700" fill="#545b64">→</text>
<rect x="454" y="66" width="706" height="340" rx="6" fill="#ffffff" stroke="#232f3e" stroke-width="1.6"/>
<text x="472" y="96" font-size="14.5" font-weight="700" fill="#232f3e">Rows in <tspan class="m">cdc.dbo_Products_CT</tspan></text>
<g font-size="11" font-weight="700" letter-spacing=".06em" fill="#5f6b7a">
<text x="520" y="130" class="m" text-anchor="middle">__$operation</text><text x="590" y="130">MEANING</text><text x="830" y="130">ProductID</text><text x="910" y="130">Name</text></g>
{"".join(b)}
<rect x="40" y="426" width="1120" height="110" rx="6" fill="#fff8e6" stroke="#d9860a" stroke-width="1.6"/>
<text x="62" y="458" font-size="14.5" fill="#232f3e"><tspan class="m" font-weight="700">1</tspan> = delete   <tspan class="m" font-weight="700" dx="14">2</tspan> = insert   <tspan class="m" font-weight="700" dx="14">3</tspan> = update, old values   <tspan class="m" font-weight="700" dx="14">4</tspan> = update, new values</text>
<text x="62" y="488" font-size="13.5" fill="#232f3e">Insert: <tspan font-weight="700">1 row</tspan>. Delete: <tspan font-weight="700">1 row</tspan>. Update: <tspan font-weight="700">2 rows</tspan> (old and new).</text>
<text x="62" y="516" font-size="13.5" fill="#232f3e">An update that changes the <tspan font-weight="700">primary key</tspan> is stored as a delete (1) + an insert (2).</text>
</svg>
'''
    (ROOT / 'content/12-azure-integration/chg-2-cdc-operations.svg').write_text(svg)
    print('wrote chg-2-cdc-operations.svg')


def change_ct_flow():
    d = Diagram(1200, 630, 'Change tracking: which keys changed since my last version?', (
        'An animated picture of change tracking inside a SQL database. '
        'Step 1: a row of the table Products changes. '
        'Step 2: change tracking records the primary key of the row and a version number, in the same transaction, so it is synchronous. It does not store the values. '
        'Step 3: a job asks CHANGETABLE with CHANGES for the table and the last version that it processed, and gets the keys that changed after that version. '
        'Step 4: the job joins those keys to the table Products to get the current values, and sets the embedding of those rows to NULL. '
        'Step 5: the job saves CHANGE_TRACKING_CURRENT_VERSION as the start for the next run.'))
    d.group('server', 40, 80, 1120, 320, 'SQL database', 'change tracking is on for the database and for the table', icon='sql-database')
    d.chip(180, 170, 'dbo.Products\na row changes', w=210)
    d.chip(470, 170, 'change tracking\nkey + version', w=190, tone='ok')
    d.chip(800, 170, 'CHANGETABLE(CHANGES\ndbo.Products, @last)', w=250)
    d.chip(800, 320, 'JOIN dbo.Products\nfor the current values', w=250)
    d.chip(470, 320, 'SET embedding = NULL', w=220)
    d.chip(180, 320, 'save the\nCURRENT_VERSION', w=190, tone='warn')
    flow = [
        [(286, 170), (373, 170)],
        [(566, 170), (673, 170)],
        [(800, 197), (800, 293)],
        [(674, 320), (582, 320)],
        [(359, 320), (277, 320)],
    ]
    for pts in flow:
        d.edge(pts)
    d.badge(180, 132, 1)
    d.badge(470, 132, 2)
    d.badge(800, 132, 3)
    d.badge(950, 320, 4)
    d.badge(180, 282, 5)
    d.packets(flow, slot=1.3)
    d.steps(56, 436, [
        ('A row changes.', 'A normal INSERT, UPDATE or DELETE.'),
        ('Change tracking records it.', 'Only the PRIMARY KEY and a version number. In the same transaction: synchronous.'),
        ('Ask for the changes.', 'CHANGETABLE(CHANGES table, last version) gives the keys that changed after that version.'),
        ('Get the values.', 'Change tracking has no values. Join the keys to the table for the current row.'),
        ('Save the version.', 'CHANGE_TRACKING_CURRENT_VERSION() is the start of the next run. Type: bigint.'),
    ], 1088)
    d.write('content/12-azure-integration/chg-3-ct-flow.svg')


def change_cdc_vs_ct():
    T = 12
    ats = [8, 34, 60]
    css = ''.join(f'.s{i}{{animation:s{i} {T}s infinite}}@keyframes s{i}{{0%,{a}%{{opacity:0}}{a + 1}%,100%{{opacity:1}}}}' for i, a in enumerate(ats))
    css += (f'.v0{{opacity:0;animation:v0 {T}s infinite}}@keyframes v0{{0%,{ats[0]}%{{opacity:0}}{ats[0] + 1}%,{ats[1]}%{{opacity:1}}{ats[1] + 1}%,100%{{opacity:0}}}}'
            f'.v1{{opacity:0;animation:v1 {T}s infinite}}@keyframes v1{{0%,{ats[1]}%{{opacity:0}}{ats[1] + 1}%,{ats[2]}%{{opacity:1}}{ats[2] + 1}%,100%{{opacity:0}}}}'
            f'.v2{{animation:s2 {T}s infinite}}')
    stm = [('INSERT product 9', '#4f8a10', '#eef7e9'), ("UPDATE Name = '… GTX'", '#0f6cbd', '#f1f7fd'), ("UPDATE Name = '… GTX 2'", '#8c4fff', '#f7f3ff')]
    cdc = [(0, '2', 'Trail Shoe'), (1, '3', 'Trail Shoe'), (1, '4', 'Trail Shoe GTX'), (2, '3', 'Trail Shoe GTX'), (2, '4', 'Trail Shoe GTX 2')]
    b = []
    for i, (txt, st, fl) in enumerate(stm):
        x = 40 + i * 380
        b.append(f'<g class="s{i}"><rect x="{x}" y="66" width="360" height="42" rx="21" fill="{fl}" stroke="{st}" stroke-width="2"/>'
                 f'<text x="{x + 180}" y="92" class="m" font-size="13.5" font-weight="700" text-anchor="middle" fill="{st}">{i + 1}. {txt}</text></g>')
    for k, (step, op, name) in enumerate(cdc):
        y = 204 + k * 42
        st, fl = stm[step][1], stm[step][2]
        b.append(f'<g class="s{step}"><rect x="58" y="{y}" width="494" height="36" rx="5" fill="{fl}" stroke="{st}" stroke-width="1.8"/>'
                 f'<text x="110" y="{y + 24}" class="m" font-size="15" font-weight="700" text-anchor="middle" fill="#232f3e">{op}</text>'
                 f'<text x="200" y="{y + 24}" class="m" font-size="13.5" fill="#232f3e">9</text>'
                 f'<text x="290" y="{y + 24}" class="m" font-size="13.5" fill="#232f3e">{name}</text></g>')
    vers = ''.join(f'<text class="v{i}" x="1010" y="228" class2="m" font-family="ui-monospace,Menlo,monospace" font-size="17" font-weight="700" text-anchor="middle" fill="#232f3e">{i + 1}</text>' for i in range(3))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 600" role="img" aria-label="An animation that compares change data capture and change tracking for the same three statements on one row: an insert of product 9, an update of its name, and a second update of its name. Change data capture, on the left, stores each change with the values: one row for the insert, two rows for the first update with the old and the new name, and two rows for the second update. Five rows in total, the full history. Change tracking, on the right, keeps one row for the key 9. The operation stays I for insert, because for a reader that starts at version 0 the net result is a new row. Only the version number changes, from 1 to 2 to 3. It has no names and no history. Change data capture gives what changed, with the old and new values. Change tracking gives only which rows changed, and it is lighter.">
<style>text{{font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",sans-serif}}.m{{font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace}}{css}@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}</style>
<rect width="1200" height="600" fill="#ffffff"/>
<text x="40" y="44" font-size="22" font-weight="700" fill="#232f3e">The same three changes, in CDC and in change tracking</text>
{"".join(b[:3])}
<rect x="40" y="126" width="530" height="340" rx="6" fill="#fafafa" stroke="#7d8998" stroke-width="1.4"/>
<text x="58" y="156" font-size="16" font-weight="700" fill="#232f3e">Change data capture (CDC)</text>
<g font-size="11" font-weight="700" letter-spacing=".06em" fill="#5f6b7a"><text x="110" y="190" text-anchor="middle">OPERATION</text><text x="200" y="190">KEY</text><text x="290" y="190">NAME (THE VALUES)</text></g>
{"".join(b[3:])}
<text x="58" y="444" font-size="13.5" font-weight="700" fill="#232f3e">5 rows: each step, with the old and the new values.</text>
<rect x="630" y="126" width="530" height="340" rx="6" fill="#fafafa" stroke="#7d8998" stroke-width="1.4"/>
<text x="648" y="156" font-size="16" font-weight="700" fill="#232f3e">Change tracking (CT)</text>
<g font-size="11" font-weight="700" letter-spacing=".06em" fill="#5f6b7a"><text x="700" y="190" text-anchor="middle">KEY</text><text x="850" y="190" text-anchor="middle">OPERATION</text><text x="1010" y="190" text-anchor="middle">VERSION</text></g>
<g class="s0"><rect x="648" y="204" width="494" height="36" rx="5" fill="#fff8e6" stroke="#d9860a" stroke-width="1.8"/>
<text x="700" y="228" class="m" font-size="15" font-weight="700" text-anchor="middle" fill="#232f3e">9</text>
<text x="850" y="228" class="m" font-size="15" font-weight="700" text-anchor="middle" fill="#232f3e">I</text></g>
{vers}
<text x="648" y="276" font-size="13" fill="#5f6b7a">Only the version moves: 1 → 2 → 3. Insert + updates = still "I":</text>
<text x="648" y="296" font-size="13" fill="#5f6b7a">for a reader that starts at version 0, the net result is a new row.</text>
<text x="648" y="444" font-size="13.5" font-weight="700" fill="#232f3e">1 row: the key changed. No values, no history.</text>
<rect x="40" y="486" width="1120" height="90" rx="6" fill="#fff8e6" stroke="#d9860a" stroke-width="1.6"/>
<text x="62" y="518" font-size="14.5" fill="#232f3e"><tspan font-weight="700">CDC:</tspan> WHAT changed, with the old and new data. Reads the log (asynchronous). Heavier.</text>
<text x="62" y="550" font-size="14.5" fill="#232f3e"><tspan font-weight="700">Change tracking:</tspan> only WHICH rows changed. In the transaction (synchronous). Lightweight.</text>
</svg>
'''
    svg = svg.replace(' class2="m"', '')
    (ROOT / 'content/12-azure-integration/chg-4-cdc-vs-ct.svg').write_text(svg)
    print('wrote chg-4-cdc-vs-ct.svg')


def change_ces_flow():
    d = Diagram(1200, 620, 'Change event streaming: the database pushes each change out', (
        'An animated picture of change event streaming. Inside the SQL database, which uses the full recovery model, a row of the table Products changes. '
        'Step 1: the table is in an event stream group, and each insert, update and delete becomes an event in the CloudEvents format, as JSON or Avro. '
        'Step 2: the database pushes the event to an event hub in an Azure Event Hubs namespace, in near real time. '
        'Step 3: the event hub, a high throughput streaming service outside the database, keeps the stream. '
        'Step 4: many consumers read the same stream with no load on the database: a function app that makes the embedding again, real-time analytics, and other systems that synchronize or audit.'))
    d.group('server', 40, 80, 430, 340, 'SQL database', 'full recovery model', icon='sql-database')
    d.chip(255, 170, 'dbo.Products\nINSERT · UPDATE · DELETE', w=250)
    d.chip(255, 330, 'event stream group\nCloudEvents: JSON / Avro', w=260, tone='ok')
    d.group('outside', 530, 80, 230, 340, 'Event Hubs namespace')
    d.node(645, 220, 'event-hubs', 'Event hub', 'a stream of events')
    d.group('outside', 820, 80, 340, 340, 'Consumers', 'many can read')
    d.node(990, 150, 'function-app', 'Function app', 'makes the embedding again', size=44)
    d.node(990, 250, 'monitor', 'Real-time analytics', size=44)
    d.node(990, 340, 'logic-app', 'Other systems', 'synchronize · audit', size=44)
    flow = [
        [(255, 197), (255, 303)],
        [(386, 330), (500, 330), (500, 220), (611, 220)],
        [(679, 208), (800, 208), (800, 150), (962, 150)],
        [(679, 222), (840, 222), (840, 250), (962, 250)],
        [(679, 236), (800, 236), (800, 340), (962, 340)],
    ]
    for pts in flow:
        d.edge(pts)
    d.badge(255, 250, 1)
    d.badge(500, 275, 2)
    d.badge(645, 172, 3)
    d.badge(900, 150, 4)
    d.packets(flow, slot=1.2)
    d.steps(56, 456, [
        ('A change becomes an event.', 'With the schema, the old values and the new values. Not DDL, and not changes from before it was enabled.'),
        ('Push.', 'The database sends it to Azure Event Hubs, in near real time. No job reads a table.'),
        ('The event hub.', 'A high throughput streaming service, outside the database.'),
        ('Consumers.', 'Many readers use the same stream. They put no load on the database (decoupled).'),
    ], 1088)
    d.write('content/12-azure-integration/chg-5-ces-flow.svg')


def change_functions_logic():
    d = Diagram(1200, 620, 'React outside the database: a function or a logic app', (
        'An animated picture of two Azure services that run an action when a table changes. '
        'Lane 1: the table Products has change tracking enabled. An Azure Function with a SQL trigger binding uses change tracking to see the changes, and runs your code. '
        'The code can do any action, for example call a model and make an embedding. It is written in C sharp, Java, JavaScript, PowerShell or Python. '
        'Lane 2: the table Products has a rowversion column. A logic app with the SQL Server connector polls the table on an interval, '
        'sees a modified row because the rowversion value changed, and runs actions that you configure in a designer with no code, for example run a stored procedure or send an email.'))
    d.group('server', 40, 80, 400, 340, 'SQL database', icon='sql-database')
    d.chip(240, 170, 'dbo.Products\n+ CHANGE TRACKING', w=240, tone='ok')
    d.chip(240, 330, 'dbo.Products\n+ a rowversion column', w=250, tone='warn')
    d.group('outside', 500, 80, 660, 340, 'Azure', 'outside the database')
    d.node(640, 160, 'function-app', 'Azure Function', 'SQL trigger binding\nYOUR CODE', size=52)
    d.chip(990, 170, 'any action in code\nfor example: an embedding', w=270)
    d.node(640, 316, 'logic-app', 'Logic app', 'polls on an interval\nNO CODE', size=52)
    d.chip(990, 330, 'actions in a designer\nstored procedure · email', w=270)
    flow = [
        [(361, 164), (608, 164)],
        [(672, 164), (853, 164)],
        [(366, 324), (608, 324)],
        [(672, 324), (853, 324)],
    ]
    for pts in flow:
        d.edge(pts)
    d.badge(480, 164, 1)
    d.badge(770, 164, 2)
    d.badge(480, 324, 3)
    d.badge(770, 324, 4)
    d.packets(flow, slot=1.4)
    d.steps(56, 456, [
        ('The SQL trigger binding.', 'It uses CHANGE TRACKING to see the changes. Enable it for the table. CDC is not necessary.'),
        ('Your code runs.', 'C#, Java, JavaScript, PowerShell or Python. The widest range of actions, but you must write code.'),
        ('The SQL Server connector.', '"When an item is modified" needs a ROWVERSION column. It polls: not immediate.'),
        ('Actions with no code.', 'A graphical designer. Power Automate has the same functions.'),
    ], 1088)
    d.write('content/12-azure-integration/chg-7-functions-logic-apps.svg')


def change_trigger_loop():
    d = Diagram(1200, 660, 'A table trigger: empty the embedding when the text changes', (
        'An animated picture of an AFTER UPDATE trigger that keeps embeddings up to date, and of the test that stops an endless loop. '
        'Step 1: the application updates the column review of a row. Step 2: the AFTER UPDATE trigger of the table runs, after the statement. '
        'Step 3: the trigger tests IF UPDATE(review). The answer is yes. Step 4: it sets the embedding to NULL for the ids in the table inserted. '
        'Step 5: it runs the procedure that fills empty embeddings, which is a second UPDATE of the same table, so the trigger runs again. '
        'Step 6: this time the column review was not updated, so IF UPDATE(review) is false and the trigger does nothing. The loop stops.'))
    d.group('server', 40, 80, 1120, 320, 'SQL database', 'table dbo.Reviews', icon='sql-database')
    d.chip(180, 170, 'UPDATE review\nthe application', w=200)
    d.chip(460, 170, 'AFTER UPDATE\ntrigger', w=170, tone='ok')
    d.chip(720, 170, 'IF UPDATE(review)', w=190, tone='warn')
    d.chip(990, 170, 'STOP\nnothing to do', w=160)
    d.chip(720, 330, 'embedding = NULL\nids in "inserted"', w=220)
    d.chip(460, 330, 'EXEC UpdateReview\nEmbeddings', w=220)
    e = {
        'ab': [(281, 170), (373, 170)],
        'bc': [(546, 170), (623, 170)],
        'cd': [(720, 188), (720, 303)],
        'de': [(609, 330), (572, 330)],
        'eb': [(460, 303), (460, 198)],
        'cf': [(816, 170), (908, 170)],
    }
    for pts in e.values():
        d.edge(pts)
    d.edge_label(734, 250, 'yes', anchor='start')
    d.edge_label(862, 154, 'no')
    d.edge_label(300, 256, 'an UPDATE too: the trigger runs again')
    d.badge(180, 132, 1)
    d.badge(460, 132, 2)
    d.badge(720, 132, 3)
    d.badge(852, 330, 4)
    d.badge(328, 330, 5)
    d.badge(990, 132, 6)
    d.packets([e['ab'], e['bc'], e['cd'], e['de'], e['eb'], e['bc'], e['cf']], slot=1.1)
    d.steps(56, 436, [
        ('The application changes the text.', 'A normal UPDATE of the column review.'),
        ('AFTER UPDATE.', 'The trigger adds an action AFTER the statement. INSTEAD OF would replace the statement.'),
        ('IF UPDATE(review).', 'True only when the statement had the column review in its SET.'),
        ('The table "inserted".', 'It has the new version of the changed rows. Use it to find their ids.'),
        ('Fill the embeddings.', 'The procedure updates the vector column. That UPDATE fires the trigger a second time.'),
        ('No loop.', 'The second time, review is not updated. The test is false, and the trigger stops.'),
    ], 1088)
    d.write('content/12-azure-integration/chg-8-trigger-loop.svg')


# ------------------------------------------- search for RAG (15-rag, lessons 04 to 13)

OR, BL, GR, PU, RED, AMB = '#e8590c', '#0f6cbd', '#4f8a10', '#8c4fff', '#c62828', '#b36b00'


class Anim:
    """CSS keyframes for an SVG in an <img>: on(at) gives a class that appears at at% of the cycle."""

    def __init__(self, seconds):
        self.T, self.css = seconds, []

    def on(self, at, off=None):
        k = f'k{len(self.css)}'
        if off is None:
            kf = f'0%,{at:.1f}%{{opacity:0}}{at + .6:.1f}%,100%{{opacity:1}}'
        else:
            kf = f'0%,{at:.1f}%{{opacity:0}}{at + .6:.1f}%,{off:.1f}%{{opacity:1}}{off + .6:.1f}%,100%{{opacity:0}}'
        self.css.append(f'.{k}{{animation:{k} {self.T}s infinite}}@keyframes {k}{{{kf}}}')
        return k


def tx(x, y, s, size=14, bold=False, fill=INK, anchor='start', mono=False):
    a = f' text-anchor="{anchor}"' if anchor != 'start' else ''
    c = ' class="m"' if mono else ''
    w = ' font-weight="700"' if bold else ''
    return f'<text x="{x}" y="{y}"{c} font-size="{size}"{w}{a} fill="{fill}">{escape(s)}</text>'


def bx(x, y, w, h, fill='#ffffff', stroke='#7d8998', sw=1.4, rx=6):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def arrow(pts, colour=EDGE, sw=1.8, dashed=False):
    d = 'M' + ' L'.join(f'{x} {y}' for x, y in pts)
    dash = ' stroke-dasharray="6 4"' if dashed else ''
    return f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{sw}"{dash} marker-end="url(#arr)"/>'


def num(x, y, n):
    return (f'<circle cx="{x}" cy="{y}" r="12" fill="{INK}"/>'
            f'<text x="{x}" y="{y + 4.5}" font-size="13" font-weight="700" text-anchor="middle" fill="#ffffff">{n}</text>')


def g(cls, *parts):
    return f'<g class="{cls}">' + ''.join(parts) + '</g>'


def page(path, w, h, title, aria, body, anim=None):
    css = ''.join(anim.css) if anim else ''
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(aria, {chr(34): "&quot;"})}">'
        '<style>text{font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",sans-serif}'
        '.m{font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace}'
        f'{css}@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}</style>'
        f'<defs><marker id="arr" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0 .5L10 5L0 9.5z" fill="{EDGE}"/></marker></defs>'
        f'<rect width="{w}" height="{h}" fill="#ffffff"/>'
        f'<text x="40" y="44" font-size="22" font-weight="700" fill="{INK}">{escape(title)}</text>'
        f'{"".join(body)}</svg>\n')
    (ROOT / path).write_text(svg)
    print('wrote', path, f'{len(svg) // 1024} KB')


def rag_retrieval_decides():
    an, b = Anim(12), []
    lanes = [
        (84, 'Good retrieval', GR, '#eef7e9', ['Indoor training sneaker', 'Gym shoes, black, size 42', 'Running shoe X-200'],
         '✓', 'A correct answer', ['It names real products', 'that fit the question.'], 4),
        (290, 'Broken retrieval', RED, '#fdecea', ['Cleaner for gym shoes', 'Gym bag, large', 'Coffee machine'],
         '✗', 'A wrong answer', ['Written well, but from', 'the wrong rows.'], 48),
    ]
    for y, name, col, fill, chunks, mark, ans, lines, t0 in lanes:
        sy = y + 48
        b += [bx(40, y, 1120, 190, fill=fill, stroke=col, sw=1.8), tx(60, y + 28, name, 16, True, col),
              bx(60, sy, 180, 110), tx(150, sy + 26, 'THE QUESTION', 12, True, MUTED, 'middle'),
              tx(150, sy + 56, '"shoes for indoor', 14, True, anchor='middle'), tx(150, sy + 76, 'training"', 14, True, anchor='middle'),
              arrow([(240, sy + 55), (278, sy + 55)]),
              bx(280, sy, 180, 110, fill='#f1f7fd', stroke=BL), tx(370, sy + 26, 'RETRIEVE', 12, True, BL, 'middle'),
              tx(370, sy + 56, 'search + rank', 14, True, anchor='middle'), tx(370, sy + 76, 'in the SQL database', 12.5, fill=MUTED, anchor='middle'),
              arrow([(460, sy + 55), (498, sy + 55)]),
              bx(500, sy, 270, 110), tx(635, sy + 24, 'TOP K CHUNKS (K = 3)', 12, True, MUTED, 'middle')]
        for i, c in enumerate(chunks):
            b.append(g(an.on(t0 + 8 + i * 5), tx(520, sy + 50 + i * 22, f'{mark} {c}', 13.5, True, col)))
        b += [arrow([(770, sy + 55), (808, sy + 55)]),
              bx(810, sy, 150, 110, fill='#f7f3ff', stroke=PU), tx(885, sy + 26, 'GENERATE', 12, True, PU, 'middle'),
              tx(885, sy + 56, 'chat model', 14, True, anchor='middle'), tx(885, sy + 76, 'the SAME model', 12.5, fill=MUTED, anchor='middle'),
              arrow([(960, sy + 55), (978, sy + 55)]), bx(980, sy, 165, 110, stroke=col, sw=2.2),
              g(an.on(t0 + 28), tx(1062, sy + 32, ans, 14.5, True, col, 'middle'),
                *[tx(1062, sy + 58 + i * 18, l, 12, anchor='middle') for i, l in enumerate(lines)])]
    b += [bx(40, 498, 1120, 56, fill='#fafafa'),
          tx(600, 522, 'The chat model can only use the chunks that it gets.', 15, True, anchor='middle'),
          tx(600, 543, 'The same question and the same model. Only the search and the ranking are different.', 13, fill=MUTED, anchor='middle')]
    page('content/15-rag/rag-6-retrieval-decides.svg', 1200, 574, 'The retrieve step decides the answer', (
        'An animation with two lanes. In the two lanes the question is the same, shoes for indoor training, and the chat model is the same. '
        'In the lane Good retrieval, the search and the ranking return the top 3 chunks Indoor training sneaker, Gym shoes black size 42 and Running shoe X-200, '
        'and the model writes a correct answer that names real products that fit the question. '
        'In the lane Broken retrieval, the search returns Cleaner for gym shoes, Gym bag large and Coffee machine, '
        'and the same model writes a wrong answer: written well, but from the wrong rows. '
        'The chat model can only use the chunks that it gets. Only the search and the ranking are different.'), b, an)


def rag_angle():
    import math
    an, b = Anim(14), []
    ox, oy, L, qd = 150, 520, 340, 12
    end = lambda deg, l=L: (round(ox + l * math.cos(math.radians(deg)), 1), round(oy - l * math.sin(math.radians(deg)), 1))
    items = [('Indoor training sneaker', 24, GR), ('Gym bag', 47, AMB), ('Coffee machine', 82, RED)]
    b += [bx(40, 66, 640, 510, fill='#fafafa'), tx(60, 94, 'The space: each text is an arrow (a vector)', 15, True),
          f'<path d="M{ox} 120 L{ox} {oy} L{ox + 480} {oy}" fill="none" stroke="#9aa5b1" stroke-width="1.4"/>',
          tx(ox + 480, oy + 20, 'dimension 1', 12, fill=MUTED, anchor='end'), tx(ox - 8, 132, 'dimension 2', 12, fill=MUTED, anchor='end'),
          tx(60, 562, 'A picture has 2 dimensions. An embedding has 1,536. The idea is the same.', 12.5, fill=MUTED)]
    qx, qy = end(qd)
    b += [f'<line x1="{ox}" y1="{oy}" x2="{qx}" y2="{qy}" stroke="{OR}" stroke-width="4"/><circle cx="{qx}" cy="{qy}" r="7" fill="{OR}"/>',
          tx(qx + 14, qy + 2, '"gym shoes"', 14, True, OR), tx(qx + 14, qy + 20, 'the question', 12, fill=MUTED)]
    b += [bx(700, 66, 460, 510, fill='#f1f7fd', stroke=BL, sw=1.6), tx(720, 94, 'Small angle = similar meaning', 15, True, BL)]
    for i, (name, deg, col) in enumerate(items):
        x, y = end(deg)
        r = 110 + i * 50
        (sx, sy), (ex, ey) = end(qd, r), end(deg, r)
        mx, my = end(qd + (deg - qd) * (.78 if i == 2 else .5), r + 16)
        cos = math.cos(math.radians(deg - qd))
        k = an.on(8 + i * 24)
        b += [f'<line x1="{ox}" y1="{oy}" x2="{x}" y2="{y}" stroke="{BL}" stroke-width="3"/><circle cx="{x}" cy="{y}" r="6" fill="{BL}"/>',
              tx(x + 12, y + 5, name, 13.5, True)]
        ry = 132 + i * 100
        b.append(g(k, f'<path d="M{sx} {sy} A{r} {r} 0 0 0 {ex} {ey}" fill="none" stroke="{col}" stroke-width="3"/>',
                   tx(mx, my + 4, f'{deg - qd}°', 13, True, col, 'middle'),
                   tx(720, ry, name, 14, True), tx(1140, ry, f'angle {deg - qd}°', 13, True, col, 'end'),
                   f'<rect x="720" y="{ry + 12}" width="{cos * 280:.0f}" height="14" rx="3" fill="{GR}"/>',
                   tx(1140, ry + 24, f'similarity {cos:.2f}', 12.5, anchor='end'),
                   f'<rect x="720" y="{ry + 36}" width="{max((1 - cos) * 280, 3):.0f}" height="14" rx="3" fill="{OR}"/>',
                   tx(1140, ry + 48, f'distance {1 - cos:.2f}', 12.5, anchor='end')))
    b += [f'<line x1="720" y1="436" x2="1140" y2="436" stroke="#b9c2cc" stroke-width="1"/>',
          tx(720, 462, 'Distance and similarity go in opposite directions.', 13.5, True),
          tx(720, 492, 'To find similar vectors you need two things:', 13.5, True),
          tx(720, 516, '1. A space with many dimensions for the vectors.', 13),
          tx(720, 538, '2. A formula for the angle: cosine or dot product.', 13),
          tx(720, 562, 'cosine distance = 1 − cosine similarity', 12.5, fill=MUTED, mono=True)]
    page('content/15-rag/rag-7-angle.svg', 1200, 600, 'Similar vectors: a small angle', (
        'An animation. On the left, a space with the question gym shoes as an orange arrow and three products as blue arrows. '
        'The angle between the question and each product is drawn in turn: Indoor training sneaker 12 degrees, Gym bag 35 degrees, Coffee machine 70 degrees. '
        'On the right, for each product a green bar for the similarity and an orange bar for the distance: '
        '12 degrees gives similarity 0.98 and distance 0.02, 35 degrees gives similarity 0.82 and distance 0.18, 70 degrees gives similarity 0.34 and distance 0.66. '
        'A small angle means a similar meaning. Distance and similarity go in opposite directions. '
        'To find similar vectors you need a space with many dimensions and a formula for the angle, cosine or dot product. Cosine distance is 1 minus cosine similarity.'), b, an)


def rag_meaning_map():
    an, b = Anim(14), []
    q = (285, 225)
    pts = [(215, 200, 'Gym shoes, black', 'end', True), (345, 168, 'Indoor training sneaker', 'start', True), (322, 286, 'Running shoe X-200', 'start', True),
           (130, 350, 'Gym bag', 'start', False), (200, 420, 'Yoga mat', 'start', False),
           (455, 350, 'Cleaner for gym shoes', 'start', False), (500, 425, 'Shoe polish', 'start', False),
           (470, 115, 'Coffee machine', 'start', False), (140, 130, 'Kettle', 'start', False)]
    b += [bx(40, 66, 600, 470, fill='#fafafa'), tx(60, 94, 'A map of meaning (the vector space)', 15, True)]
    for i, (x, y, name, anc, near) in enumerate(pts):
        b += [f'<circle cx="{x}" cy="{y}" r="6" fill="{BL}"/>', tx(x + (-1 if anc == 'end' else 1) * (18 if near else 11), y + 4, name, 12.5, anchor=anc)]
        if near:
            b.append(g(an.on(24 + i * 6), f'<line x1="{q[0]}" y1="{q[1]}" x2="{x}" y2="{y}" stroke="{OR}" stroke-width="1.6"/>',
                       f'<circle cx="{x}" cy="{y}" r="12" fill="none" stroke="{GR}" stroke-width="3"/>'))
    b += [g(an.on(4), f'<circle cx="{q[0]}" cy="{q[1]}" r="9" fill="{OR}" stroke="#fff" stroke-width="2"/>'),
          g(an.on(14), f'<circle cx="{q[0]}" cy="{q[1]}" r="96" fill="none" stroke="{OR}" stroke-width="1.6" stroke-dasharray="6 5"/>'),
          tx(60, 518, 'Orange dot: the question "shoes for the gym". The nearest dots have the nearest meaning.', 12.5, fill=MUTED)]
    cards = [
        (66, 'Vector search = semantic search', 'compares the MEANING', PU, '#f7f3ff', 46,
         [('Gym shoes, black', ''), ('Indoor training sneaker', '0 shared words, the same meaning'), ('Running shoe X-200', '')]),
        (311, 'Keyword search', 'compares the WORDS', BL, '#f1f7fd', 68,
         [('Gym shoes, black', ''), ('Cleaner for gym shoes', 'shared words, ANOTHER meaning'), ('Gym bag', '1 shared word')]),
    ]
    for y, title, sub, col, fill, t0, rows in cards:
        b += [bx(660, y, 500, 225, fill=fill, stroke=col, sw=1.8), tx(680, y + 30, title, 16, True, col),
              tx(1140, y + 30, sub, 12.5, True, MUTED, 'end')]
        for i, (name, note) in enumerate(rows):
            ry = y + 50 + i * 54
            b.append(g(an.on(t0 + i * 5), bx(676, ry, 468, 44, stroke=col, rx=5), tx(692, ry + 27, f'{i + 1}', 13, True, col),
                       tx(712, ry + 27, name, 13.5, True), tx(1132, ry + 27, note, 11.5, True, col, 'end')))
    page('content/15-rag/rag-8-meaning-map.svg', 1200, 560, 'Vector search finds the meaning, not the words', (
        'An animation. On the left, a map of meaning with nine products as dots. The shoes are together: Gym shoes black, Indoor training sneaker, Running shoe X-200. '
        'Gym bag and Yoga mat are together. Cleaner for gym shoes and Shoe polish are together. Coffee machine and Kettle are far away. '
        'The question, shoes for the gym, lands as an orange dot between the shoes, and the three nearest dots are marked. '
        'On the right, two result lists. Vector search, which is the same as semantic search, compares the meaning: Gym shoes black, Indoor training sneaker, which has 0 shared words and the same meaning, and Running shoe X-200. '
        'Keyword search compares the words: Gym shoes black, Cleaner for gym shoes, which has shared words and another meaning, and Gym bag, which has 1 shared word.'), b, an)


def rag_tradeoff():
    an, b = Anim(14), []
    picked = [3, 12, 14, 21, 25, 28, 36]
    cards = [
        (40, 'Exact search', 'ENN / KNN', INK, '#fafafa', list(range(40)), 1.4, 'none', 'the question × EACH row, one after the other',
         480, 'HIGH. It grows with the table.', 480, '100 %. Guaranteed.'),
        (610, 'Approximate search', 'ANN', BL, '#f1f7fd', picked, 7, 'a vector index (you build it first)', 'the question × the index, not each row',
         90, 'LOW. A small part of the rows.', 462, 'Very near. Not guaranteed.'),
    ]
    for x, title, sub, col, fill, cells, gap, index, how, work, workt, exact, exactt in cards:
        b += [bx(x, 66, 550, 382, fill=fill, stroke=col, sw=1.8), tx(x + 22, 96, title, 17, True, col), tx(x + 528, 96, sub, 13, True, MUTED, 'end')]
        for i in range(40):
            cx, cy = x + 24 + (i % 10) * 28, 112 + (i // 10) * 28
            b.append(f'<rect x="{cx}" y="{cy}" width="22" height="22" rx="3" fill="#dfe4ea"/>')
            if i in cells:
                b.append(f'<rect class="{an.on(4 + cells.index(i) * gap)}" x="{cx}" y="{cy}" width="22" height="22" rx="3" fill="{OR}"/>')
        b += [tx(x + 430, 150, 'measures', 13, fill=MUTED, anchor='middle'), tx(x + 430, 184, f'{len(cells)} of 40', 26, True, OR, 'middle'),
              tx(x + 430, 206, 'rows', 13, fill=MUTED, anchor='middle'),
              tx(x + 24, 254, 'Index:', 13.5, True), tx(x + 76, 254, index, 13.5),
              tx(x + 24, 278, 'How:', 13.5, True), tx(x + 76, 278, how, 13.5),
              tx(x + 24, 314, 'Work for each question:', 13, True), tx(x + 190, 314, workt, 13),
              f'<rect x="{x + 24}" y="322" width="500" height="14" rx="3" fill="#dfe4ea"/><rect x="{x + 24}" y="322" width="{work}" height="14" rx="3" fill="{OR}"/>',
              tx(x + 24, 370, 'Exactness:', 13, True), tx(x + 104, 370, exactt, 13),
              f'<rect x="{x + 24}" y="378" width="500" height="14" rx="3" fill="#dfe4ea"/><rect x="{x + 24}" y="378" width="{exact + 20}" height="14" rx="3" fill="{GR}"/>',
              tx(x + 24, 426, 'Use for: ' + ('a SMALL set of rows' if x == 40 else 'a LARGE table that needs a fast answer'), 13.5, True, col)]
    b += [bx(40, 464, 1120, 82, fill='#ffffff'),
          tx(60, 490, 'small set → EXACT', 13.5, True, INK), tx(1140, 490, 'large table → APPROXIMATE', 13.5, True, BL, 'end'),
          f'<line x1="60" y1="502" x2="1140" y2="502" stroke="{EDGE}" stroke-width="2"/>',
          f'<line x1="330" y1="494" x2="330" y2="510" stroke="{OR}" stroke-width="3"/><line x1="770" y1="494" x2="770" y2="510" stroke="{OR}" stroke-width="3"/>',
          tx(330, 530, '100 vectors: below this, a vector index is not possible', 12, anchor='middle'),
          tx(770, 530, 'approx. 50,000 vectors: Microsoft says exact search is OK up to here', 12, anchor='middle')]
    page('content/15-rag/rag-9-tradeoff.svg', 1200, 562, 'Exact or approximate: work against exactness', (
        'An animation with two cards. Exact search, ENN or KNN: a grid of 40 rows, and each row lights up, one after the other, so it measures 40 of 40 rows. '
        'It has no index. It compares the question with each row. The work for each question is high and grows with the table. The exactness is 100 percent, guaranteed. Use it for a small set of rows. '
        'Approximate search, ANN: only 7 of the 40 rows light up. It needs a vector index that you build first. It compares the question with the index, not with each row. '
        'The work for each question is low. The result is very near, but not guaranteed. Use it for a large table that needs a fast answer. '
        'A scale at the bottom: below 100 vectors a vector index is not possible, and Microsoft says that exact search is OK up to approximately 50,000 vectors.'), b, an)


def rag_exact_rows():
    an, b = Anim(18), []
    rows = [(1, 'Gym shoes, black, size 42', 0.19), (2, 'Coffee machine', 0.88), (3, 'Indoor training sneaker', 0.12),
            (4, 'Yoga mat', 0.57), (5, 'Running shoe X-200', 0.31), (6, 'Cleaner for gym shoes', 0.49)]
    rank = {r[0]: i + 1 for i, r in enumerate(sorted(rows, key=lambda r: r[2])[:3])}
    b += [bx(40, 76, 230, 80), tx(155, 102, 'THE QUESTION', 12, True, MUTED, 'middle'), tx(155, 132, '"shoes for indoor training"', 13.5, True, anchor='middle'),
          arrow([(270, 116), (308, 116)]),
          bx(310, 76, 220, 80, fill='#f7f3ff', stroke=PU), tx(420, 102, 'EMBEDDING MODEL', 12, True, PU, 'middle'), tx(420, 132, 'text → 1,536 numbers', 13.5, True, anchor='middle'),
          arrow([(530, 116), (568, 116)]),
          bx(570, 76, 300, 80, fill='#fff4ec', stroke=OR), tx(720, 102, '@query  vector(1536)', 13, True, OR, 'middle', True), tx(720, 132, '[0.012, -0.034, 0.051, …]', 13, anchor='middle', mono=True),
          arrow([(720, 156), (720, 188)], colour=OR), tx(708, 178, 'compare with EACH row', 12.5, True, OR, 'end'),
          bx(40, 190, 830, 262), f'<rect x="40" y="190" width="830" height="32" rx="6" fill="#eef1f4"/>',
          tx(58, 211, 'ProductId', 12.5, True, mono=True), tx(170, 211, 'Name', 12.5, True, mono=True),
          tx(430, 211, 'DescriptionVector', 12.5, True, mono=True), tx(700, 211, 'distance', 12.5, True, OR, mono=True)]
    for i, (pid, name, d) in enumerate(rows):
        y = 222 + i * 38
        at = 6 + i * 9
        b += [f'<line x1="40" y1="{y}" x2="870" y2="{y}" stroke="#dfe4ea" stroke-width="1"/>',
              f'<rect class="{an.on(at, at + 8)}" x="42" y="{y + 2}" width="826" height="34" rx="4" fill="#ffe9d9"/>',
              tx(58, y + 24, str(pid), 13, mono=True), tx(170, y + 24, name, 13.5, True),
              tx(430, y + 24, f'[{0.01 * (pid * 7 % 9 + 1):.3f}, -0.0{pid + 2}1, …]', 12.5, fill=MUTED, mono=True),
              g(an.on(at + 4), tx(700, y + 24, f'{d:.2f}', 14, True, OR, mono=True))]
        if pid in rank:
            b.append(g(an.on(64 + rank[pid] * 3), f'<rect x="42" y="{y + 2}" width="826" height="34" rx="4" fill="none" stroke="{GR}" stroke-width="2.6"/>',
                       tx(852, y + 24, f'top {rank[pid]}', 12.5, True, GR, 'end')))
    b += [arrow([(870, 320), (885, 320), (885, 150), (898, 150)]),
          bx(900, 76, 260, 150, fill='#fff8e6', stroke='#d9860a'), tx(1030, 102, 'AUGMENTED PROMPT', 12, True, AMB, 'middle'),
          g(an.on(76), tx(920, 134, 'instructions', 13.5), tx(920, 158, '+ the top K chunks (K = 3)', 13.5, True), tx(920, 182, '+ the question', 13.5),
            tx(920, 208, 'K can be 3, 5, 7, 8, 10 …', 12, fill=MUTED)),
          arrow([(1030, 226), (1030, 258)]),
          bx(900, 260, 260, 80, fill='#f7f3ff', stroke=PU), tx(1030, 286, 'CHAT MODEL (LLM)', 12, True, PU, 'middle'), tx(1030, 316, 'writes from the chunks', 13.5, True, anchor='middle'),
          arrow([(1030, 340), (1030, 372)]),
          bx(900, 374, 260, 78, fill='#eef7e9', stroke=GR), tx(1030, 400, 'THE RESPONSE', 12, True, GR, 'middle'),
          g(an.on(86), tx(1030, 430, 'an answer for the user', 13.5, True, anchor='middle')),
          bx(40, 470, 1120, 122, fill='#fafafa'),
          num(72, 498, 1), tx(96, 503, 'Embed the question with the SAME model as the rows.', 14),
          num(72, 532, 2), tx(96, 537, 'Measure the question against each row. No row is left out: that is why it is exact.', 14),
          num(72, 566, 3), tx(96, 571, 'Order by the distance, lowest first, and keep the top K. They go in the prompt.', 14)]
    page('content/15-rag/rag-10-exact-rows.svg', 1200, 610, 'Exact search: the question against each row', (
        'An animation of exact vector search in a RAG pipeline. The question, shoes for indoor training, goes to the embedding model and becomes the vector @query with 1,536 numbers. '
        'A table has six rows with the columns ProductId, Name and DescriptionVector. A highlight moves down the table row by row, and a distance appears for each row: '
        'Gym shoes black size 42 0.19, Coffee machine 0.88, Indoor training sneaker 0.12, Yoga mat 0.57, Running shoe X-200 0.31, Cleaner for gym shoes 0.49. '
        'Then the three rows with the lowest distance are marked: Indoor training sneaker top 1, Gym shoes top 2, Running shoe top 3. '
        'These top K chunks go in an augmented prompt with the instructions and the question. The chat model writes from the chunks, and the response is an answer for the user. '
        'Step 1: embed the question with the same model as the rows. Step 2: measure the question against each row. No row is left out, and that is why it is exact. '
        'Step 3: order by the distance, lowest first, and keep the top K.'), b, an)


def rag_layers(seed=44):
    import math
    import random
    rnd = random.Random(seed)
    an, b = Anim(16), []
    W, H, SH, X0 = 440, 110, 90, 60
    Y = [96, 262, 428]
    pos = lambda u, v, l: (round(X0 + u * W + (1 - v) * SH, 1), round(Y[l] + v * H, 1))
    base = [((gx + .5) / 8 + rnd.uniform(-.04, .04), (gy + .5) / 4 + rnd.uniform(-.08, .08)) for gy in range(4) for gx in range(8)]
    q = (0.83, 0.60)
    scr = lambda a: (X0 + a[0] * W + (1 - a[1]) * SH, a[1] * H)
    dist = lambda a, c: math.hypot(scr(a)[0] - scr(c)[0], scr(a)[1] - scr(c)[1])
    ids = list(range(32))
    rnd.shuffle(ids)
    mid = sorted(ids[:11])
    top = sorted(sorted(mid, key=lambda i: base[i][0])[::3])
    layers = [top, mid, list(range(32))]
    cur = max(top, key=lambda i: dist(base[i], q))
    t, measured, hops, drops = 6, set(), [], []
    for l, members in enumerate(layers):
        k = min(3 if l < 2 else 4, len(members) - 1)
        nb = {i: sorted((j for j in members if j != i), key=lambda j: dist(base[i], base[j]))[:k] for i in members}
        adj = {i: set() for i in members}
        for i in members:
            for j in nb[i]:
                adj[i].add(j)
                adj[j].add(i)
        corners = [(X0 + SH, Y[l]), (X0 + SH + W, Y[l]), (X0 + W, Y[l] + H), (X0, Y[l] + H)]
        b.append(f'<polygon points="{" ".join(f"{x},{y}" for x, y in corners)}" fill="{["#f7f3ff", "#f1f7fd", "#eef7e9"][l]}" stroke="{[PU, BL, GR][l]}" stroke-width="1.6"/>')
        for i in members:
            for j in adj[i]:
                if i < j:
                    (x1, y1), (x2, y2) = pos(*base[i], l), pos(*base[j], l)
                    b.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#c3cad3" stroke-width="1"/>')
        qx, qy = pos(*q, l)
        if l < 2:
            b.append(f'<circle cx="{qx}" cy="{qy}" r="7" fill="none" stroke="{OR}" stroke-width="1.6" stroke-dasharray="3 3"/>')
        measured.add(cur)
        while True:
            measured |= adj[cur]
            best = min(adj[cur], key=lambda j: dist(base[j], q))
            if dist(base[best], q) >= dist(base[cur], q):
                break
            (x1, y1), (x2, y2) = pos(*base[cur], l), pos(*base[best], l)
            b.append(f'<line class="{an.on(t)}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{OR}" stroke-width="4" stroke-linecap="round"/>')
            hops.append(l)
            t += 7
            cur = best
        for i in members:
            x, y = pos(*base[i], l)
            b.append(f'<circle cx="{x}" cy="{y}" r="{6 if l == 0 else 5}" fill="{BL}"/>')
        if l < 2:
            (x1, y1), (x2, y2) = pos(*base[cur], l), pos(*base[cur], l + 1)
            drops.append(f'<line class="{an.on(t)}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{OR}" stroke-width="2.4" stroke-dasharray="6 5"/>')
            t += 7
        else:
            b.append(f'<circle cx="{qx}" cy="{qy}" r="8" fill="{OR}" stroke="#fff" stroke-width="2"/>')
            drops.append(f'<text x="{qx + 4}" y="{qy + 28}" font-size="12.5" font-weight="700" text-anchor="middle" fill="{OR}" stroke="#ffffff" stroke-width="4" paint-order="stroke">the question</text>')
            for i in sorted(members, key=lambda i: dist(base[i], q))[:3]:
                x, y = pos(*base[i], l)
                b.append(f'<circle class="{an.on(t + 2)}" cx="{x}" cy="{y}" r="11" fill="none" stroke="{GR}" stroke-width="3"/>')
        name, sub = [('LAYER 1 (top)', 'few vectors: the entry'), ('LAYER 2', 'more vectors'), ('LAYER 3 (bottom)', 'ALL the vectors, dense')][l]
        b += [tx(604, Y[l] + 22, name, 14, True, [PU, BL, GR][l]), tx(604, Y[l] + 42, sub, 12.5, fill=MUTED),
              tx(604, Y[l] + 62, f'{len(members)} vectors', 12.5, True)]
    ex, ey = pos(*base[max(top, key=lambda i: dist(base[i], q))], 0)
    b.append(tx(ex, ey - 12, 'start', 12, True, OR, 'middle'))
    b += drops
    b += [bx(810, 66, 350, 512, fill='#fafafa'), tx(830, 96, 'The search goes down the layers', 15, True)]
    steps = [('Start at the top layer.', 'Few vectors, so few measurements.'), ('Move to the vector that is', 'nearest to the question.'),
             ('Go down one layer at that', 'vector, and move again.'), ('On the bottom layer, take', 'the top K nearest vectors.')]
    for i, (l1, l2) in enumerate(steps):
        y = 132 + i * 62
        b += [num(844, y, i + 1), tx(868, y + 1, l1, 13.5, True), tx(868, y + 20, l2, 13.5)]
    b += [tx(830, 392, f'Measured: {len(measured)} of 32 vectors.', 14, True, OR), tx(830, 414, 'An exact search measures all 32.', 13),
          bx(826, 436, 318, 126, fill='#fff8e6', stroke='#d9860a'),
          tx(840, 460, 'This picture is HNSW:', 13, True), tx(840, 480, 'Hierarchical Navigable Small World.', 13),
          tx(840, 508, 'Azure SQL Database uses DiskANN.', 13, True, AMB), tx(840, 528, 'Also a graph that the search walks,', 13),
          tx(840, 548, 'and it is kept on disk.', 13)]
    page('content/15-rag/rag-11-layers.svg', 1200, 600, 'A vector index: a small top layer shows the way to the dense bottom layer', (
        f'An animation of a vector index with three layers, of the type HNSW, Hierarchical Navigable Small World. Layer 1 at the top has {len(top)} vectors and is the entry. '
        f'Layer 2 has {len(mid)} vectors. Layer 3 at the bottom has all 32 vectors and is dense. The vectors in each layer are connected in a graph. '
        'The search starts at one vector in the top layer and moves to the vector that is nearest to the question. Then it goes down one layer at that vector and moves again. '
        f'On the bottom layer it arrives near the question and takes the top K nearest vectors. It measured {len(measured)} of 32 vectors, and an exact search measures all 32. '
        'Azure SQL Database uses DiskANN, which is also a graph that the search walks, and it is kept on disk.'), b, an)
    print('  layers:', len(top), len(mid), 32, 'hops', hops, 'measured', len(measured))


def rag_index_search_pair():
    an, b = Anim(16), []
    CW, LH = 8.43, 26
    left = ['CREATE VECTOR INDEX ix_products_vec', 'ON dbo.Products (DescriptionVector)', "WITH (METRIC = 'cosine',", "      TYPE   = 'DiskANN');"]
    right = ['SELECT t.ProductId, t.Name, s.distance', 'FROM VECTOR_SEARCH(', '       TABLE      = dbo.Products AS t,', '       COLUMN     = DescriptionVector,',
             '       SIMILAR_TO = @query,', "       METRIC     = 'cosine',", '       TOP_N      = 10', '     ) AS s', 'ORDER BY s.distance;']
    marks = [('dbo.Products', BL, '#dcecfb', 'TABLE: the table that has the index.'),
             ('DescriptionVector', PU, '#ebe0ff', 'COLUMN: the vector column of the index. It holds the document embeddings.'),
             ("'cosine'", OR, '#ffe3d0', 'METRIC: the SAME metric in the two statements. If not, the search fails.'),
             ('@query', GR, '#e0f0d5', 'SIMILAR_TO: the vector of the question.   TOP_N: the K of "top K".   Then ORDER BY the distance.')]
    b += [bx(40, 66, 480, 360, fill='#fafafa'), tx(60, 96, 'STEP 1, one time: build the index', 15, True),
          bx(550, 66, 610, 360, fill='#f1f7fd', stroke=BL, sw=1.6), tx(570, 96, 'STEP 2, for each question: search the index', 15, True, BL)]
    hl = [bx(40, 440, 1120, 116, fill='#ffffff')]
    for mi, (tok, col, fill, note) in enumerate(marks):
        k = an.on(8 + mi * 20)
        for x0, lines in ((64, left), (574, right)):
            for li, line in enumerate(lines):
                idx = line.find(tok)
                if idx >= 0:
                    hl.append(f'<rect class="{k}" x="{x0 + idx * CW - 3:.1f}" y="{150 + li * LH - 17}" width="{len(tok) * CW + 6:.1f}" height="23" rx="4" fill="{fill}" stroke="{col}" stroke-width="1.4"/>')
        y = 468 + mi * 26
        hl.append(g(k, f'<rect x="60" y="{y - 13}" width="16" height="16" rx="3" fill="{fill}" stroke="{col}" stroke-width="1.4"/>', tx(88, y, note, 13.5, True)))
        if tok == '@query':
            idx = right[6].find('10')
            hl.append(f'<rect class="{k}" x="{574 + idx * CW - 3:.1f}" y="{150 + 6 * LH - 17}" width="{2 * CW + 6:.1f}" height="23" rx="4" fill="{fill}" stroke="{col}" stroke-width="1.4"/>')
    b += hl
    for x0, lines in ((64, left), (574, right)):
        for li, line in enumerate(lines):
            b.append(f'<text x="{x0}" y="{150 + li * LH}" class="m" font-size="14" fill="{INK}" xml:space="preserve">{escape(line)}</text>')
    b += [tx(64, 290, 'The table needs 100 or more rows', 13), tx(64, 310, 'that have a vector.', 13),
          tx(64, 344, "TYPE = 'DiskANN': how the index", 13), tx(64, 364, 'arranges the vectors. The only type.', 13),
          tx(64, 398, 'Usual metric for text: cosine.', 13, True)]
    page('content/15-rag/rag-12-index-search-pair.svg', 1200, 572, 'Approximate search: two statements that must agree', (
        'An animation of two T-SQL statements side by side. Step 1, one time, build the index: CREATE VECTOR INDEX ix_products_vec ON dbo.Products (DescriptionVector) WITH (METRIC = cosine, TYPE = DiskANN). '
        'The table needs 100 or more rows that have a vector. Step 2, for each question, search the index: SELECT t.ProductId, t.Name, s.distance FROM VECTOR_SEARCH with TABLE = dbo.Products AS t, '
        'COLUMN = DescriptionVector, SIMILAR_TO = @query, METRIC = cosine, TOP_N = 10, AS s, ORDER BY s.distance. '
        'The parts that must agree light up in turn. TABLE is the table that has the index. COLUMN is the vector column of the index. METRIC is the same metric in the two statements. '
        'SIMILAR_TO is the vector of the question, and TOP_N is the K of top K.'), b, an)


def rag_keyword():
    an, b = Anim(14), []
    CW = 9.03
    docs = [('Gym shoes, black, size 42', ['Gym', 'shoes'], 'found', GR, ''),
            ('Cleaner for gym shoes', ['gym', 'shoes'], 'found', AMB, 'the same keywords, ANOTHER meaning'),
            ('Gym bag, large', ['Gym'], 'found', MUTED, ''),
            ('Indoor training sneaker', [], 'NOT found', RED, 'the SAME meaning, 0 keywords'),
            ('Coffee machine', [], 'not found', MUTED, '')]
    b += [tx(40, 92, 'The question:', 15, True), bx(150, 70, 70, 32, fill='#ffe3d0', stroke=OR, rx=16), tx(185, 92, 'gym', 15, True, OR, 'middle', True),
          bx(230, 70, 86, 32, fill='#ffe3d0', stroke=OR, rx=16), tx(273, 92, 'shoes', 15, True, OR, 'middle', True),
          tx(760, 92, 'matching keywords', 12.5, True, MUTED, 'middle'), tx(1140, 92, 'result', 12.5, True, MUTED, 'end')]
    for i, (text, words, res, col, note) in enumerate(docs):
        y, at = 112 + i * 70, 6 + i * 13
        b.append(bx(40, y, 1120, 60, rx=5))
        for w in words:
            idx = text.find(w)
            b.append(f'<rect class="{an.on(at)}" x="{66 + idx * CW - 3:.1f}" y="{y + 16}" width="{len(w) * CW + 6:.1f}" height="27" rx="4" fill="#ffe3d0" stroke="{OR}" stroke-width="1.4"/>')
        b += [f'<text x="66" y="{y + 36}" class="m" font-size="15" font-weight="700" fill="{INK}" xml:space="preserve">{escape(text)}</text>',
              g(an.on(at + 5), tx(760, y + 38, str(len(words)), 24, True, OR if words else '#9aa5b1', 'middle'),
                tx(1140, y + (27 if note else 36), res, 14, True, col, 'end'), tx(1140, y + 46, note, 12, True, col, 'end') if note else '')]
    b += [bx(40, 472, 1120, 60, fill='#fafafa'),
          tx(600, 497, 'Keyword search finds the exact words. It does not know the meaning.', 15, True, anchor='middle'),
          tx(600, 518, 'Many matching keywords ≠ the same meaning. The same meaning ≠ many matching keywords.', 13, fill=MUTED, anchor='middle')]
    page('content/15-rag/rag-13-keyword.svg', 1200, 552, 'Keyword search: count the matching words', (
        'An animation. The question has two keywords, gym and shoes. Five product texts are checked in turn, and the matching words light up. '
        'Gym shoes, black, size 42 has 2 matching keywords and is found. Cleaner for gym shoes has 2 matching keywords and is found, with the same keywords and another meaning. '
        'Gym bag, large has 1 matching keyword and is found. Indoor training sneaker has 0 matching keywords and is not found, although it has the same meaning. '
        'Coffee machine has 0 and is not found. Keyword search finds the exact words. It does not know the meaning. '
        'Many matching keywords does not mean the same meaning, and the same meaning does not mean many matching keywords.'), b, an)


def rag_capital():
    an, b = Anim(14), []
    rows = [('Canberra is the capital of Australia', 'a place'), ('Capital punishment in the law', 'crime and punishment'),
            ('Start a name with a capital letter', 'writing'), ('Capital gains tax on an investment', 'finance'),
            ('The main city of the nation: Canberra', 'a place, and no word "capital"')]
    cols = [('Keyword search', 'the WORDS', BL, '#f1f7fd', {0: 'has "capital"', 1: 'has "capital"', 2: 'has "capital"', 3: 'has "capital"'}, 40),
            ('Vector search', 'the MEANING', PU, '#f7f3ff', {0: 'near in meaning', 4: 'near in meaning'}, 420),
            ('Hybrid search', 'the two, as one list', GR, '#eef7e9', {0: 'in the TWO lists: rank 1', 4: 'from the vector list'}, 800)]
    b += [bx(440, 62, 320, 40, fill=OR, stroke=OR, rx=20), tx(600, 88, 'the question: "capital of Australia"', 15, True, '#ffffff', 'middle')]
    for ci, (title, sub, col, fill, found, x) in enumerate(cols):
        b += [bx(x, 118, 360, 372, fill=fill, stroke=col, sw=1.8), tx(x + 20, 150, title, 17, True, col),
              tx(x + 340, 150, 'looks at ' + sub, 12.5, True, MUTED, 'end')]
        for ri, (name, topic) in enumerate(rows):
            y = 168 + ri * 62
            b.append(bx(x + 14, y, 332, 54, stroke='#d5dbdb', sw=1.2, rx=5))
            if ri in found:
                b += [g(an.on(6 + ci * 28 + list(found).index(ri) * 4), bx(x + 14, y, 332, 54, stroke=col, sw=2.4, rx=5), tx(x + 334, y + 43, found[ri], 11.5, True, col, 'end')),
                      tx(x + 26, y + 22, name, 13, True), tx(x + 26, y + 43, topic, 11.5, fill=MUTED)]
            else:
                b += [tx(x + 26, y + 22, name, 13, fill='#9aa5b1'), tx(x + 26, y + 43, topic, 11.5, fill='#b9c2cc')]
    b += [bx(40, 506, 1120, 70, fill='#fafafa'),
          tx(600, 532, 'One word, four meanings: keyword search finds all four and cannot tell them apart.', 14, True, anchor='middle'),
          tx(600, 556, 'One meaning, other words: only vector search finds row 5. Hybrid search uses the two, and the best row is first.', 13, fill=MUTED, anchor='middle')]
    page('content/15-rag/rag-14-capital.svg', 1200, 596, 'The word "capital": why one type of search is not sufficient', (
        'An animation of the question capital of Australia in three types of search on the same five texts. '
        'The texts: Canberra is the capital of Australia, about a place. Capital punishment in the law, about crime and punishment. Start a name with a capital letter, about writing. '
        'Capital gains tax on an investment, about finance. The main city of the nation: Canberra, about a place, with no word capital. '
        'Keyword search looks at the words and finds the first four, because each has the word capital. It cannot tell the four meanings apart, and it does not find the fifth. '
        'Vector search looks at the meaning and finds the first and the fifth. Hybrid search uses the two as one list: the first text is in the two lists, so it is rank 1, and the fifth comes from the vector list.'), b, an)


def rag_search_map():
    d = Diagram(1200, 540, 'The map: three types of search for the retrieve step', (
        'An animated map. At the top, the retrieve step: find the top K chunks. It has three types of search. '
        'Vector search compares the meaning. It has two types: exact, ENN, with VECTOR_DISTANCE, no index and all rows, '
        'and approximate, ANN, with a vector index of the type DiskANN and VECTOR_SEARCH. '
        'Keyword search compares the words. It uses a full-text index with CONTAINS, FREETEXT and CONTAINSTABLE. '
        'Hybrid search takes the list of the vector search and the list of the keyword search and joins them as one list, with reciprocal rank fusion, RRF.'))
    d.chip(600, 100, 'THE RETRIEVE STEP\nfind the top K chunks', w=220, tone='warn')
    d.chip(220, 220, 'VECTOR SEARCH\ncompares the MEANING', w=190, tone='ok')
    d.chip(600, 220, 'HYBRID SEARCH\nthe two lists as one', w=190, tone='ok')
    d.chip(980, 220, 'KEYWORD SEARCH\ncompares the WORDS', w=190, tone='ok')
    d.chip(110, 352, 'EXACT (ENN)\nVECTOR_DISTANCE\nno index, all rows', w=170)
    d.chip(335, 352, 'APPROXIMATE (ANN)\nvector index (DiskANN)\n+ VECTOR_SEARCH', w=210)
    d.chip(600, 352, 'join the lists:\nreciprocal rank\nfusion (RRF)', w=170)
    d.chip(980, 352, 'full-text index\nCONTAINS, FREETEXT\nCONTAINSTABLE', w=190)
    flow = [[(600, 125), (600, 160), (220, 160), (220, 193)], [(600, 125), (600, 160), (980, 160), (980, 193)], [(600, 125), (600, 193)]]
    rest = [[(220, 245), (220, 282), (110, 282), (110, 316)], [(220, 245), (220, 282), (335, 282), (335, 316)],
            [(980, 245), (980, 316)], [(600, 245), (600, 316)]]
    for pts in flow + rest:
        d.edge(pts)
    d.edge([(316, 220), (503, 220)], dashed=True)
    d.edge([(884, 220), (697, 220)], dashed=True)
    d.packets(flow + rest + [[(316, 220), (503, 220)], [(884, 220), (697, 220)]], slot=1.1)
    d.steps(56, 446, [
        ('Vector search.', 'Finds text with a similar meaning. Exact for a small set, approximate for a large table.'),
        ('Keyword search.', 'Finds exact words, phrases and codes. It does not know the meaning.'),
        ('Hybrid search.', 'Runs the two and joins the lists. The usual best choice for RAG.'),
    ], 1088)
    d.write('content/15-rag/rag-15-search-map.svg')


# ------------------------------------------- database objects (05-database-objects)

def obj_cost_of_change():
    an, b = Anim(14), []
    # lane A
    y = 84
    b += [bx(40, y, 1120, 170, fill='#eef7e9', stroke=GR, sw=1.8),
          tx(60, y + 28, 'Change application code', 16, True, GR),
          tx(262, y + 28, 'a class, a service', 13, fill=MUTED)]
    sy = y + 50
    for i, (x, w, head, sub, at) in enumerate([(60, 210, 'Edit the class', 'in the editor', 2),
                                               (310, 210, 'Deploy the new version', 'the pipeline runs', 8),
                                               (560, 210, 'Done', 'about 10 minutes', 14)]):
        b.append(g(an.on(at), bx(x, sy, w, 84, stroke=GR if head == 'Done' else '#7d8998', sw=2.2 if head == 'Done' else 1.4),
                   tx(x + w / 2, sy + 38, head, 15, True, GR if head == 'Done' else INK, 'middle'),
                   tx(x + w / 2, sy + 60, sub, 12.5, fill=MUTED, anchor='middle')))
        if i < 2:
            b.append(arrow([(x + w, sy + 42), (x + w + 38, sy + 42)]))
    b += [tx(820, sy + 26, 'The data is not touched.', 14, True),
          tx(820, sy + 50, 'To go back: deploy the old version.', 13.5, fill=MUTED),
          tx(820, sy + 72, 'No lock. No user waits.', 13.5, fill=MUTED)]
    # lane B
    y = 278
    b += [bx(40, y, 1120, 196, fill='#fdecea', stroke=RED, sw=1.8),
          tx(60, y + 28, 'Change the foundation of a table', 16, True, RED),
          tx(322, y + 28, 'dbo.Orders, 200 million rows, to a different type of table', 13, fill=MUTED)]
    sy = y + 50
    b.append(g(an.on(2), bx(60, sy, 190, 100), num(82, sy + 24, 1),
               tx(155, sy + 58, 'Create the new table', 14.5, True, anchor='middle'),
               tx(155, sy + 80, 'empty, the new type', 12.5, fill=MUTED, anchor='middle')))
    b.append(arrow([(250, sy + 50), (288, sy + 50)]))
    b.append(g(an.on(10), bx(290, sy, 250, 100), num(312, sy + 24, 2),
               tx(415, sy + 50, 'Copy 200 million rows', 14.5, True, anchor='middle'),
               bx(315, sy + 64, 200, 16, fill='#ffffff', stroke=RED, rx=4),
               f'<rect x="315" y="{sy + 64}" width="200" height="16" rx="4" fill="{RED}" opacity=".75">'
               '<animate attributeName="width" dur="14s" repeatCount="indefinite" values="0;0;200;200" keyTimes="0;0.1;0.7;1"/></rect>'))
    b.append(arrow([(540, sy + 50), (578, sy + 50)]))
    b.append(g(an.on(70), bx(580, sy, 190, 100), num(602, sy + 24, 3),
               tx(675, sy + 58, 'Swap the names', 14.5, True, anchor='middle'),
               tx(675, sy + 80, 'keys, indexes, permissions', 12.5, fill=MUTED, anchor='middle')))
    b.append(arrow([(770, sy + 50), (808, sy + 50)]))
    b.append(g(an.on(80), bx(810, sy, 130, 100, stroke=RED, sw=2.2),
               tx(875, sy + 48, 'Done', 15, True, RED, 'middle'),
               tx(875, sy + 70, 'after hours', 12.5, fill=MUTED, anchor='middle')))
    b += [tx(966, sy + 22, 'While it runs:', 14, True),
          tx(966, sy + 46, '• locks on the table', 13.5, fill=MUTED),
          tx(966, sy + 68, '• a large transaction log', 13.5, fill=MUTED),
          tx(966, sy + 90, '• a slow application', 13.5, fill=MUTED)]
    b += [bx(40, 496, 1120, 56, fill='#fafafa'),
          tx(600, 520, 'Code is easy to change. The shape of stored data is not.', 15, True, anchor='middle'),
          tx(600, 541, 'So you select the type of each table before the first row, from the requirements.', 13, fill=MUTED, anchor='middle')]
    page('content/05-database-objects/obj-1-cost-of-change.svg', 1200, 572, 'The same word "change", two very different costs', (
        'An animation with two lanes. Lane 1, change application code: edit the class, deploy the new version, done in about 10 minutes. '
        'The data is not touched, to go back you deploy the old version, and no user waits. '
        'Lane 2, change the foundation of a table, dbo.Orders with 200 million rows, to a different type of table: '
        'step 1 create the new empty table, step 2 copy 200 million rows while a progress bar fills slowly, step 3 swap the names, keys, indexes and permissions, and it is done after hours. '
        'While it runs there are locks on the table, a large transaction log and a slow application. '
        'Code is easy to change. The shape of stored data is not. So you select the type of each table before the first row, from the requirements.'), b, an)


def obj_the_map():
    an, b = Anim(26), []
    groups = [
        ('TABLE DESIGN', BL, '#f1f7fd', [
            ('Take orders: many small reads and writes', 'Rowstore table', 'the default'),
            ('A sales report over 200 million order lines', 'Columnstore index', 'stores each column together'),
        ]),
        ('SPECIALIZED TABLES', PU, '#f7f3ff', [
            ('"What was the price on 1 November?"', 'Temporal table', 'the engine keeps each old version'),
            ('Prove that no person changed a payment', 'Ledger table', 'hashes that show a change'),
            ('Shopping carts: thousands of writes each second', 'In-memory table', 'rows live in memory'),
            ('"Customers who bought this also bought …"', 'Graph tables', 'nodes and edges'),
            ('Read Parquet files in the lake, with no copy', 'External table', 'the data stays outside'),
        ]),
        ('CONSTRAINTS', GR, '#eef7e9', [
            ('No order without a customer. No quantity of 0', 'Constraints', 'PK, FK, UNIQUE, CHECK, DEFAULT'),
        ]),
        ('ADVANCED FEATURES', AMB, '#fff8e6', [
            ('Each product category has different attributes', 'JSON column', 'a flexible part in a fixed table'),
            ('One order number for the web and the shop tables', 'SEQUENCE', 'a number maker outside the table'),
        ]),
        ('PARTITIONING', '#00a4a6', '#e6f6f7', [
            ('5 years of orders. Remove the oldest month quickly', 'Partitioned table', 'one table, stored in parts'),
        ]),
    ]
    b += [tx(262, 84, 'WHAT THE ORDERING APP NEEDS', 12.5, True, MUTED),
          tx(770, 84, 'THE OBJECT THAT DOES IT IN THE ENGINE', 12.5, True, MUTED)]
    y, n = 98, 0
    for name, col, fill, rows in groups:
        h = len(rows) * 46 + 10
        b += [bx(40, y, 1120, h, fill=fill, stroke=col, sw=1.6),
              tx(56, y + 32, name, 12.5, True, col)]
        for i, (need, obj, sub) in enumerate(rows):
            ry = y + 8 + i * 46
            b += [bx(250, ry, 440, 36), tx(266, ry + 23, need, 13.5)]
            b.append(g(an.on(3 + n * 7.5),
                       arrow([(690, ry + 18), (756, ry + 18)], colour=col, sw=2),
                       bx(758, ry, 386, 36, stroke=col, sw=2),
                       tx(774, ry + 23, obj, 14, True, col),
                       tx(774 + len(obj) * 9.6 + 10, ry + 23, sub, 12.5, fill=MUTED)))
            n += 1
        y += h + 10
    b += [bx(40, y + 4, 1120, 50, fill='#fafafa'),
          tx(600, y + 35, 'Read the requirement first. The requirement selects the object, not the other way round.', 14.5, True, anchor='middle')]
    page('content/05-database-objects/obj-2-the-map.svg', 1200, y + 74, 'The map: from a requirement to a database object', (
        'An animated map with two columns: what the ordering app needs, and the object that does it in the engine. The rows are in five groups. '
        'Table design: take orders with many small reads and writes, a rowstore table, the default. A sales report over 200 million order lines, a columnstore index. '
        'Specialized tables: what was the price on 1 November, a temporal table. Prove that no person changed a payment, a ledger table. '
        'Shopping carts with thousands of writes each second, an in-memory table. Customers who bought this also bought, graph tables. '
        'Read Parquet files in the lake with no copy, an external table. '
        'Constraints: no order without a customer and no quantity of 0, constraints: primary key, foreign key, unique, check and default. '
        'Advanced features: each product category has different attributes, a JSON column. One order number for the web and the shop tables, a sequence. '
        'Partitioning: 5 years of orders and remove the oldest month quickly, a partitioned table. '
        'Read the requirement first. The requirement selects the object.'), b, an)


def obj_add_it_later():
    b = []
    rows = [
        ('CHECK or FOREIGN KEY', 'Yes', GR, '#eef7e9', 'ALTER TABLE. The engine checks each row that is there. One bad row stops it.'),
        ('Temporal table', 'Yes, but', AMB, '#fff8e6', 'ALTER TABLE. The history starts on that day. The past before it is lost.'),
        ('Columnstore index', 'Yes, but', AMB, '#fff8e6', 'The engine builds the full table again in the new format.'),
        ('Partitioning', 'Yes, but', AMB, '#fff8e6', 'The table is built again on the partition scheme.'),
        ('A larger data type', 'Yes, but', AMB, '#fff8e6', 'int to bigint writes each row again. Drop the key and the indexes first.'),
        ('IDENTITY to SEQUENCE', 'No ALTER', RED, '#fdecea', 'You cannot remove IDENTITY from a column. New column or new table, then copy.'),
        ('In-memory table', 'No ALTER', RED, '#fdecea', 'New table, copy the rows, swap the names.'),
        ('Ledger table', 'No ALTER', RED, '#fdecea', 'New table and copy. And you can never turn ledger off.'),
    ]
    b += [tx(56, 86, 'YOU WANT TO ADD', 12.5, True, MUTED), tx(300, 86, 'LATER?', 12.5, True, MUTED),
          tx(430, 86, 'WHAT IT COSTS ON A TABLE THAT HAS ROWS', 12.5, True, MUTED)]
    for i, (obj, ans, col, fill, cost) in enumerate(rows):
        y = 98 + i * 50
        b += [bx(40, y, 1120, 42, fill=fill, stroke=col, sw=1.5),
              tx(56, y + 26, obj, 14.5, True),
              bx(292, y + 7, 112, 28, stroke=col, sw=1.8, rx=14), tx(348, y + 26, ans, 13.5, True, col, 'middle'),
              tx(430, y + 26, cost, 13.5)]
    y = 98 + len(rows) * 50 + 6
    b += [bx(40, y, 1120, 50, fill='#fafafa'),
          tx(600, y + 31, 'Green: cheap. Amber: possible, but you lose time or history. Red: a migration.', 14.5, True, anchor='middle')]
    page('content/05-database-objects/obj-3-add-it-later.svg', 1200, y + 70, 'Can you add it later?', (
        'A list of eight objects, and what it costs to add each one to a table that has rows. '
        'A check or foreign key constraint: yes, with ALTER TABLE; the engine checks each row that is there and one bad row stops it. '
        'A temporal table: yes, but the history starts on that day and the past before it is lost. '
        'A columnstore index: yes, but the engine builds the full table again in the new format. '
        'Partitioning: yes, but the table is built again on the partition scheme. '
        'A larger data type: yes, but int to bigint writes each row again, and you drop the key and the indexes first. '
        'Identity to sequence: no ALTER; you cannot remove identity from a column, so you make a new column or a new table and copy. '
        'An in-memory table: no ALTER; new table, copy the rows, swap the names. '
        'A ledger table: no ALTER; new table and copy, and you can never turn ledger off.'), b)


def obj_where_it_runs():
    b = []
    cols = [(430, 'sql-server', 'SQL Server', 'your machine or a VM'),
            (620, 'sql-database', 'Azure SQL', 'Database'),
            (810, 'sql-managed-instance', 'Azure SQL', 'Managed Instance'),
            (1000, None, "SQL database", "in Microsoft Fabric")]
    for x, icon, l1, l2 in cols:
        if icon:
            b.append(f'<image href="{icon_uri(icon)}" x="{x - 22}" y="74" width="44" height="44"/>')
        else:
            b += [bx(x - 22, 74, 44, 44, fill='#e6f6f7', stroke='#00a4a6', sw=1.8, rx=8), tx(x, 103, 'F', 20, True, '#00a4a6', 'middle')]
        b += [tx(x, 138, l1, 13.5, True, anchor='middle'), tx(x, 155, l2, 12.5, fill=MUTED, anchor='middle')]
    Y, N, P = (GR, '#eef7e9'), (RED, '#fdecea'), (AMB, '#fff8e6')
    rows = [
        ('Temporal table', [('Yes', Y), ('Yes', Y), ('Yes', Y), ('Yes', Y)]),
        ('Columnstore index', [('Yes', Y), ('Yes|not Basic, S0 to S2', P), ('Yes', Y), ('Yes|clustered: with the table', P)]),
        ('In-memory table', [('Yes', Y), ('Premium and|Business Critical only', P), ('Business Critical|only', P), ('No', N)]),
        ('Ledger table', [('Yes|from SQL Server 2022', Y), ('Yes', Y), ('Yes', Y), ('No', N)]),
        ('Your own filegroups', [('Yes', Y), ('No|PRIMARY only', N), ('Yes', Y), ('No|PRIMARY only', N)]),
    ]
    for i, (name, cells) in enumerate(rows):
        y = 176 + i * 62
        b += [bx(40, y, 1120, 54, fill='#fafafa'), tx(58, y + 32, name, 14.5, True)]
        for (x, *_), (text, (col, fill)) in zip(cols, cells):
            parts = text.split('|')
            b.append(bx(x - 90, y + 6, 180, 42, fill=fill, stroke=col, sw=1.5))
            if len(parts) == 1:
                b.append(tx(x, y + 32, parts[0], 14, True, col, 'middle'))
            else:
                b += [tx(x, y + 24, parts[0], 13, True, col, 'middle'), tx(x, y + 41, parts[1], 12, fill=INK, anchor='middle')]
    y = 176 + len(rows) * 62 + 4
    b += [bx(40, y, 1120, 50, fill='#fafafa'),
          tx(600, y + 31, 'The same T-SQL engine in four places. But not each object is in each place, or in each service tier.', 14.5, True, anchor='middle')]
    page('content/05-database-objects/obj-4-where-it-runs.svg', 1200, y + 70, 'Where each object is available', (
        'A table with four platforms: SQL Server on your machine or a virtual machine, Azure SQL Database, Azure SQL Managed Instance, and SQL database in Microsoft Fabric. '
        'Temporal table: yes on all four. '
        'Columnstore index: yes on all four; in Azure SQL Database not in the tiers Basic and S0 to S2; in Fabric a clustered columnstore index must be created with the table. '
        'In-memory table: yes in SQL Server; in Azure SQL Database only in the tiers Premium and Business Critical; in Managed Instance only in Business Critical; not in Fabric. '
        'Ledger table: yes from SQL Server 2022, yes in Azure SQL Database and Managed Instance, not in Fabric. '
        'Your own filegroups: yes in SQL Server and Managed Instance; Azure SQL Database and Fabric have only the PRIMARY filegroup.'), b)



# ------------------------------------------- platforms (05-database-objects, lessons 02 to 04)

TEAL = '#00a4a6'


def fabric_tile(x, y, size=48):
    """Fabric has no icon in public/azure-icons: a plain tile with an F."""
    return (bx(x - size / 2, y - size / 2, size, size, fill='#e6f6f7', stroke=TEAL, sw=1.8, rx=8)
            + tx(x, y + 7, 'F', 21, True, TEAL, 'middle'))


def plat_ladder():
    an, b = Anim(16), []
    W = 202
    cols = [(292, 'Physical server', 'one machine, one SQL Server'),
            (514, 'Private cloud', 'your machines, cut into VMs'),
            (736, 'SQL Server on a VM', 'IaaS: you rent a machine'),
            (958, 'Azure SQL', 'PaaS: you rent a database')]
    b += [bx(292, 64, 868, 28, fill='#ffffff', stroke=INK, sw=1.4, rx=14),
          tx(726, 83, 'HYBRID CLOUD = some systems on the left side, some on the right side', 12.5, True, anchor='middle'),
          bx(292, 100, 424, 28, fill='#f4f4f4', stroke='#7d8998', rx=4), tx(504, 119, 'ON-PREMISES: in your building', 12.5, True, MUTED, 'middle'),
          bx(736, 100, 424, 28, fill='#f1f7fd', stroke=BL, rx=4), tx(948, 119, 'AZURE: in a building of Microsoft', 12.5, True, BL, 'middle')]
    for i, (x, name, sub) in enumerate(cols):
        b += [bx(x, 136, W, 58, fill='#ffffff', stroke=INK), num(x + 20, 156, i + 1),
              tx(x + 40, 161, name, 13.5, True), tx(x + 12, 183, sub, 12, fill=MUTED)]
    rows = [('Tables, indexes, data, queries', 'the design of the database'),
            ('SQL Server', 'install, patch, configure'),
            ('Backups, high availability', 'a second copy, a restore'),
            ('Operating system', 'Windows Server or Linux'),
            ('Virtual machines', 'Hyper-V or VMware'),
            ('Hardware and building', 'power, cooling, network')]
    own = ['YYYY', 'YYYM', 'YYTM', 'YYYM', '-YMM', 'YYMM']
    for r, (name, sub) in enumerate(rows):
        y = 204 + r * 52
        b += [bx(40, y, 240, 46, fill='#fafafa'), tx(54, y + 20, name, 13.5, True), tx(54, y + 37, sub, 11.5, fill=MUTED)]
        for c, (x, *_) in enumerate(cols):
            o = own[r][c]
            if o == '-':
                b += [bx(x, y, W, 46, fill='#ffffff', stroke='#c9cfd6'), tx(x + W / 2, y + 28, 'not used', 12.5, fill=MUTED, anchor='middle')]
            elif o in 'YT':
                b += [bx(x, y, W, 46, fill='#fff8e6', stroke=AMB),
                      tx(x + W / 2, y + 28, 'You' if o == 'Y' else 'You, with tools that help', 13.5, True, AMB, 'middle')]
            else:
                b += [bx(x, y, W, 46, fill='#ffffff', stroke='#c9cfd6'),
                      g(an.on(12 + (c - 2) * 30 + (5 - r) * 4), bx(x, y, W, 46, fill='#eef7e9', stroke=GR),
                        tx(x + W / 2, y + 28, 'Microsoft', 13.5, True, GR, 'middle'))]
    b += [bx(40, 524, 1120, 50, fill='#fafafa'),
          tx(600, 555, 'Each step to the right: you manage less, and you control less. Your tables stay yours on each step.', 14.5, True, anchor='middle')]
    page('content/05-database-objects/plat-1-the-ladder.svg', 1200, 594, 'Who manages what: four steps', (
        'An animated table with four steps from left to right, and six layers. '
        'Steps 1 and 2 are on-premises, in your building. Steps 3 and 4 are in Azure, in a building of Microsoft. Hybrid cloud is a mix of the two sides. '
        'Step 1, a physical server, one machine with one SQL Server: you manage the hardware and building, the operating system, the backups and high availability, SQL Server, and the tables. Virtual machines are not used. '
        'Step 2, a private cloud, your machines cut into virtual machines: you manage all six layers, and the virtual machines too. '
        'Step 3, SQL Server on an Azure virtual machine, infrastructure as a service: Microsoft manages the hardware, the building and the virtual machines. '
        'You manage the operating system, SQL Server, and the backups and high availability with tools that help, and the tables. '
        'Step 4, Azure SQL, platform as a service: Microsoft manages the hardware, the virtual machines, the operating system, the backups and high availability, and SQL Server. '
        'You manage only the tables, indexes, data and queries. '
        'Each step to the right: you manage less, and you control less.'), b, an)


def plat_what_it_takes():
    an, b = Anim(18), []
    y = 84
    b += [bx(40, y, 1120, 212, fill='#fff8e6', stroke=AMB, sw=1.8),
          tx(60, y + 28, 'A database on your own physical server', 16, True, AMB)]
    steps = [('Buy a server', 'CPU, memory, disks,', 'a rack, power, cooling'),
             ('Install the OS', 'Windows Server', 'or Linux'),
             ('Lay out storage', 'data, log and tempdb', 'on separate fast disks'),
             ('Install SQL Server', 'a license, memory,', 'security, firewall'),
             ('Run it each day', 'patches, backups,', 'broken disks'),
             ('Add a 2nd server', 'for high availability', 'and set up failover')]
    for i, (h, l1, l2) in enumerate(steps):
        x, sy = 60 + i * 182, y + 46
        b.append(g(an.on(2 + i * 9), bx(x, sy, 170, 104), num(x + 20, sy + 22, i + 1),
                   tx(x + 40, sy + 27, h, 13.5, True),
                   tx(x + 14, sy + 62, l1, 12.5, fill=MUTED), tx(x + 14, sy + 80, l2, 12.5, fill=MUTED)))
    b += [tx(60, y + 190, 'Weeks before the first CREATE TABLE. And the server has the size of the busiest day, so on most days it does almost nothing.', 13.5, True)]
    y = 316
    b += [bx(40, y, 1120, 150, fill='#eef7e9', stroke=GR, sw=1.8),
          tx(60, y + 28, 'A database as a service (PaaS)', 16, True, GR)]
    for i, (h, l1) in enumerate([('Create the database', 'in the portal, or with a script'),
                                 ('Ready in minutes', 'patches, backups, failover: included'),
                                 ('Change the size later', 'when the load changes')]):
        x, sy = 60 + i * 290, y + 46
        b.append(g(an.on(60 + i * 8), bx(x, sy, 250, 80, stroke=GR, sw=1.8),
                   tx(x + 125, sy + 34, h, 14.5, True, anchor='middle'), tx(x + 125, sy + 56, l1, 12.5, fill=MUTED, anchor='middle')))
        if i < 2:
            b.append(arrow([(x + 250, sy + 40), (x + 288, sy + 40)]))
    b += [tx(930, y + 76, 'Your time goes to', 13.5, True), tx(930, y + 98, 'the tables, not to', 13.5, True), tx(930, y + 120, 'the machine.', 13.5, True)]
    page('content/05-database-objects/plat-2-what-it-takes.svg', 1200, 486, 'What it takes before the first CREATE TABLE', (
        'An animation with two lanes. A database on your own physical server needs six steps: buy a server with CPU, memory, disks, a rack, power and cooling; '
        'install the operating system; lay out the storage with data, log and tempdb on separate fast disks; install SQL Server with a license, memory, security and firewall settings; '
        'run it each day with patches, backups and broken disks; and buy a second server for high availability and set up failover. '
        'That is weeks before the first CREATE TABLE, and the server has the size of the busiest day, so on most days it does almost nothing. '
        'A database as a service needs three steps: create the database in the portal or with a script, it is ready in minutes with patches, backups and failover included, and you change the size later when the load changes. '
        'Your time goes to the tables, not to the machine.'), b, an)


def plat_private_cloud():
    an, b = Anim(14), []
    hosts = [80, 340, 600]

    def vm(x, name, col=BL):
        return bx(x, 190, 108, 96, fill='#f1f7fd', stroke=col, sw=1.6) + tx(x + 54, 216, name, 13.5, True, col, 'middle') \
            + tx(x + 54, 242, 'its own OS', 12, fill=MUTED, anchor='middle') + tx(x + 54, 262, 'SQL Server', 12.5, True, anchor='middle')

    b += [tx(80, 94, 'One pool of hardware, cut into virtual machines (VMs)', 15, True)]
    b += [vm(80, 'VM A'), vm(202, 'VM B'), vm(600, 'VM D')]
    b.append(g(an.on(0, 46), vm(340, 'VM C')))
    b.append(g(an.on(56), vm(722, 'VM C', GR), tx(776, 180, 'started again here', 12, True, GR, 'middle')))
    b += [bx(80, 306, 750, 44, fill='#f7f3ff', stroke=PU, sw=1.6),
          tx(455, 333, 'Virtualization layer: Hyper-V or VMware', 14, True, PU, 'middle')]
    for i, x in enumerate(hosts):
        b += [bx(x, 370, 230, 76, fill='#f4f4f4', stroke=INK), tx(x + 115, 402, f'Physical server {i + 1}', 14, True, anchor='middle'),
              tx(x + 115, 424, 'CPU, memory, disks', 12.5, fill=MUTED, anchor='middle')]
    b.append(g(an.on(36), bx(340, 370, 230, 76, fill='#fdecea', stroke=RED, sw=2.2),
               tx(455, 402, 'Physical server 2', 14, True, RED, 'middle'), tx(455, 424, '✗ the hardware fails', 13, True, RED, 'middle')))
    b.append(g(an.on(46, 60), arrow([(450, 180), (450, 150), (776, 150), (776, 166)], colour=RED, sw=2.2)))
    b += [bx(870, 190, 290, 256, fill='#fff8e6', stroke=AMB, sw=1.6),
          tx(890, 220, 'Appliance', 15, True, AMB),
          tx(890, 250, 'Hardware and software that', 13), tx(890, 270, 'you buy as one box, made for', 13),
          tx(890, 290, 'one task. For example: a box', 13), tx(890, 310, 'for a data warehouse.', 13),
          tx(890, 350, 'You put it in the same', 13, fill=MUTED), tx(890, 370, 'building. You still own it.', 13, fill=MUTED)]
    b += [bx(40, 466, 1120, 56, fill='#fafafa'),
          tx(600, 490, 'For your teams it works like a cloud: a new database server in minutes, not weeks.', 15, True, anchor='middle'),
          tx(600, 511, 'But your company still buys, pays for and repairs all the hardware.', 13, fill=MUTED, anchor='middle')]
    page('content/05-database-objects/plat-3-private-cloud.svg', 1200, 542, 'A private cloud: your hardware, with a virtualization layer', (
        'An animation. Three physical servers are at the bottom. On top of them is a virtualization layer, Hyper-V or VMware. '
        'On top of that are four virtual machines, A, B, C and D. Each one has its own operating system and its own SQL Server. '
        'Physical server 2 fails. Virtual machine C, which was on it, is started again on physical server 3. '
        'On the right, an appliance: hardware and software that you buy as one box, made for one task, for example a data warehouse. You still own it. '
        'For your teams a private cloud works like a cloud, with a new database server in minutes. But your company still buys, pays for and repairs all the hardware.'), b, an)


def plat_which_platform():
    d = Diagram(1200, 640, 'Which platform? Three questions, in this order', (
        'An animated decision map. Question 1: do you need the operating system, or a specific version of SQL Server? Yes: SQL Server on an Azure virtual machine, infrastructure as a service. '
        'No: question 2. Do you need instance features: SQL Server Agent, cross-database queries, linked servers, Service Broker? Yes: Azure SQL Managed Instance, the usual choice to move an application that exists. '
        'No: question 3. Must the data be ready for analytics in Fabric with no pipeline? Yes: SQL database in Microsoft Fabric. '
        'No: Azure SQL Database, the default for a new cloud application.'))
    qx, ax = 330, 900
    d.chip(qx, 120, '1. Do you need the operating system,\nor a specific version of SQL Server?', w=420, tone='warn')
    d.chip(qx, 270, '2. Do you need instance features?\nSQL Server Agent, cross-database queries,\nlinked servers, Service Broker', w=420, tone='warn')
    d.chip(qx, 420, '3. Must the data be ready for analytics\nin Fabric, with no pipeline?', w=420, tone='warn')
    d.node(ax, 106, 'sql-server', 'SQL Server on Azure VM', 'IaaS · all control, all the work')
    d.node(ax, 256, 'sql-managed-instance', 'Azure SQL Managed Instance', 'PaaS · move an application that exists')
    d.layers['nodes'].append(fabric_tile(ax, 410, 52) + tx(ax, 455, 'SQL database in Fabric', 14, True, anchor='middle')
                             + tx(ax, 471, 'SaaS · a copy for analytics is included', 12, fill=MUTED, anchor='middle'))
    d.node(qx, 544, 'sql-database', 'Azure SQL Database', 'PaaS · the default for a new cloud application')
    yes = [[(540, 120), (862, 120)], [(540, 270), (862, 270)], [(540, 420), (866, 420)]]
    no = [[(qx, 146), (qx, 234)], [(qx, 305), (qx, 392)], [(qx, 446), (qx, 510)]]
    for p in yes + no:
        d.edge(p)
    for p in yes:
        d.edge_label(700, p[0][1] + 4, 'Yes')
    for p in no:
        d.edge_label(qx, (p[0][1] + p[1][1]) / 2 + 5, 'No')
    d.packets([no[0], no[1], no[2]], slot=1.4)
    d.write('content/05-database-objects/plat-4-which-platform.svg')


def plat_instance_or_database():
    d = Diagram(1200, 580, 'An instance with many databases, or one database that stands alone', (
        'Two pictures. Left: Azure SQL Managed Instance, inside a virtual network, your private network in Azure. One instance holds many databases, here ShopDb and StockDb. '
        'A query in ShopDb can read StockDb with a three-part name: SELECT FROM StockDb.dbo.Inventory. The instance also has SQL Server Agent, linked servers, Service Broker and Database Mail. '
        'Right: Azure SQL Database. The logical server is a name for the connection, not an instance. Each database stands alone: '
        'there is no three-part name between ShopDb and StockDb, no SQL Server Agent, no linked servers, no Service Broker and no Database Mail.'))
    d.group('teal', 40, 70, 560, 400, 'Virtual network', 'your private network in Azure')
    d.group('server', 60, 112, 520, 340, 'Azure SQL Managed Instance', 'one instance, many databases', icon='sql-managed-instance')
    d.node(170, 210, 'sql-database', 'ShopDb')
    d.node(400, 210, 'sql-database', 'StockDb')
    d.edge([(206, 210), (364, 210)], both=True)
    d.edge_label(285, 296, 'SELECT … FROM StockDb.dbo.Inventory')
    d.layers['notes'].append(tx(285, 316, 'a three-part name: database.schema.table', 12, fill=MUTED, anchor='middle'))
    d.chip(190, 368, 'SQL Server Agent', w=170, tone='ok')
    d.chip(420, 368, 'Linked servers', w=170, tone='ok')
    d.chip(190, 414, 'Service Broker', w=170, tone='ok')
    d.chip(420, 414, 'Database Mail', w=170, tone='ok')

    d.layers['notes'].append(tx(640, 96, 'Azure SQL Database', 14.5, True))
    d.group('server', 640, 112, 520, 340, 'Logical server', 'a name for the connection, not an instance', icon='sql-server')
    d.node(750, 210, 'sql-database', 'ShopDb')
    d.node(980, 210, 'sql-database', 'StockDb')
    d.layers['notes'].append(tx(865, 222, '✗', 30, True, RED, 'middle'))
    d.edge_label(865, 296, 'no three-part name between databases')
    d.chip(770, 368, 'No SQL Server Agent', w=180, tone='warn')
    d.chip(1010, 368, 'No linked servers', w=180, tone='warn')
    d.chip(770, 414, 'No Service Broker', w=180, tone='warn')
    d.chip(1010, 414, 'No Database Mail', w=180, tone='warn')
    d.steps(56, 506, [
        ('Managed Instance.', 'An application that was written for a full SQL Server finds what it expects.'),
        ('SQL Database.', 'Each database is its own service. Less to manage, and fewer features around the database.'),
    ], 1088)
    d.write('content/05-database-objects/plat-5-instance-or-database.svg')


def plat_mi_link():
    d = Diagram(1200, 480, 'Managed Instance link: SQL Server in your building, a copy in Azure', (
        'An animated picture. On the left, your data centre, with a SQL Server that holds the ordering database and takes the reads and writes. '
        'On the right, Azure SQL Managed Instance, with the same database as a read-only copy, near real time. '
        'Between them is the Managed Instance link: a distributed availability group sends each change from SQL Server to Azure. '
        'Three uses. Read offloading: reports read the copy in Azure. Disaster recovery: if the building fails, the copy in Azure can take over. '
        'Migration with minimal downtime: the copy stays in sync and you change over in a short planned moment.'))
    d.group('outside', 40, 80, 380, 236, 'Your data centre', 'on-premises')
    d.node(230, 170, 'sql-server', 'SQL Server', 'the ordering database\nreads and writes')
    d.group('server', 780, 80, 380, 236, 'Azure SQL Managed Instance', icon='sql-managed-instance')
    d.node(970, 170, 'sql-database', 'The same database', 'a copy, near real time\nread-only')
    d.edge([(270, 170), (930, 170)])
    d.edge_label(600, 158, 'Managed Instance link')
    d.edge_label(600, 198, 'a distributed availability group sends each change')
    d.packets([[(270, 170), (930, 170)]], slot=2.2)
    d.steps(56, 358, [
        ('Read offloading.', 'Reports read the copy in Azure. The server in your building does the orders.'),
        ('Disaster recovery.', 'If the building fails, the copy in Azure can take over.'),
        ('Migration with minimal downtime.', 'The copy stays in sync. You change over in a short, planned moment.'),
    ], 1088)
    d.write('content/05-database-objects/plat-6-mi-link.svg')


def plat_fabric_mirroring():
    d = Diagram(1200, 560, 'SQL database in Fabric: one write, two copies', (
        'An animated picture of a Fabric workspace. Step 1: the ordering app writes orders to the SQL database, the live tables. '
        'Step 2: automatic mirroring copies each insert, update and delete to OneLake as Delta Parquet files, with no pipeline and no trigger. '
        'Step 3: the SQL analytics endpoint gives a read-only T-SQL view of those files. '
        'Step 4: an analyst runs a heavy report on the SQL analytics endpoint. The report reads the copy, so it does not slow down the orders.'))
    d.node(110, 215, 'app-service', 'Ordering app', 'takes orders')
    d.group('teal', 230, 80, 930, 290, 'Fabric workspace')
    d.node(360, 215, 'sql-database', 'SQL database', 'the live tables\nmany small writes')
    d.group('green', 500, 126, 270, 210, 'OneLake', 'the storage of Fabric')
    d.chip(635, 215, 'Delta Parquet files\na copy of each table', w=220)
    d.chip(920, 215, 'SQL analytics endpoint\nread-only T-SQL', w=210, tone='ok')
    d.node(1095, 205, 'users', 'Analyst', 'a heavy report', size=44)
    d.edge([(142, 215), (328, 215)])
    d.edge([(392, 215), (523, 215)])
    d.edge([(747, 215), (813, 215)])
    d.edge([(1070, 205), (1027, 211)])
    d.badge(186, 215, 1)
    d.badge(446, 215, 2)
    d.badge(790, 240, 3)
    d.badge(1048, 180, 4)
    d.packets([[(142, 215), (328, 215)], [(392, 215), (523, 215)], [(747, 215), (813, 215)], [(1070, 205), (1027, 211)]])
    d.steps(56, 410, [
        ('The app writes.', 'INSERT, UPDATE, DELETE in the SQL database. This is the operational (OLTP) side.'),
        ('Automatic mirroring.', 'Fabric copies each change to OneLake as Delta Parquet. No pipeline, no trigger, no set-up.'),
        ('SQL analytics endpoint.', 'A read-only T-SQL view of the copy. Each table that you create shows here.'),
        ('The report reads the copy.', 'A heavy query does not touch the live tables, so the orders stay fast.'),
    ], 1088)
    d.write('content/05-database-objects/plat-7-fabric-mirroring.svg')


def plat_two_systems_or_one():
    an, b = Anim(14), []
    lanes = [
        (84, 'Classic: two systems, and a pipeline that you build', AMB, '#fff8e6',
         [('Operational database', 'the orders'), ('ETL pipeline', 'runs each night'), ('Data warehouse', 'a second system'), ('Report', '')],
         ['The report shows yesterday.', 'You build, run and repair', 'the pipeline.'], 4),
        (272, 'SQL database in Fabric: the copy is part of the product', GR, '#eef7e9',
         [('SQL database', 'the orders'), ('Automatic mirroring', 'always on'), ('OneLake', 'Delta Parquet files'), ('Report', '')],
         ['The report is near real time.', 'There is no pipeline', 'to build.'], 50),
    ]
    for y, name, col, fill, boxes, notes, t0 in lanes:
        b += [bx(40, y, 1120, 168, fill=fill, stroke=col, sw=1.8), tx(60, y + 28, name, 16, True, col)]
        sy = y + 50
        for i, (h, s) in enumerate(boxes):
            x = 60 + i * 218
            b.append(g(an.on(t0 + i * 9), bx(x, sy, 180, 90, stroke=col if i == 1 else '#7d8998', sw=2 if i == 1 else 1.4),
                       tx(x + 90, sy + (50 if not s else 40), h, 14, True, anchor='middle'),
                       tx(x + 90, sy + 62, s, 12.5, fill=MUTED, anchor='middle')))
            if i < 3:
                b.append(arrow([(x + 180, sy + 45), (x + 216, sy + 45)]))
        for i, n in enumerate(notes):
            b.append(tx(936, sy + 28 + i * 22, n, 13.5, i == 0, INK if i == 0 else MUTED))
    page('content/05-database-objects/plat-8-two-systems-or-one.svg', 1200, 460, 'From the orders to the report: two ways', (
        'An animation with two lanes. Classic: an operational database with the orders, an ETL pipeline that runs each night, a data warehouse as a second system, and a report. '
        'The report shows yesterday, and you build, run and repair the pipeline. '
        'SQL database in Fabric: the SQL database with the orders, automatic mirroring that is always on, OneLake with Delta Parquet files, and a report. '
        'The report is near real time, and there is no pipeline to build.'), b, an)



if __name__ == '__main__':
    plat_ladder()
    plat_what_it_takes()
    plat_private_cloud()
    plat_which_platform()
    plat_instance_or_database()
    plat_mi_link()
    plat_fabric_mirroring()
    plat_two_systems_or_one()
    obj_cost_of_change()
    obj_the_map()
    obj_add_it_later()
    obj_where_it_runs()
    rag_retrieval_decides()
    rag_angle()
    rag_meaning_map()
    rag_tradeoff()
    rag_exact_rows()
    rag_layers()
    rag_index_search_pair()
    rag_keyword()
    rag_capital()
    rag_search_map()
    change_functions_logic()
    change_trigger_loop()
    change_ces_flow()
    change_ct_flow()
    change_cdc_vs_ct()
    change_cdc_flow()
    change_cdc_operations()
    rag_invoke()
    rag_flow()
    search_rrf()
    search_fulltext_parts()
    search_three_searches()
    search_enn_ann()
    search_store_loop()
    search_rowcount_run()
    search_vector_dimensions()
    model_chatbot_flow()
    model_access_chain()
    model_objects_chain()
    model_chunk_pipeline()

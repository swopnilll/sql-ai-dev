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


if __name__ == '__main__':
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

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


if __name__ == '__main__':
    search_enn_ann()
    search_store_loop()
    search_rowcount_run()
    search_vector_dimensions()
    model_chatbot_flow()
    model_access_chain()
    model_objects_chain()
    model_chunk_pipeline()

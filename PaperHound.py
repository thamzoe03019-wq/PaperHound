from datetime import date, timedelta
from bs4 import BeautifulSoup
import requests
from pathlib import Path
from html import escape
import webbrowser
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

topic_keywords = {
    "Biochemistry": [
        "biochemistry",
        "protein",
        "enzyme",
        "metabolism",
        "metabolomics",
        "molecular interaction"
    ],

    "Genetics and Molecular Biology": [
        "genetics",
        "gene",
        "genome",
        "molecular biology",
        "gene expression",
        "mutation",
        "dna",
        "rna",
        "transcriptome"
    ],

    "Biomedical Technologies": [
        "biomedical technology",
        "medical device",
        "biosensor",
        "biomedical imaging",
        "diagnostic technology",
        "artificial intelligence healthcare",
        "machine learning healthcare"
    ],

    "Oncology and Cancer Research": [
        "cancer",
        "oncology",
        "tumor",
        "tumour",
        "carcinoma",
        "leukemia",
        "lymphoma",
        "metastasis",
        "immunotherapy"
    ],

    "Microbiology and Immunology": [
        "microbiology",
        "bacteria",
        "bacterial",
        "virus",
        "viral",
        "pathogen",
        "infection",
        "immunology",
        "immune",
        "antibody"
    ],

    "Genomics and Bioinformatics": [
        "genomics",
        "bioinformatics",
        "computational biology",
        "sequence analysis",
        "next-generation sequencing",
        "single-cell",
        "genome sequencing"
    ]
}

excluded_terms = [
    "review",
    "systematic review",
    "meta-analysis",
    "editorial",
    "commentary"
]

def find_matching_topics(paper):
    title = paper.get("title", [""])[0]

    raw_abstract = paper.get("abstract", "")
    abstract = BeautifulSoup(
        raw_abstract,
        "html.parser"
    ).get_text(" ", strip=True)

    subjects = " ".join(paper.get("subject", []))
    journal = " ".join(paper.get("container-title", []))

    searchable_text = (
        f"{title} {abstract} {subjects} {journal}"
    ).lower()

    matching_topics = []

    for topic, keywords in topic_keywords.items():
        if any(keyword.lower() in searchable_text for keyword in keywords):
            matching_topics.append(topic)

    is_excluded = any(
        term in searchable_text
        for term in excluded_terms
    )

    return matching_topics, is_excluded

url = "https://api.crossref.org/works"

today = date.today().isoformat()
one_week_ago = (date.today() - timedelta(days=7)).isoformat()

params = {
    "query": "machine learning healthcare",
    "filter": f"from-pub-date:{one_week_ago},until-pub-date:{today}",
    "rows": 20, # Increased rows to catch a full week's worth of papers
    "select": "title,author,published,URL,DOI,container-title,abstract,subject",
    "sort": "published",
    "order": "desc"
}

headers = {
    "User-Agent": "research-digest/0.1 (mailto:thamzoe03019@gmail.com)"
}
response = requests.get(
    url, 
    params=params, 
    headers=headers,
    timeout=30
    )
#checking 
#print(response.url)
#print(response.status_code) 
#print(response.text[:500])  # Print the first 500 characters of the response text
response.raise_for_status()

papers = response.json()["message"]["items"]

filtered_papers = []

for paper in papers:
    matching_topics, is_excluded = find_matching_topics(paper)

    if matching_topics and not is_excluded:
        paper["matching_topics"] = matching_topics
        filtered_papers.append(paper)

papers = filtered_papers

print(f"Found {len(papers)} matching primary-research papers.")

html_papers = []

for paper in papers:
    title = paper.get("title", ["No title"])[0]
    doi = paper.get("DOI", "")
    paper_url = paper.get("URL", "#")
    journal = paper.get("container-title", ["No journal"])[0]

    authors = []
    for author in paper.get("author", []):
        name = f"{author.get('given', '')} {author.get('family', '')}".strip()
        if name:
            authors.append(name)

    date_parts = paper.get("published", {}).get("date-parts", [])
    publication_date = (
        "-".join(map(str, date_parts[0]))
        if date_parts else "Unknown date"
    )

    raw_abstract = paper.get("abstract", "")

    if raw_abstract:
        abstract = BeautifulSoup(
            raw_abstract,
            "html.parser"
        ).get_text(" ", strip=True)
    else:
        abstract = "No abstract available from Crossref."

    topic_html = ", ".join(matching_topics)

    html_papers.append(f"""
    <article>
        <h2>{escape(title)}</h2>
        <p><strong>Journal:</strong> {escape(journal)}</p>
        <p><strong>Published:</strong> {escape(publication_date)}</p>
        <p><strong>Authors:</strong> {escape(", ".join(authors))}</p>
        <!-- 2. ADDED: Appended the Topics line into your HTML structure -->
        <p><strong>Topics:</strong> {escape(topic_html)}</p>
        <p>{escape(abstract)}</p>
        <p>
            <a href="{escape(paper_url)}" target="_blank">
                Read the paper
            </a>
            &nbsp; | &nbsp;
            DOI: {escape(doi)}
        </p>
    </article>
    """)

html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">

    <title>🐶 PaperHound</title>

    <link
        rel="icon"
        href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>🐶</text></svg>"
    >

    <style>
        body {{
            max-width: 900px;
            margin: 40px auto;
            padding: 0 20px;
            font-family: Arial, sans-serif;
            line-height: 1.6;
            background: #f5f7fa;
            color: #222;
        }}

        h1 {{
            color: #17365d;
        }}

        article {{
            background: white;
            padding: 24px;
            margin: 24px 0;
            border-radius: 10px;
            box-shadow: 0 2px 8px #00000015;
        }}

        h2 {{
            color: #245b8f;
        }}

        a {{
            color: #1769aa;
        }}
    </style>
</head>
<body>
    <h1>🐶 PaperHound</h1>
    <p>Generated on {today}</p>
    {''.join(html_papers)}
</body>
</html>
"""

digest_path = Path("PaperHound.html")
digest_path.write_text(html_content, encoding="utf-8")

webbrowser.open(digest_path.resolve().as_uri())

print(f"Created {digest_path}")
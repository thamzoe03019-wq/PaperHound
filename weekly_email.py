from datetime import date, timedelta
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from html import escape
import smtplib
from bs4 import BeautifulSoup
import requests

# --- CONFIGURATION ---
SENDER_EMAIL = "your_email@gmail.com"
RECEIVER_EMAIL = "receiver@gmail.com"
APP_PASSWORD = "xxxx xxxx xxxx xxxx"  # Replace with your 16-character Gmail App Password

topic_keywords = {
    "Biochemistry": [
        "biochemistry",
        "protein",
        "enzyme",
        "metabolism",
        "metabolomics",
        "molecular interaction",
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
        "transcriptome",
    ],
    "Biomedical Technologies": [
        "biomedical technology",
        "medical device",
        "biosensor",
        "biomedical imaging",
        "diagnostic technology",
        "artificial intelligence healthcare",
        "machine learning healthcare",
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
        "immunotherapy",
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
        "antibody",
    ],
    "Genomics and Bioinformatics": [
        "genomics",
        "bioinformatics",
        "computational biology",
        "sequence analysis",
        "next-generation sequencing",
        "single-cell",
        "genome sequencing",
    ],
}

excluded_terms = [
    "review",
    "systematic review",
    "meta-analysis",
    "editorial",
    "commentary",
]


def find_matching_topics(paper):
    title = paper.get("title", [""])[0]
    raw_abstract = paper.get("abstract", "")
    abstract = BeautifulSoup(raw_abstract, "html.parser").get_text(
        " ", strip=True
    )
    subjects = " ".join(paper.get("subject", []))
    journal = " ".join(paper.get("container-title", []))

    searchable_text = f"{title} {abstract} {subjects} {journal}".lower()
    matching_topics = []

    for topic, keywords in topic_keywords.items():
        if any(keyword.lower() in searchable_text for keyword in keywords):
            matching_topics.append(topic)

    is_excluded = any(term in searchable_text for term in excluded_terms)
    return matching_topics, is_excluded


def fetch_and_email_digest():
    url = "https://api.crossref.org/works"
    today = date.today().isoformat()
    one_week_ago = (date.today() - timedelta(days=7)).isoformat()

    params = {
        "query": "machine learning healthcare",
        "filter": f"from-pub-date:{one_week_ago},until-pub-date:{today}",
        "rows": 20,
        "select": "title,author,published,URL,DOI,container-title,abstract,subject",
        "sort": "published",
        "order": "desc",
    }

    headers = {
        "User-Agent": "research-digest/0.1 (mailto:thamzoe03019@gmail.com)"
    }

    print("🐶 Sniffing out this week's papers...")
    response = requests.get(url, params=params, headers=headers, timeout=30)
    response.raise_for_status()

    papers = response.json()["message"]["items"]
    html_papers = []

    for paper in papers:
        matching_topics, is_excluded = find_matching_topics(paper)
        if matching_topics and not is_excluded:
            title = paper.get("title", ["No title"])[0]
            doi = paper.get("DOI", "")
            paper_url = paper.get("URL", "#")
            journal = paper.get("container-title", ["No journal"])[0]

            authors = [
                f"{a.get('given', '')} {a.get('family', '')}".strip()
                for a in paper.get("author", [])
                if f"{a.get('given', '')} {a.get('family', '')}".strip()
            ]
            date_parts = paper.get("published", {}).get("date-parts", [])
            publication_date = (
                "-".join(map(str, date_parts[0]))
                if date_parts
                else "Unknown date"
            )

            raw_abstract = paper.get("abstract", "")
            abstract = (
                BeautifulSoup(raw_abstract, "html.parser").get_text(
                    " ", strip=True
                )
                if raw_abstract
                else "No abstract available."
            )

            topics_html = ", ".join(matching_topics)
            print(f"Match Found: {title} | Topics: {topics_html}")

            html_papers.append(f"""
            <article style="background: white; padding: 24px; margin: 24px 0; border-radius: 10px; box-shadow: 0 2px 8px #00000015;">
                <h2 style="color: #245b8f; margin-top: 0;">{escape(title)}</h2>
                <p><strong>Journal:</strong> {escape(journal)}</p>
                <p><strong>Published:</strong> {escape(publication_date)}</p>
                <p><strong>Authors:</strong> {escape(", ".join(authors))}</p>
                <p><strong>Topics:</strong> <span style="background: #e2e8f0; color: #475569; padding: 2px 8px; border-radius: 4px; font-size: 0.9em;">{escape(topics_html)}</span></p>
                <p style="color: #334155;">{escape(abstract)}</p>
                <p><a href="{escape(paper_url)}" target="_blank" style="color: #1769aa; text-decoration: none; font-weight: bold;">Read the paper</a> | DOI: {escape(doi)}</p>
            </article>
            """)

    if not html_papers:
        print("No matching primary research papers found this week.")
        return

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head><meta charset="UTF-8"></head>
    <body style="max-width: 900px; margin: 40px auto; padding: 0 20px; font-family: Arial, sans-serif; line-height: 1.6; background: #f5f7fa; color: #222;">
        <h1 style="color: #17365d;">🐶 PaperHound Weekly Digest</h1>
        <p style="color: #64748b;">Generated for the week: {one_week_ago} to {today}</p>
        {''.join(html_papers)}
    </body>
    </html>
    """

    # Email Sending Configuration
    message = MIMEMultipart("alternative")
    message["Subject"] = (
        f"🐶 PaperHound Weekly Digest ({one_week_ago} to {today})"
    )
    message["From"] = SENDER_EMAIL
    message["To"] = RECEIVER_EMAIL
    message.attach(MIMEText(html_content, "html"))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(SENDER_EMAIL, APP_PASSWORD)
            server.sendmail(SENDER_EMAIL, RECEIVER_EMAIL, message.as_string())
        print("✉️ Weekly digest email sent successfully!")
    except Exception as e:
        print(f"❌ Failed to send email: {e}")


if __name__ == "__main__":
    fetch_and_email_digest()

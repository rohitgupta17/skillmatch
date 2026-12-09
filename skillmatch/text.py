"""Shared tokenization, query expansion and basic skill extraction."""
import re

STOP_WORDS = set("a an the and or to for of in on with is are i me my looking want work job jobs position positions role roles".split())
# Preserve common programming language names such as C++, C#, and .NET.
TOKEN_PATTERN = re.compile(r"\.net\b|[a-z0-9]+(?:\+\+|#)?")

# Small, editable vocabulary.
RELATED = {
    "ml": ["machine learning"], "ai": ["artificial intelligence", "machine learning"],
    "machine learning": ["ml"], "artificial intelligence": ["ai"],
    "swe": ["software engineer", "software developer"],
    "software engineer": ["software developer"],
    "software developer": ["software engineer"],
    "backend": ["back end", "api"], "frontend": ["front end"],
    "nlp": ["natural language processing", "spacy", "nltk", "bert"],
    "natural language processing": ["nlp"],
    "data visualization": ["tableau", "power bi"],
    "entry level": ["junior", "associate", "graduate"],
    "junior": ["entry level", "associate"],
    "internship": ["intern"], "intern": ["internship"],
    # v2 additions. Expansions are bag-of-words, so a multi-word expansion is split into
    # separate words (e.g., "amazon web services" added "web" and "services" and drifted
    # toward web developers). New entries therefore only add distinctive single terms
    # such as tool names and abbreviations.
    "llm": ["llms", "langchain", "genai", "gpt", "openai"],
    "llms": ["llm", "langchain", "genai", "gpt", "openai"],
    "generative ai": ["genai", "llm", "llms"],
    "ai agents": ["agentic", "langchain", "llm", "llms"], "agentic": ["langchain", "llm", "llms"],
    "react": ["reactjs"], "node.js": ["nodejs"], "javascript": ["js"],
    "full stack": ["fullstack", "mern"],
    "devops": ["sre", "terraform", "ansible", "jenkins"],
    "ci/cd": ["cicd", "jenkins", "gitlab"],
    "kubernetes": ["k8s", "eks", "aks", "openshift"],
    "cybersecurity": ["infosec", "siem", "soc"],
    "incident response": ["siem", "splunk", "edr"],
    "help desk": ["helpdesk"], "technical support": ["helpdesk"],
    "qa": ["sdet"], "test automation": ["sdet", "cypress", "playwright"],
    "selenium": ["sdet", "cypress", "playwright"],
    "data engineer": ["etl", "databricks", "airflow"], "etl": ["elt", "databricks", "airflow"],
    "embedded systems": ["firmware", "rtos", "microcontroller"],
    "firmware": ["rtos", "microcontroller", "embedded"],
    "network engineer": ["ccna", "ccnp"], "cisco": ["ccna", "ccnp"],
    "routing and switching": ["bgp", "ospf", "ccna"],
    "mechanical engineer": ["cad", "fea"], "solidworks": ["cad", "creo"],
    "registered nurse": ["rn", "bsn"], "icu": ["cvicu", "micu", "sicu", "ccu"],
    "staff accountant": ["reconciliations", "gaap"],
    "month-end close": ["reconciliations", "gaap"], "quickbooks": ["netsuite", "xero"],
    "digital marketing": ["seo", "sem", "ppc"], "social media": ["instagram", "tiktok"],
    "sales representative": ["sdr", "bdr"],
}

SKILLS = ["python", "java", "javascript", "typescript", "c++", "c#", ".net", "sql", "r", "react", "html", "css", "node.js", "spring boot", "aws", "azure", "gcp", "docker", "kubernetes", "linux", "git", "spark", "pandas", "tableau", "power bi", "excel", "machine learning", "deep learning", "natural language processing", "tensorflow", "pytorch", "statistics", "data visualization", "networking", "embedded systems", "verilog", "testing", "rest api",
          # v2 additions: tools and credentials for roles the original list did not cover.
          "llm", "langchain", "terraform", "jenkins", "ansible", "selenium", "cypress", "splunk", "siem",
          "etl", "airflow", "databricks", "firmware", "rtos", "cisco", "ccna", "solidworks", "autocad",
          "quickbooks", "netsuite", "gaap", "salesforce", "seo"]

# Equivalent names share one skill identity for both queries and postings.
SKILL_ALIASES = {
    "ml": "machine learning",
    "nlp": "natural language processing",
    "amazon web services": "aws",
    "llms": "llm", "large language model": "llm", "large language models": "llm",
    "k8s": "kubernetes", "reactjs": "react", "react.js": "react", "nodejs": "node.js",
}

# Seniority words. "staff" is left out on purpose: "Staff Accountant" is an entry-level
# title even though "Staff Engineer" is senior. Senior words are checked first so
# titles such as "Senior Associate" count as senior.
SENIOR_WORDS = ["senior", "sr", "lead", "principal", "manager", "director", "head of", "chief", "vp", "vice president"]
JUNIOR_WORDS = ["entry level", "entry-level", "junior", "jr", "new grad", "graduate", "intern", "internship"]


def tokenize(text):
    return [token for token in TOKEN_PATTERN.findall(text.lower()) if token not in STOP_WORDS]


def contains_phrase(text, phrase):
    # Word boundaries avoid matching Java inside JavaScript or R inside words.
    return re.search(r"(?<![\w+#])" + re.escape(phrase.lower()) + r"(?![\w+#])", text.lower()) is not None


def expand_query(query):
    original = set(tokenize(query))
    extra = set()
    for phrase, related in RELATED.items():
        if contains_phrase(query, phrase):
            for term in related:
                extra.update(tokenize(term))
    return sorted(extra - original)


def extract_skills(text):
    """Return canonical skills, counting an alias and its full name only once."""
    skills = {skill for skill in SKILLS if contains_phrase(text, skill)}
    skills.update(canonical for alias, canonical in SKILL_ALIASES.items()
                  if contains_phrase(text, alias))
    return skills


def seniority(text):
    """Return "senior", "junior", or None based on seniority words in the text."""
    if any(contains_phrase(text, word) for word in SENIOR_WORDS):
        return "senior"
    if any(contains_phrase(text, word) for word in JUNIOR_WORDS):
        return "junior"
    return None

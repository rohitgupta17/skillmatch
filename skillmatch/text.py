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
    "aws": ["amazon web services"],
    "nlp": ["natural language processing"],
    "natural language processing": ["nlp"],
    "data visualization": ["tableau", "power bi"],
    "entry level": ["junior", "associate", "graduate"],
    "junior": ["entry level", "associate"],
    "internship": ["intern"], "intern": ["internship"],
}

SKILLS = ["python", "java", "javascript", "typescript", "c++", "c#", ".net", "sql", "r", "react", "html", "css", "node.js", "spring boot", "aws", "azure", "gcp", "docker", "kubernetes", "linux", "git", "spark", "pandas", "tableau", "power bi", "excel", "machine learning", "deep learning", "natural language processing", "tensorflow", "pytorch", "statistics", "data visualization", "networking", "embedded systems", "verilog", "testing", "rest api"]

# Equivalent names share one skill identity for both queries and postings.
SKILL_ALIASES = {
    "ml": "machine learning",
    "nlp": "natural language processing",
    "amazon web services": "aws",
}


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

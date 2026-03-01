import re

class TextCleaner:
    def __init__(self):
        self.spacing_pattern = re.compile(r'(?<=\b[a-zA-Z])\s+(?=[a-zA-Z]\b)')
        self.special_chars = re.compile(r'[^a-z0-9+\.#\s]')
        self.extra_whitespace = re.compile(r'\s+')

    def clean(self, text: str) -> str:
        if not text:
            return ""
        
        text = text.lower()
        text = self.spacing_pattern.sub('', text)
        
        standardization = {
            "postgre sql": "postgresql",
            "my sql": "mysql",
            "dot net": ".net",
            "node.js": "nodejs",
            "react.js": "react"
        }
        for old, new in standardization.items():
            text = text.replace(old, new)
        text = self.special_chars.sub(' ', text)
        text = self.extra_whitespace.sub(' ', text).strip()
        
        return text
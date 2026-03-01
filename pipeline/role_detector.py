import json
import re
from pathlib import Path

class RoleDetector:
    def __init__(self, skills_path: Path):
        with open(skills_path, encoding="utf-8") as f:
            config = json.load(f)
        self.role_keywords = config.get("role_keywords", {})
        self.role_aliases = config.get("role_aliases", {})

    def detect(self, jd_text: str) -> str:
        text = jd_text.lower()
        text = re.sub(r'\s+', ' ', text)
        
        scores = {role: 0 for role in self.role_keywords.keys()}

        header_text = text[:200]
        for role in scores.keys():
            spaced_role = role.replace("engineer", " engineer").replace("developer", " developer")
            if spaced_role in header_text or role in header_text:
                scores[role] += 5  

        for role, keywords in self.role_keywords.items():
            for kw in keywords:
                pattern = rf'(?:^|\W){re.escape(kw.lower())}(?:$|\W)'
                matches = re.findall(pattern, text)
                if matches:
                    scores[role] += min(len(matches), 3) 

        if not scores or max(scores.values()) == 0:
            return "UNKNOWN"

        best_role = max(scores, key=scores.get)
        
        if scores[best_role] < 2:
            return None
            
        return best_role
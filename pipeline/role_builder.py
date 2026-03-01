import json
import re
from pathlib import Path

class RoleBuilder:
    def __init__(self, skills_path: Path, learned_path: Path):
        self.skills_path = skills_path
        self.learned_path = learned_path
        self.junk_phrases = {
            "equal opportunity", "years experience", "excellent communication",
            "team player", "hidden opportunities", "competitive salary",
            "daily basis", "ideal candidate", "creative mind", "ask questions",
            "working", "relocate", "commute", "looking", "flexible", "benefits"
        }

    def _get_existing_skill_pool(self, config):
        """Extracts every known skill from existing roles to use as a 'known skill' dictionary."""
        pool = set()
        for role_data in config.get("skills_dictionary", {}).values():
            for tier in ["core", "preferred", "tools"]:
                pool.update([s.lower() for s in role_data.get(tier, [])])
        return pool

    def _smart_extract(self, text, known_skills):
        """
        Extracts phrases, prioritizing matches with known skills 
        and filtering out non-technical noise.
        """
        text = text.lower()
        pattern = r'\b[a-z0-9+#.]+\b'
        words = re.findall(pattern, text)
        
        candidates = [w for w in words if w not in self.junk_phrases and len(w) > 1]
        
        discovered_known = [w for w in candidates if w in known_skills]
        potential_new = [w for w in candidates if w not in known_skills]
        return list(dict.fromkeys(discovered_known + potential_new))

    def build_new_role(self, role_name, jd_text):
        with open(self.skills_path, "r", encoding="utf-8") as f:
            config = json.load(f)

        known_skills = self._get_existing_skill_pool(config)
        all_candidates = self._smart_extract(jd_text, known_skills)
        new_definition = {
            "core": all_candidates[:8],
            "preferred": all_candidates[8:12],
            "tools": all_candidates[12:20]
        }

        config.setdefault("skills_dictionary", {})[role_name] = new_definition
        config.setdefault("role_keywords", {})[role_name] = all_candidates[:6]

        with open(self.skills_path, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2)

        self._save_to_learned(role_name, new_definition)
        return new_definition

    def _save_to_learned(self, role_name, data):
        learned = {}
        if self.learned_path.exists():
            with open(self.learned_path, "r", encoding="utf-8") as f:
                try:
                    learned = json.load(f)
                except:
                    learned = {}
        
        learned[role_name] = data
        with open(self.learned_path, "w", encoding="utf-8") as f:
            json.dump(learned, f, indent=4)
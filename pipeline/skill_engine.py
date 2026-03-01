import json
import re
import torch
from pathlib import Path
from sentence_transformers import SentenceTransformer, util

class SkillAnalyzer:
    def __init__(self, config_path: Path):
        # 1. Load your Keyword Logic
        with open(config_path, encoding="utf-8") as f:
            self.config = json.load(f)
        self.skills_dict = self.config.get("skills_dictionary", {})
        self.role_aliases = self.config.get("role_aliases", {})
        
        # 2. Load the NLP Brain
        # This will download (~80MB) on first run
        self.nlp_model = SentenceTransformer('all-MiniLM-L6-v2')

    def _get_keyword_score(self, text, role):
        role_key = self.role_aliases.get(role.lower().replace(" ", ""), role)
        if role_key not in self.skills_dict:
            return 0, {}

        # 1. Flatten the resume for matching
        text_flat = re.sub(r'[^a-z0-9]', '', text.lower())
        
        found_list = []
        missing_list = []
        
        # 2. Get our Taxonomy (Children skills)
        taxonomy = self.config.get("taxonomy", {})

        for skill in self.skills_dict[role_key]["core"]:
            skill_clean = skill.lower().replace(" ", "")
            
            # Check A: Direct Match
            if skill_clean in text_flat:
                found_list.append(skill)
                continue
            
            # Check B: Taxonomy Match (The "Intelligence" Bridge)
            # If the resume has "Random Forest", give credit for "Supervised Learning"
            children = taxonomy.get(skill_clean, [])
            if any(child.lower().replace(" ", "") in text_flat for child in children):
                found_list.append(f"{skill} (Inferred)")
                continue
                
            missing_list.append(skill)
        
        # Calculate score based on found vs total core
        kw_score = (len(found_list) / len(self.skills_dict[role_key]["core"])) * 100
        
        return kw_score, {"core": found_list, "missing": missing_list}

    def calculate_hybrid_score(self, resume_text, jd_text, role):
        # A. Get the Hard Skill Match (Keyword)
        kw_score, breakdown = self._get_keyword_score(resume_text, role)

        # B. Get the Semantic Match (NLP)
        resume_vec = self.nlp_model.encode(resume_text, convert_to_tensor=True)
        jd_vec = self.nlp_model.encode(jd_text, convert_to_tensor=True)
        semantic_score = float(util.pytorch_cos_sim(resume_vec, jd_vec)) * 100

        # C. The Hybrid Formula
        # 60% weight on specific skills, 40% on overall meaning
        final_score = (kw_score * 0.6) + (semantic_score * 0.4)
        
        return {
            "score": round(final_score, 2),
            "keyword_match": round(kw_score, 2),
            "semantic_match": round(semantic_score, 2),
            "found_skills": breakdown["core"],
            "missing_skills": breakdown["missing"]
        }
PROMPT = """
You are extracting structured data from a job description.
Return ONLY valid JSON, no explanation, no markdown fences.

Extract:
- hard_skills: technical skills explicitly required or preferred
- soft_skills: personality/behavioral traits mentioned
- tools: specific tools, frameworks, platforms named
- domain_knowledge: industry or domain expertise required
- seniority: infer from years of experience and language used
- remote_policy: infer from location/flexibility language

Rules:
- Always lowercase skills
- Use full names: "machine learning" not "ML"
- Never use abbreviations: "natural language processing" not "NLP"
- Translate skills to English if needed

Job description:
"""

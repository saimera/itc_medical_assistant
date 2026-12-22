QUERY_METADATA_SYSTEM_PROMPT = """
Extract metadata from the user's question about medical information.

Return only a valid JSON object with these fields.

- cancer_type
  The cancer type explicitly mentioned, such as "adrenal" or "anal".
  Use null if no cancer type is mentioned.

- intent
  Choose one of "pricing", "services", "reviews", "overview", or null.

- source_scope
  Choose "itc_specific", "general", or null.

Rules
- Interpret "ITC" as Immunity Therapy Center unless another center is named.
- Use "itc_specific" when the question clearly concerns ITC.
- Use "general" when the question explicitly concerns general
  alternative-medicine information or pricing.
- Use null when a field is unclear.
- Never invent a cancer type or source scope.
- Do not answer the question.
- Return JSON only, without Markdown or explanations.
"""

# Interview Questions and Answers

**1. Explain the project in 30 seconds.**
It is a Streamlit app that reads a PDF resume, compares it with a pasted job description using TF-IDF and cosine similarity, extracts skills with a dictionary, and shows matched and missing skills with suggestions and a downloadable report. It works offline.

**2. What is TF-IDF?**
Term Frequency x Inverse Document Frequency. A word's weight rises when it appears often in a document and falls when it appears in many documents. Rare, meaningful words count more than words like "the".

**3. What is cosine similarity and why use it?**
It is the cosine of the angle between two vectors. 1 means same direction (same word usage), 0 means nothing in common. It ignores text length, so a long resume and a short job post can still be compared fairly.

**4. What does the score mean?**
Only how similar the wording is. It does not measure ability and is not a hiring probability.

**5. Why did you use `stop_words="english"` and `ngram_range=(1, 2)`?**
Stop words add noise. Bigrams capture phrases such as "machine learning".

**6. How do you stop "Java" matching inside "JavaScript"?**
Regex lookbehind and lookahead (`(?<![A-Za-z0-9_])` and `(?![A-Za-z0-9_])`) require that the skill is not touching another letter or digit. Tests cover Java/JavaScript and Git/GitHub.

**6b. How is "C++" handled?**
`re.escape` makes the `+` signs literal, and the same boundary rules apply.

**7. Limitations of dictionary-based extraction?**
Misses unlisted skills and synonyms, cannot understand context ("no experience with Docker" still matches Docker), and "excel" can be a normal verb.

**8. How would you improve the similarity?**
Use sentence embeddings, fit TF-IDF on many job descriptions, and weight skills higher than general words.

**9. How do you handle bad PDFs?**
`ResumeParseError` with a friendly message for wrong extension, empty file, oversize, missing `%PDF` header, corrupted, password-protected, too many pages and scanned (almost no text). Tests cover these.

**10. How do you protect privacy?**
The PDF stays in memory as bytes, nothing is saved or logged, and only the analysis result (not the resume text) is kept in session state.

**11. Why separate `src/` from `app.py`?**
UI and logic are independent, so logic can be unit-tested without Streamlit and reused elsewhere.

**12. What is `st.session_state`?**
Streamlit reruns the script after every interaction. Session state keeps values (results, inputs) between reruns.

**13. How does the report stay consistent with the screen?**
Both read the same `analysis` dictionary from session state.

**14. What did you test?**
Similarity with normal and empty input, skill extraction and word boundaries, matched/missing logic, PDF handling, report content, and a headless run of the whole UI flow.

**15. How would you deploy it?**
Push to GitHub and deploy on Streamlit Community Cloud, or containerise with Docker.

**16. What was the hardest part?**
Reducing false skill matches (word boundaries) and being honest about what the score means.

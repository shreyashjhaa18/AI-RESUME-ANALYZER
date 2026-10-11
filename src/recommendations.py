"""Rule-based improvement suggestions.

Every suggestion comes from simple "if" rules on the real analysis result.
Nothing here writes or invents resume content, and nothing promises a result.
"""

import re

# skill -> (what to learn, a small project idea)
SKILL_ADVICE = {
    "Python": ("Practise core Python: functions, lists, dictionaries, file handling.",
               "Build a command-line expense tracker that saves data to a CSV file."),
    "C++": ("Revise C++ basics, classes and the STL containers.",
            "Solve 20 problems on a coding platform using C++ and keep the code in a GitHub repo."),
    "Java": ("Revise Java syntax, collections and exception handling.",
             "Build a small library-management console app using classes and interfaces."),
    "JavaScript": ("Learn JavaScript fundamentals: variables, functions, DOM events.",
                   "Make an interactive to-do list web page with HTML, CSS and JavaScript."),
    "SQL": ("Practise joins, GROUP BY and subqueries on a sample database.",
            "Design a small student database and write 10 useful queries on it."),
    "pandas": ("Learn pandas: DataFrames, filtering, groupby and merging.",
               "Clean and analyse a public CSV dataset and write up your findings."),
    "NumPy": ("Learn NumPy arrays, indexing and vectorised operations.",
              "Re-implement linear regression using only NumPy."),
    "scikit-learn": ("Learn the scikit-learn workflow: split data, fit, predict, evaluate.",
                     "Train and compare two classifiers on a public dataset such as Iris or Titanic."),
    "Machine Learning": ("Study supervised learning, overfitting and evaluation metrics.",
                         "Build an end-to-end prediction project with a short report on the results."),
    "Deep Learning": ("Learn neural network basics: layers, activation functions, backpropagation.",
                      "Train a small image classifier on the MNIST dataset."),
    "NLP": ("Learn text preprocessing, TF-IDF and basic text classification.",
            "Build a spam or sentiment classifier on a public text dataset."),
    "TensorFlow": ("Work through the beginner tutorials in the TensorFlow documentation.",
                   "Recreate a small neural network project using Keras."),
    "PyTorch": ("Work through the beginner tutorials in the PyTorch documentation.",
                "Train a small neural network on a public dataset with PyTorch."),
    "Data Analysis": ("Practise exploring data: summaries, grouping, spotting outliers.",
                      "Pick a public dataset and publish a short exploratory analysis notebook."),
    "Statistics": ("Revise descriptive statistics, probability and hypothesis testing.",
                   "Analyse a dataset and explain mean, spread and one hypothesis test in plain words."),
    "Data Visualization": ("Practise choosing the right chart for each question.",
                           "Build a dashboard of 4 charts about a topic you care about."),
    "Excel": ("Learn pivot tables, lookup functions and basic charts.",
              "Build a monthly budget workbook with a pivot table and a summary chart."),
    "Power BI": ("Learn to load data, build relationships and create report pages.",
                 "Create a one-page sales dashboard from a public dataset."),
    "Tableau": ("Learn to connect data and build charts and dashboards.",
                "Publish a small dashboard on Tableau Public using an open dataset."),
    "Git": ("Learn commits, branches, merges and resolving conflicts.",
            "Keep every project in a Git repository with clear commit messages."),
    "GitHub": ("Learn to push code, write a good README and open pull requests.",
               "Upload your best project to GitHub with a clear README and screenshots."),
    "Flask": ("Learn Flask routes, templates and request handling.",
              "Build a small notes app with Flask and SQLite."),
    "Django": ("Follow the official Django tutorial to learn models, views and templates.",
               "Build a simple blog with user login."),
    "FastAPI": ("Learn FastAPI path operations and request validation.",
                "Wrap a trained model in a small prediction API."),
    "Streamlit": ("Learn Streamlit widgets, layouts and session state.",
                  "Turn one of your analysis notebooks into an interactive Streamlit app."),
    "REST APIs": ("Learn HTTP methods, status codes and JSON.",
                  "Build a small API with Flask or FastAPI that supports create, read, update and delete."),
    "HTML": ("Learn semantic HTML: headings, forms, tables.",
             "Build a simple personal portfolio page."),
    "CSS": ("Learn the box model, Flexbox and Grid.",
            "Style a portfolio page so that it works on both mobile and desktop."),
    "Docker": ("Learn images, containers and writing a simple Dockerfile.",
               "Containerise one of your Python apps and document the run command."),
    "Linux": ("Practise everyday shell commands: navigation, permissions, grep.",
              "Set up a small script that organises files in a folder automatically."),
    "DBMS": ("Revise normalisation, keys, transactions and ACID properties.",
             "Design an ER diagram and schema for a small system and implement it."),
    "OOP": ("Revise classes, inheritance, polymorphism and encapsulation.",
            "Model a small system (such as a library or bank) using classes."),
    "Data Structures and Algorithms": ("Practise arrays, hash maps, trees, sorting and searching regularly.",
                                       "Solve one problem a day on a coding platform and note the patterns you learn."),
    "Operating Systems": ("Revise processes, threads, scheduling and memory management.",
                          "Write a small simulation of a CPU scheduling algorithm."),
}

DEFAULT_ADVICE = (
    "Follow a beginner tutorial or the official documentation for {skill}.",
    "Build one small project using {skill} and publish it on GitHub.",
)

MAX_SKILL_TIPS = 5
MAX_PROJECT_TIPS = 3
SHORT_RESUME_WORDS = 150
LONG_RESUME_WORDS = 1200


def _advice_for(skill):
    learn, project = SKILL_ADVICE.get(skill, DEFAULT_ADVICE)
    return learn.format(skill=skill), project.format(skill=skill)


def _has_heading(resume_text, words):
    """True if any of the words appears in the resume as a whole word."""
    return any(re.search(rf"\b{word}\b", resume_text, re.IGNORECASE) for word in words)


def generate_recommendations(similarity_score, comparison, resume_text, job_text):
    """Return a list of {"category": ..., "text": ...} suggestions."""
    recommendations = []

    def add(category, text):
        recommendations.append({"category": category, "text": text})

    matched = comparison["matched"]
    missing = comparison["missing"]
    required = comparison["required_count"]

    # 1. Overall picture
    if required == 0:
        add("Overall", "No skills from the built-in dictionary were found in this job description, "
                       "so the skill gap could not be measured. Check that the text names specific "
                       "tools and technologies.")
    elif not missing:
        add("Overall", f"Your resume mentions all {required} dictionary skills found in this job description. "
                       "Focus on showing how you used them, with project details and results.")
    else:
        add("Overall", f"Your resume mentions {len(matched)} of the {required} skills detected in this job "
                       f"description ({comparison['coverage_percent']}%). The sections below list what to work on.")

    if similarity_score < 25:
        add("Overall", "The wording of your resume overlaps little with this job description. "
                       "Where it is truthful, describe your real work using the same terms the job uses.")

    # 2. Skills to learn (only skills that are really missing)
    for skill in missing[:MAX_SKILL_TIPS]:
        learn, _ = _advice_for(skill)
        add("Skills to learn", f"{skill}: {learn} Add it to your resume only after you have real experience with it.")
    if len(missing) > MAX_SKILL_TIPS:
        extra = ", ".join(missing[MAX_SKILL_TIPS:])
        add("Skills to learn", f"More missing skills to consider later: {extra}.")

    # 3. Project ideas
    for skill in missing[:MAX_PROJECT_TIPS]:
        _, project = _advice_for(skill)
        add("Project ideas", f"To practise {skill}: {project}")

    # 4. Resume sections and style checks, based on the real resume text
    if not _has_heading(resume_text, ["skills", "technical skills"]):
        add("Resume review", "No 'Skills' heading was found. A clear skills section helps readers "
                             "and automated screeners find your tools quickly.")
    if not _has_heading(resume_text, ["projects", "project"]):
        add("Resume review", "No 'Projects' heading was found. If you have academic or personal projects, "
                             "give them their own section.")
    if not _has_heading(resume_text, ["education"]):
        add("Resume review", "No 'Education' heading was found. Check that your degree and year are easy to see.")
    if not _has_heading(resume_text, ["experience", "internship", "internships"]):
        add("Resume review", "No 'Experience' or 'Internship' heading was found. If you have none yet, "
                             "projects and certifications can fill that space.")

    word_count = len(resume_text.split())
    if word_count < SHORT_RESUME_WORDS:
        add("Resume review", f"Your resume has only about {word_count} words. Check that the PDF text was "
                             "read completely and that each project is described.")
    elif word_count > LONG_RESUME_WORDS:
        add("Resume review", f"Your resume has about {word_count} words. Freshers are usually advised to keep it to one page.")

    if not re.search(r"\d", resume_text):
        add("Resume review", "No numbers were found. Where accurate, quantify your work (dataset size, "
                             "accuracy, number of users).")

    return recommendations

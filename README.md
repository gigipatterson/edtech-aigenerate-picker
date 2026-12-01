# Sift

A small Python app that helps an educational technology platform choose which Claude model to use for writing student explanations.

A course project for MIST 4600 (Computer Programming in Business) at UGA's Terry College of Business, Fall 2026.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/gigipatterson/steam-front-page-picker/blob/main/edtech_aigenerate_picker.ipynb)

## Problem

An educational technology platform, such as Khan Academy, Duolingo or Quizlet, uses AI to write short explanations of concepts for its video lessons, interactive courses and test prep. It has to choose one Claude model for this. The explanation has to be clear for students, factually correct and the right length, and the model has to be affordable at scale. Anthropic offers several Claude models at very different prices, and nothing on their pricing page says which one writes the best explanations for students.

My app, Sift, helps an educational technology platform decide which Claude model to use for student explanations by having an LLM judge rate passages from five Claude models for clarity and accuracy, then comparing their quality, length control and price.

## What it does

The app answers five sub-questions with the data, then puts the answers together into a recommendation.

| # | Sub-question | How the app answers it |
|---|---|---|
| 1 | **Length:** which model comes closest to the requested word count? | `check_length` compares each passage's word count with its target and calculates each model's average % off and the % of passages within 10% of the target (pandas) |
| 2 | **Clarity:** how clear is each model's explanation for a 10th-grade student? | Sends each passage to Gemini, which rates its clarity from 1 to 5 (new column: `clarity_score`). `rate_clarity` calculates the % of each model's passages rated 4 or 5 (pandas) |
| 3 | **Accuracy:** how many wrong or misleading claims does each model make? | Gemini lists any false or misleading claims in each passage (new column: `wrong_claims`). `count_errors` calculates the % of each model's passages with none (pandas) |
| 4 | **Subjects:** does the best model change depending on the subject? | `compare_subjects` combines length, clarity and accuracy into one quality score (0–100) and compares every model across subjects, listing the models tied for the top score in each (pandas) |
| 5 | **Value:** which model gives the best quality for the price? | `pick_best_value` creates a `ModelPick` object for each model, holding its quality score and price, and calculates quality per dollar and estimated cost at scale |

**Together:** the model with the highest overall quality, compared with every alternative on quality and price, as a recommendation for the platform.

Gemini, a model from a different company, is the judge, to avoid Claude grading Claude. To check that it can catch mistakes, I gave it a test passage with two planted errors, and it caught both.

## How to run it

1. Click **Open in Colab** above, or open `Name_That_LLM_Final_v3.ipynb` from this repository in Google Colab.
2. Choose **Runtime → Run all**. The whole notebook takes less than a minute.

The data loads directly from this repository, so there's nothing to download or put in Google Drive. Gemini's scores for the 250 sampled passages are already saved in `judged_sample.csv`, so **no API key is needed** to reproduce the results.

**Optional, to run the live Gemini check:** get a free Gemini API key at aistudio.google.com. In Colab, click the key icon on the left (Secrets), add a secret named `GOOGLE_API_KEY` with your key as its value, and turn on Notebook access. The notebook then runs the planted-error test with Gemini. To re-judge all 250 passages (about 20 minutes on Gemini's free tier), delete `judged_sample.csv` from the repository first.

Never type your Gemini key into the notebook: this repository is public.

## Example output

**Sub-question 1:** Fable 5 was the most precise, with all 50 of its passages within 10% of the target length. Opus 4.6 managed only 35 of 50 (70%):

```
                 avg_pct_off  pct_within_10
model                                      
claude-fable-5         1.424          100.0
claude-opus-4-8        2.701           98.0
claude-opus-5          3.459           98.0
claude-sonnet-5        7.424           74.0
claude-opus-4-6        7.748           70.0
```

**Sub-question 2:** all five models wrote clear explanations (92–100% rated 4 or 5). Opus 4.8 was rated clear on all 50 of its passages:

```
model
claude-sonnet-5     92.0
claude-fable-5      94.0
claude-opus-5       94.0
claude-opus-4-6     96.0
claude-opus-4-8    100.0
```

**Sub-question 3:** only 4 of 250 passages (1.6%) had a claim flagged as wrong, and 3 of them came from Sonnet 5:

```
model
claude-sonnet-5     94.0
claude-opus-5       98.0
claude-opus-4-6    100.0
claude-fable-5     100.0
claude-opus-4-8    100.0
```

**Sub-question 4:** the best model doesn't change much by subject. Fable 5, Opus 4.8 and Opus 5 each scored highest or tied for highest in 7 of 10 subjects; Sonnet 5 and Opus 4.6 did so in only 3. The biggest gaps were in technical subjects: in computer science, Sonnet 5 scored 78 against 100 for the top three models.

**Sub-question 5:** Opus 4.8 had the highest quality at half the price of Fable 5:

```
                 quality  price  quality_per_dollar
model                                              
claude-opus-4-8     99.3     25                3.97
claude-fable-5      98.0     50                1.96
claude-opus-5       96.7     25                3.87
claude-opus-4-6     88.7     25                3.55
claude-sonnet-5     86.7     10                8.67
```

(Price is US$ per million output tokens.)

**Recommendation for the platform:** use **Claude Opus 4.8**. It had the highest overall quality (99.3/100): it was rated clear on every passage, had no flagged errors, and hit the target length 98% of the time, at half the price of Fable 5. Sonnet 5 is the cheapest, but it scored 12.6 points lower, with more length misses and more flagged errors, so use it only for low-stakes content.

## Data

`name_that_llm_responses.csv`: the [Name That LLM: Extra API Passages](https://www.kaggle.com/datasets/seyitkaangunes/ntl-extra-api-passages/data) dataset by Seyit Kaan Gunes on Kaggle (updated October 2026), shared under the CC BY 4.0 license. The author sent 1,000 prompts to five Claude models (Fable 5, Opus 5, Opus 4.8, Opus 4.6 and Sonnet 5) and kept the 4,998 responses. One row is one paragraph written by one model. The file was renamed for this repository.

`judged_sample.csv`: the 250 passages Sift analyzes (50 prompts, each answered by all five models), with Gemini's `clarity_score` and `wrong_claims` added.

## Built with

* Python, pandas and matplotlib, in Google Colab
* Google Gemini API through the google-genai library: rating each passage's clarity and flagging wrong claims

## AI Use Disclosure

**I used AI tools:** Yes

**Tools:** Claude

**What I asked:** for feedback on my proposal and help choosing my sub-questions; to draft and debug the notebook's code for sub-questions 2–5, including the Gemini judge; to reorganize the code into one function per sub-question and a class; to make the notebook run from GitHub without my API key; and to help draft this README.

**What I added, changed, or fixed in the AI's output:** *(edit to match what you did, e.g.: switched the judge to Gemini using my own Gemini setup code from class; found that the subject column was named `domain` and fixed the code; slowed the requests down after hitting Gemini's free-tier limit; tested the judge with planted errors; checked every result against the data)*

**What I designed and wrote entirely myself:** *(edit to match what you did, e.g.: the project idea, the user and the decision, the choice of dataset, and the recommendation)*

**I understand every line of code I am submitting:** *(Yes, only once you've gone through every line)*

## Author

*(Your name)*

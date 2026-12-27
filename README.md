# RecallRoute
A privacy-first, browser-local study note classifier and recall-practice builder for ForgeHacks December 2026 (AI + Education).

## Problem
Learners copy notes and reread them, but passive review often leaves no prompt for retrieving what they know. Different statements call for different practice: define a term, recreate a process, compare ideas, identify a condition, and explain evidence.

## Run
Open `index.html` in a browser. Try the built-in synthetic sample notes, generate cards, reveal source notes after answering, correct any card's study intent, and export a JSON deck. It works without a server, API key, account or external assets. Alternatively, serve this folder with any ordinary static web server.

## Actual learning model
`dataset.js` contains 80 original synthetic training examples across five intents and 30 separate synthetic hold-out examples (6 per intent). `model.js` fits a weighted multinomial Naive Bayes classifier using word and adjacent phrase features, with additive smoothing. The confidence is a softmax-normalized posterior under the model; it is a model score, not a calibrated real-world probability. Three conditions (known-feature count, score and class margin) determine whether the tool abstains. The model explains a decision using the largest positive learned feature log-likelihood ratios against the runner-up. The card templates focus the question, while the learner's original note stays unchanged. Users can override labels; overrides are marked as manually edited and do not falsely claim retraining.

The training/evaluation corpus is synthetic, authored for this project. It contains no private user material, study notes, protected text, external model or licensed dataset. The static app has no network calls, cookies, or background telemetry.

## Verification
Run `node --test tests/test.cjs` from this directory. The evaluation prints the actual confusion matrix, top-1 accuracy and conservative coverage/selective accuracy, so numbers are not hand-entered. These results demonstrate reproducibility only; the synthetic data is not a real-world student benchmark, and the classifier supports English note phrasing rather than all languages or academic domains.

Optional UI check: with an already installed Python Playwright Chromium, run `python tests/browser-ui.py`. It opens the original local HTML in an isolated context, checks actual sample analysis, manual label change, source reveal, uncertainty and JSON export, measures desktop/mobile width, and saves private QA screenshots. No network is used. The optional `python tests/compose-demo.py` renders a transparent screenshot-based demo storyboard from that real output (Pillow and Windows system fonts). The private QA folder and caches are excluded from this repository.

## Limitations and responsible use
This is a local prototype for identifying study strategies, not a factual reasoning engine or a professional adviser. It cannot verify the truth of a note; the original author remains responsible for its accuracy. Overlapping, vague or unfamiliar notes may need human review. The dataset is intentionally small, and the evaluation is synthetic. No personal notes are shipped with the project.

## Creation
New, standalone code and synthetic corpus created during the ForgeHacks December 2026 submission period, 27 December 2026. ChatGPT assisted with architecture, code, original synthetic examples and testing. The application itself uses a fitted local ML classifier; it does not call ChatGPT at runtime.

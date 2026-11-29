# AI-Manipulated Face Image Detection

Can we tell whether a face photo is original or has been edited by AI? That's what this project is about. The model looks at a single image and labels it **REAL** (0) or **FAKE** (1), using features based on texture and frequencies.

## What's in here

There are three notebooks. Run them in order, each from top to bottom.

1. [01_data_preparation.ipynb](01_data_preparation.ipynb) checks the images, compares the edited portraits with the originals and splits the people into subsets and folds. It saves `splits.csv` and review sheets (`review/page_01.png` to `page_10.png`).
2. [02_workflow.ipynb](02_workflow.ipynb) extracts the features, picks the classifier settings and evaluates the model. It shows the metrics and confusion matrices, and saves `predictions_baseline_test.csv` and `predictions_baseline_control.csv`.
3. [03_evaluation.ipynb](03_evaluation.ipynb) takes a closer look at the test predictions: how the two prompts compare and which files were misclassified.

If you only want to look at the test results, you can go straight to notebook 03, which uses the saved predictions.

The images go in `FACES_dataset/`, in five folders: `real/`, `prompt1/`, `prompt2/`, `real_control/` and `prompt_control/`. If you don't have them yet, `python data_download.py` will download them.

## The data

The main set has 100 people with three portraits each: the original, a Prompt 1 edit and a Prompt 2 edit. There's also a small control set of three other people, each with one original and one edit. That makes 306 images, all 1024 × 1024 pixels.

| Subset | People | Images | REAL | FAKE |
| --- | ---: | ---: | ---: | ---: |
| Train | 70 | 210 | 70 | 140 |
| Validation | 15 | 45 | 15 | 30 |
| Test | 15 | 45 | 15 | 30 |
| Control | 3 | 6 | 3 | 3 |
| **Total** | **103** | **306** | **103** | **203** |

All photos of one person always stay in the same subset. The split uses seed 42, and the 85 people from train and validation are also divided into five cross-validation folds (test and control have fold `-1`).

Before splitting, we make sure the PNG files aren't broken, there are no identical copies (MD5) and nobody is missing a portrait. To check the edits by eye, the review sheets put each original next to its two edits, with maps showing how much the pixels changed. Matching filenames tell us which images belong together.

## How the model works

Each image gives **71 features** (computed on RGB values scaled to 0–1):

- 32 values describing the frequency spectrum,
- 36 summaries of what's left after median filtering (the residuals), computed over a 4 × 4 grid of patches,
- 3 correlations between the residuals of the colour channels.

The features are standardized and passed to a logistic regression (scikit-learn).

We tried five values of `C`, each with and without class balancing. The winner is the one with the best cross-validation **F1 for FAKE** (ROC AUC breaks ties), with the decision threshold fixed at 0.5. This turned out to be `C=10` with balanced classes. For comparison, always answering "FAKE" would already give an F1 of 0.80 on the development data (train + validation).

Notebook 02 also checks a model trained only on the train subset against the validation subset. The final model is then trained on all 85 development people and used on the test and control sets.

## Results

On the 45 test images the model got **44 right (97.78% accuracy)**, with an **F1 for FAKE of 0.9836**. Precision was 96.77% (30/31) and recall 100% (30/30).

| Actual class | Predicted REAL | Predicted FAKE |
| --- | ---: | ---: |
| REAL | 14 | 1 |
| FAKE | 0 | 30 |

It caught every edit: 15/15 for Prompt 1 and 15/15 for Prompt 2. The only mistake was a false alarm on the original photo [00077.png](FACES_dataset/real/00077.png), which got a 61.36% probability of being FAKE. That's 1 out of 15 originals (6.67%).

On the control set it got all 6 images right (3 originals and 3 edits).

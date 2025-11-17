# Quick Start Guide - AI-Driven BRD Generator

## 🚀 Getting Started in 4 Steps

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install all required packages:
- pandas, numpy, scikit-learn
- nltk (for NLP)
- gradio (for web interface)
- imbalanced-learn (for SMOTE)
- joblib (for model persistence)

### Step 2: Download NLTK Data

```bash
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet'); nltk.download('averaged_perceptron_tagger')"
```

Or run this in Python:
```python
import nltk
nltk.download('punkt')
nltk.download('stopwords')
nltk.download('wordnet')
nltk.download('averaged_perceptron_tagger')
```

### Step 3: Download Dataset & Train Models

```bash
# Download PROMISE_exp dataset
python download_dataset.py

# Train classification models (takes ~5-10 minutes)
python train_models.py
```

Expected output:
- Binary classifier trained: ~85% accuracy
- Multi-class classifier trained: ~70-75% accuracy
- Models saved to `models/` directory

### Step 4: Launch Web Application

```bash
python app.py
```

Open your browser to: **http://localhost:7860**

---

## 📖 Usage Examples

### Example 1: Generate Full BRD

**Input Requirements:**
```
The system shall authenticate users via username and password.
The application should respond quickly to user actions.
User data must be encrypted using AES-256.
The interface should be user-friendly.
The system shall support at least 1000 concurrent users.
```

**Output:**
- Classification of each requirement
- Ambiguity detection and warnings
- Professional BRD document
- Clarification questions for stakeholders

### Example 2: Analyze Single Requirement

**Input:**
```
The application should respond quickly to user actions.
```

**Output:**
```
Classification: Non-Functional (Performance)
Ambiguity Score: 8/10 (Poor Quality)
Issues:
- Vague term "quickly" - needs specific metric
- Missing numeric threshold
Suggestion: "The application shall respond within 2 seconds for 95% of user actions"
```

---

## 🧪 Testing Your Installation

### Test 1: Check Imports

```bash
python -c "from src import RequirementClassifier, AmbiguityDetector, BRDGenerator; print('✓ All modules imported successfully')"
```

### Test 2: Test Preprocessing

```bash
python src/preprocessing.py
```

Expected: Should show preprocessing examples

### Test 3: Test Ambiguity Detection

```bash
python src/ambiguity.py
```

Expected: Should analyze test requirements

### Test 4: Test BRD Generation

```bash
python src/brd_generator.py
```

Expected: Should generate sample BRD

---

## 📁 Project Structure

```
graduation-project/
├── data/                  # Dataset files
│   └── PROMISE_exp.csv
├── models/               # Trained models
│   ├── binary_classifier.pkl
│   ├── multiclass_classifier.pkl
│   └── tfidf_vectorizer.pkl
├── src/                  # Source code
│   ├── __init__.py
│   ├── config.py
│   ├── preprocessing.py
│   ├── classifier.py
│   ├── ambiguity.py
│   └── brd_generator.py
├── outputs/              # Generated BRDs
├── app.py               # Gradio web app
├── train_models.py      # Training script
├── download_dataset.py  # Dataset downloader
└── requirements.txt     # Dependencies
```

---

## 🔧 Troubleshooting

### Error: "Dataset not found"

**Solution:**
```bash
python download_dataset.py
```

If automatic download fails, manually download from:
https://github.com/AleksandarMitrevski/se-requirements-classification

### Error: "Models not found"

**Solution:**
```bash
python train_models.py
```

This will train and save models to `models/` directory.

### Error: "NLTK data not found"

**Solution:**
```python
import nltk
nltk.download('all')  # Download all NLTK data
```

### Error: "No module named 'src'"

**Solution:**
Make sure you're running from the project root directory:
```bash
cd /path/to/Graduation-project
python app.py
```

### Models taking too long to train?

**Solution:**
Reduce dataset size in `train_models.py`:
```python
# Add this after loading data
df = df.sample(n=500, random_state=42)  # Use only 500 samples
```

---

## ⚡ Quick Commands Reference

| Task | Command |
|------|---------|
| Install dependencies | `pip install -r requirements.txt` |
| Download dataset | `python download_dataset.py` |
| Train models | `python train_models.py` |
| Compare models | `python train_models.py --compare` |
| Launch web app | `python app.py` |
| Test preprocessing | `python src/preprocessing.py` |
| Test ambiguity | `python src/ambiguity.py` |
| Test BRD gen | `python src/brd_generator.py` |

---

## 📊 Expected Performance

### Binary Classification (FR vs NFR)
- **Accuracy:** 82-87%
- **F1-Score:** 0.80-0.85
- **Best Model:** SVM + TF-IDF

### Multi-Class Classification (NFR Types)
- **Accuracy:** 70-76%
- **F1-Score (Macro):** 0.65-0.72
- **Best Model:** SVM with SMOTE

### Ambiguity Detection
- **Precision:** Rule-based (100% by design)
- **Recall:** Depends on rules coverage
- **Types Detected:** 7 categories

---

## 🎓 For Academic Use

### Citing This Work

```
AlHumaed, S. (2025). An AI-Driven Framework for Gathering and Documenting
Business Requirements. Master's Thesis, Midocean University UAE.
Supervisor: Dr. Khaled Eskaf.
```

### Key Features for Thesis

1. **Novel Contribution:** End-to-end BRD generation system
2. **ML Models:** Binary + Multi-class classification
3. **Practical Tool:** Working web interface
4. **Real Dataset:** PROMISE_exp (965 requirements)
5. **Evaluation:** Quantitative metrics + qualitative analysis

---

## 🚦 Next Steps After Installation

1. ✅ Test with sample requirements
2. ✅ Generate your first BRD
3. ✅ Analyze ambiguity detection
4. ✅ Experiment with different requirements
5. ✅ Document results for thesis

---

## 💡 Tips for Best Results

1. **Write clear requirements:** One requirement per line
2. **Use proper formatting:** Start with "The system shall..."
3. **Include metrics:** Specify numbers where possible
4. **Test incrementally:** Start with 5-10 requirements
5. **Review outputs:** AI assists but human review is essential

---

## 📞 Support

For issues or questions:
1. Check this guide first
2. Review the main README.md
3. Check module docstrings: `python -c "from src import classifier; help(classifier)"`

---

**Ready to generate your first BRD? Run `python app.py` now! 🚀**

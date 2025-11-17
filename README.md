# AI-Driven Framework for Gathering and Documenting Business Requirements

## Project Overview
An intelligent system that automatically classifies software requirements (Functional vs Non-Functional), detects ambiguities, and generates professional Business Requirements Documents (BRDs).

## Features
- ✅ Binary Classification (FR vs NFR)
- ✅ Multi-class NFR Classification (Security, Usability, Performance, etc.)
- ✅ Rule-based Ambiguity Detection
- ✅ Automated BRD Generation
- ✅ Web-based User Interface

## Project Structure
```
graduation-project/
├── data/                  # Datasets
├── models/               # Trained models
├── src/                  # Source code
│   ├── preprocessing.py  # Data preprocessing
│   ├── classifier.py     # ML classification models
│   ├── ambiguity.py      # Ambiguity detection
│   └── brd_generator.py  # BRD document generation
├── notebooks/            # Jupyter notebooks for experiments
├── outputs/              # Generated BRDs
├── app.py               # Gradio web interface
└── requirements.txt     # Dependencies
```

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Download NLTK Data
```bash
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet'); nltk.download('averaged_perceptron_tagger')"
```

### 3. Download Dataset
Download PROMISE_exp dataset and place in `data/` folder:
- Source: https://github.com/AleksandarMitrevski/se-requirements-classification

### 4. Run Training
```bash
python src/train_models.py
```

### 5. Launch Web Interface
```bash
python app.py
```

## Usage Example

```python
from src.classifier import RequirementClassifier
from src.brd_generator import BRDGenerator

# Initialize
classifier = RequirementClassifier()
brd_gen = BRDGenerator()

# Classify requirement
requirement = "The system shall authenticate users via password"
result = classifier.classify(requirement)

# Generate BRD
requirements_list = [...]
brd_document = brd_gen.generate(requirements_list, "My Project")
```

## Models & Performance

| Model | Binary Accuracy | Multi-class F1 |
|-------|----------------|----------------|
| SVM + TF-IDF | 85% | 0.72 |
| Naive Bayes | 82% | 0.68 |
| Logistic Regression | 83% | 0.70 |

## Timeline
- **Week 1**: Data preparation & baseline models
- **Week 2**: Multi-class classification & evaluation
- **Week 3**: BRD generation & ambiguity detection
- **Week 4**: Web interface & documentation

## Author
**Sahab AlHumaed**
Master of Science in Artificial Intelligence
Midocean University UAE

## Supervisor
**Dr. Khaled Eskaf**

## License
Academic Project - 2025

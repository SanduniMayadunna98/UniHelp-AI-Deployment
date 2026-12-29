# UniHelp AI – Applied AI Deployment

## 1. Project Overview

UniHelp AI is a university IT helpdesk system designed to classify 
technical support tickets and generate response suggestions for 
human review.

The system demonstrates machine learning deployment concepts, 
model evaluation, controlled model registration, authenticated 
inference, sensitive data protection and safe failure handling.

## 2. Technologies

- Python
- Scikit-learn
- Pandas and NumPy
- GitHub Actions
- Amazon SageMaker configuration
- Amazon Bedrock integration configuration

## 3. Model Performance

| Metric | Result |
|---|---:|
| Original synthetic dataset | 1,000 records |
| Extended training dataset | 775 records |
| Selected algorithm | Complement Naive Bayes |
| Validation accuracy | 80% |
| Release benchmark accuracy | 100% |
| Held-out test accuracy | 90% |
| Held-out Macro-F1 | 0.8933 |
| Automated tests | 18/18 passed |

The evaluation uses synthetic data and does not establish 
production-level reliability.

## 4. Repository Structure

| Directory | Description |
|---|---|
| src/ | Machine learning and application source code |
| data/ | Synthetic training and testing datasets |
| artifacts/ | Trained model and evaluation artifacts |
| cloud/ | AWS pipeline and deployment configurations |
| .github/workflows/ | CI/CD workflow configurations |
| tests/ | Automated testing scripts |
| docs/ | Architecture diagram and technical documentation |
| evidence/ | Evaluation results and supporting evidence |

## 5. Setup and Execution

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

Generate the synthetic dataset:

```bash
python -m src.data
```

Train and evaluate the model:

```bash
python -m src.model
```

Execute automated tests:

```bash
python -m unittest discover -s tests -v
```

Run the local demonstration:

```bash
python -m src.demo
```

## 6. Model Registration and Deployment

The evaluation gate uses the following minimum thresholds:

- Accuracy: 85%
- Macro-F1: 0.80

Registration requires the release benchmark and held-out test 
to satisfy both thresholds. Model approval is required before 
local deployment. The deployed artifact is verified using SHA-256.

## 7. Safety and Reliability

- Sensitive information masking
- Authenticated local inference
- Structured output validation
- Unsafe response rejection
- Safe fallback responses
- Mandatory human review
- Dependency failure handling

## 8. System Architecture

![System Architecture](docs/architecture.png)

## 9. Supporting Evidence

- [Evaluation Results](evidence/evaluation.json)
- [Automated Test Results](evidence/test_results.txt)
- [Registration Gate Test](evidence/real_failed_model_gate.txt)
- [Demonstration Results](evidence/demo_results.json)
- [Technical Decision Note](docs/Technical_Decision_Note.pdf)

## 10. Contributions and Implementation Status

The project uses synthetic data and open-source Python libraries.
Initial model experimentation was conducted in Google Colab.
AI assistance was used to reconstruct, extend, test and document
the submission prototype.

The local prototype was executed and tested successfully.
AWS configurations are included, but live cloud deployment and
managed foundation model invocation were not completed due to
expired AWS Academy access. The local demonstration uses a
simulated response provider.

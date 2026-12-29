# UniHelp AI | Applied AI Deployment
A small university IT helpdesk classifier and human-reviewed response-drafting prototype.

## Submission status (read first)
AWS Academy access expired. **This is an executed local prototype, not a completed cloud deployment.** No AWS account, SageMaker pipeline execution, managed model invocation, Bedrock Guardrails run, cloud endpoint, or GitHub Actions execution is claimed. The optional cloud configuration is provided for review and future authorized execution; it is not verified against AWS. The response generator in the offline demo is a deterministic local fixture, not an LLM. The video shows actual local execution output, not AWS screenshots.

The original Colab/VS Code files were not available to the preparer. The code/data here reconstruct the previously discussed synthetic dataset and algorithm-selection workflow, with an executed safety/registry/API implementation added. The user's earlier notebook reported Linear SVM (80% validation; 100% fresh benchmark); this new reproducible run selected Complement Naive Bayes. Do not conflate the two results. AI-assisted reconstruction and code generation were used; review and disclose this according to course rules. No actual student data or credentials are included.

## Use case and proposal
University IT staff need to route synthetic support requests into Account Access, Network Connectivity, Software Issues, Hardware Issues and LMS Issues. A custom TF-IDF classifier assigns a category; an optional managed foundation model drafts a response after PII masking and safety checks. Staff must review every draft. Synthetic fabricated tickets are used. AWS SageMaker and Bedrock are the proposed cloud services. A dependency outage or misleading model result can delay routing, so failures result in manual review rather than automatic actions.

## Architecture
See [architecture diagram](docs/architecture.png) and [technical decision note](docs/Technical_Decision_Note.pdf). Solid paths are implemented locally; the separate AWS path is proposed and unexecuted.

## Reproduce the local prototype
Python 3.12 recommended (training was executed with 3.12.16). From repository root:
```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m src.data
python -m src.model
python -m src.check_failed_candidate
python -m unittest discover -s tests -v
python -m src.demo
```
If Windows DLL restrictions persist, upload/extract the ZIP in a Google Colab CPU runtime, use `%cd` to the repository root, install requirements, and run the same commands prefixed by `!`. Colab packages may require a runtime restart; do not bypass institutional endpoint security. The demo starts a real local HTTP service in a background thread and shuts it down after each scenario. It generates an ephemeral token, never prints it, and checks unauthorized 401 and authorized 200 responses.

For separate manual release:
```bash
python -m src.registry register
# Copy the printed local package version; review build/evaluation.json first.
python -m src.registry approve LOCAL_VERSION
python -m src.registry deploy LOCAL_VERSION
# Linux/macOS:
export UNIHELP_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(24))')"
python -m src.service
```
In another terminal, use the same token with POST http://127.0.0.1:8765/predict, JSON {"text":"Campus Wi-Fi keeps disconnecting."}, and Authorization: Bearer TOKEN. Never expose this local demonstration server publicly. For Windows set the environment variable with PowerShell `$env:UNIHELP_TOKEN = python -c "import secrets; print(secrets.token_urlsafe(24))"` in the terminal running the server, then use the same value in the client. Run `python -m src.demo` instead if unsure.

## Data and model decisions
1,000 records: 50 base templates x 20 prefix/suffix variations. Deterministic group-level 600/200/200 split. Training adds 175 synthetic examples; no training on validation, release or held-out test. Training-only five-fold stratified group CV compares Logistic Regression, Linear SVM and Complement Naive Bayes with inverse group-size weights. Exact benchmark duplicates and train/test template overlap are checked. The benchmark is 50 distinct fabricated tickets; possible semantic overlap remains.
The original validation is a development diagnostic, not the release gate in this reconstruction: the final gate requires BOTH the 50-record release benchmark and the original held-out 200-record split to pass accuracy >=0.85 and macro-F1 >=0.80. Thresholds were defined before the run; the decision rule differs from the original validation-only gate and is expressly disclosed. Because the original validation failed and all data are synthetic, approval is only for a supervised demonstration. Production release needs independently collected representative data, PII audits, robustness tests and cloud testing.

See [actual evaluation report](evidence/evaluation.json), [actual failed candidate gate](evidence/real_failed_model_gate.txt), [unit tests](evidence/test_results.txt), [real local HTTP demonstration](evidence/demo_run.txt) and [machine-readable HTTP evidence](evidence/demo_results.json). The first PII-rich Wi-Fi ticket misrouted to Account Access (see initial_pii_misroute.txt); the normal demo uses a different, clearly labelled Wi-Fi ticket. Human review is required.

## Registry, deployment and rollback
Local registry stores immutable artifact identity (SHA-256), metrics, and PendingManualApproval / Approved states; separate deploy command checks approval and digest. Demo explicitly performs local approval after gate and deployment after rejection test. This is not IAM or an AWS model registry. A single local passing package was produced; no previous approved package exists. Rollback is therefore a documented strategy only: preserve earlier approved package/config, select exact previous version, check status/digest, redeploy, restart endpoint, check identity/health and authenticated smoke predictions. In AWS select previous approved package ARN and invoke deploy workflow; verify EndpointConfigName, primary container package ARN, InService status and known-answer inference; monitor errors/latency and delete obsolete resources after evidence. Never roll back to a rejected baseline.

## Foundation model integration
`src/safety.py` contains a deterministic fixture, optional Bedrock Converse and ApplyGuardrail adapters, structured field exclusion, regex masking of common synthetic PII patterns, conservative output policy and strict JSON schema validation. The fixture proves application control flow only, not a successful managed FM invocation. Bedrock adapter requires authorized AWS credentials, region, model ID and published guardrail ID/version; use `python -m src.cloud_client` for optional live use when configured. Timeouts/retries are bounded; invalid, unsafe, missing or blocked results fall back to manual review. Regex is not complete named-entity recognition; free-text names, obfuscation and multilingual PII may escape. Never use real student data. No automatic response sending or destructive actions.

## Cloud-ready configuration (not executed)
- Docker container: `docker build -f cloud/Dockerfile -t unihelp .`
- With fresh authorized AWS access: provision a private S3 bucket, ECR repository, SageMaker execution role (least privilege scoped to bucket/ECR/registry), Model Package Group, Bedrock model access and a published guardrail. Ensure budget and quotas; clean resources afterwards. Push immutable image digest to ECR; upload data CSVs using `aws s3 sync data s3://YOUR-BUCKET/unihelp/data/`.
- Install `requirements-cloud.txt`. Run `python cloud/pipeline.py --role ROLE_ARN --image IMAGE_URI --data-uri s3://YOUR-BUCKET/unihelp/data/ --group PACKAGE_GROUP --region REGION` to build definition; add `--start` only when authorized. Train/evaluation processing job and four-condition gate register a package PendingManualApproval. Review metrics and approve via console. Confirm SDK/API behavior in actual account.
- Configure GitHub environment `aws-release`, protected reviewer, OIDC trust scoped to repository/environment, and variables AWS_DEPLOY_ROLE_ARN, SAGEMAKER_EXECUTION_ROLE_ARN, AWS_REGION. Trigger separate deploy-aws workflow with exact approved package ARN and endpoint. It checks approval, creates/updates endpoint, waits, compares package and runs signed inference. This workflow requires AWS access and was not run. Training workflow can be run on GitHub-hosted runner without AWS, but it does not deploy a cloud endpoint.
- Set AWS_REGION, SAGEMAKER_ENDPOINT, BEDROCK_MODEL_ID, BEDROCK_GUARDRAIL_ID, BEDROCK_GUARDRAIL_VERSION via environment; use temporary IAM credentials. Run cloud client. Capture real output, PII and failure evidence only after actual invocation. No AWS charges incurred by this package.
- Cloud cleanup: delete endpoint first, then obsolete endpoint configurations/models, unneeded pipeline artifacts and ECR images, subject to retention requirements.

## References and provenance
- Assignment: Applied AI Deployment continuous assessment (Nov 2026).
- AWS SageMaker pipeline step types: https://docs.aws.amazon.com/sagemaker/latest/dg/build-and-manage-steps-types.html
- AWS model package deployment: https://docs.aws.amazon.com/sagemaker/latest/dg/sagemaker-mkt-model-pkg-model.html
- Amazon Bedrock Converse: https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference.html
- Amazon Bedrock ApplyGuardrail: https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-use-independent-api.html
- Code and synthetic examples reconstructed with AI assistance from the preceding assignment work; published AWS examples informed optional cloud adapter. No direct copy of workshop repository was available.

## Submission
Upload this repository to GitHub if the LMS requests a repository URL (keep credentials, local virtual environment and build artifacts excluded). The ZIP also works if LMS accepts source archive. Submit the one-page technical note separately and the MP4 demo separately. Cloud marks are at risk because AWS access was unavailable; do not present local tests as cloud execution.

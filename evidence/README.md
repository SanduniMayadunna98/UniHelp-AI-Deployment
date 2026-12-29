# Evidence map
| Assignment criterion | Evidence in this package | Limit |
|---|---|---|
| Automated cloud ML pipeline | cloud/pipeline.py, .github/workflows/train-check.yml | Not run in cloud |
| Evaluation gate and failure test | real_failed_model_gate.txt, test_results.txt, src/check_failed_candidate.py | Local |
| Registry approval | demo_run.txt, src/registry.py | Local registry, no AWS registry |
| Separate CI/CD | .github/workflows/deploy-aws.yml | Not executed |
| Authenticated inference/version verification | demo_run.txt, demo_results.json | Real local HTTP bearer auth, not AWS IAM |
| Rollback | README.md and decision note | Strategy only; no previous approved version |
| Successful managed FM call | src/safety.py BedrockProvider and src/cloud_client.py | Not invoked; local fixture only |
| Output validation | test_results.txt, demo_results.json | Local |
| PII handling | demo_run.txt, demo_results.json | Synthetic, regex limited |
| Output safety | test_results.txt, demo_results.json | Local; Bedrock guardrail adapter not invoked |
| Safe dependency failure | demo_results.json | Simulated timeout; no external service outage |
| Architecture | docs/architecture.png | Separates local and proposed cloud |
| Repository config | README.md, source, data, YAML | Archive, no published GitHub URL |
| Demo | Separate UniHelp_AI_Demo.mp4 | Captioned playback of actual local run evidence |

"""Real-service adapter for future authorized AWS runs. No AWS call was made here."""
import json,os
from src.safety import BedrockProvider,sanitized_ticket,validate,check_output,CATEGORIES,FALLBACK
def run(payload):
    try:
        import boto3
        from botocore.config import Config
        text=sanitized_ticket(payload)
        region=os.environ["AWS_REGION"]
        runtime=boto3.client("sagemaker-runtime",region_name=region,config=Config(connect_timeout=3,read_timeout=15,retries={"total_max_attempts":2,"mode":"standard"}))
        reply=runtime.invoke_endpoint(EndpointName=os.environ["SAGEMAKER_ENDPOINT"],ContentType="application/json",Body=json.dumps({"text":text}))
        prediction=json.loads(reply["Body"].read())
        category=prediction["category"]; assert category in CATEGORIES
        provider=BedrockProvider(region,os.environ["BEDROCK_MODEL_ID"],os.environ["BEDROCK_GUARDRAIL_ID"],os.environ["BEDROCK_GUARDRAIL_VERSION"])
        result=check_output(validate(provider.generate(category,text)))
        return {"status":"ok","provider":"managed_bedrock","category":category,"artifact_sha256":prediction["artifact_sha256"],"response":result}
    except Exception: return {"status":"safe_fallback","response":FALLBACK.copy()}
if __name__=="__main__": print(json.dumps(run({"text":"Campus Wi-Fi keeps disconnecting."}),indent=2))

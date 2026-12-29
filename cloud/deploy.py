"""Separate approved-version deployment and verification. Not run without AWS access."""
import argparse,json,uuid
import boto3
from botocore.exceptions import ClientError
def main():
    p=argparse.ArgumentParser()
    for n in ["package","role","endpoint","region"]: p.add_argument("--"+n,required=True)
    a=p.parse_args()
    sm=boto3.client("sagemaker",region_name=a.region)
    pkg=sm.describe_model_package(ModelPackageName=a.package)
    if pkg["ModelApprovalStatus"]!="Approved" or pkg.get("ModelPackageStatus")!="Completed": raise SystemExit("Deployment blocked: package not approved/completed")
    name="unihelp-"+uuid.uuid4().hex[:12]
    sm.create_model(ModelName=name,ExecutionRoleArn=a.role,PrimaryContainer={"ModelPackageName":a.package})
    sm.create_endpoint_config(EndpointConfigName=name,ProductionVariants=[{"VariantName":"AllTraffic","ModelName":name,"InitialInstanceCount":1,"InstanceType":"ml.m5.large","InitialVariantWeight":1.0}])
    try: sm.describe_endpoint(EndpointName=a.endpoint)
    except ClientError as e:
        if e.response["Error"]["Code"]!="ValidationException": raise
        sm.create_endpoint(EndpointName=a.endpoint,EndpointConfigName=name)
    else: sm.update_endpoint(EndpointName=a.endpoint,EndpointConfigName=name)
    sm.get_waiter("endpoint_in_service").wait(EndpointName=a.endpoint)
    endpoint=sm.describe_endpoint(EndpointName=a.endpoint)
    assert endpoint["EndpointConfigName"]==name
    config=sm.describe_endpoint_config(EndpointConfigName=name)
    actual=sm.describe_model(ModelName=config["ProductionVariants"][0]["ModelName"])
    assert actual["PrimaryContainer"]["ModelPackageName"]==a.package
    runtime=boto3.client("sagemaker-runtime",region_name=a.region)
    response=runtime.invoke_endpoint(EndpointName=a.endpoint,ContentType="application/json",Body=json.dumps({"text":"Campus Wi-Fi connection keeps dropping."}))
    output=json.loads(response["Body"].read())
    assert output["category"]=="Network Connectivity" and len(output["artifact_sha256"])==64,output
    print(json.dumps({"package":a.package,"endpoint_config":name,"endpoint_status":endpoint["EndpointStatus"],"smoke_test":output},indent=2))
if __name__=="__main__": main()

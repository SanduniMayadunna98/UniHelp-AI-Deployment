"""AWS-ready pipeline definition (not cloud-tested).
Run after provisioning S3, ECR image, model package group and execution role."""
import argparse
import boto3
import sagemaker
from sagemaker.processing import Processor, ProcessingInput, ProcessingOutput
from sagemaker.workflow.pipeline_context import PipelineSession
from sagemaker.workflow.steps import ProcessingStep
from sagemaker.workflow.properties import PropertyFile
from sagemaker.workflow.functions import JsonGet, Join
from sagemaker.workflow.conditions import ConditionGreaterThanOrEqualTo
from sagemaker.workflow.condition_step import ConditionStep
from sagemaker.workflow.step_collections import RegisterModel
from sagemaker.model import Model
from sagemaker.model_metrics import ModelMetrics, MetricsSource
from sagemaker.workflow.pipeline import Pipeline
def main():
    p=argparse.ArgumentParser()
    for n in ("role","image","data-uri","group","region"): p.add_argument("--"+n,required=True)
    p.add_argument("--start",action="store_true"); a=p.parse_args()
    session=PipelineSession(boto_session=boto3.Session(region_name=a.region))
    report=PropertyFile(name="Evaluation",output_name="results",path="evaluation.json")
    processor=Processor(role=a.role,image_uri=a.image,instance_count=1,instance_type="ml.m5.large",entrypoint=["python","-m","src.cloud_job"],sagemaker_session=session,volume_size_in_gb=10,max_runtime_in_seconds=900)
    step=ProcessingStep(name="TrainEvaluate",step_args=processor.run(inputs=[ProcessingInput(source=a.data_uri,destination="/opt/ml/processing/input")],outputs=[ProcessingOutput(output_name="results",source="/opt/ml/processing/output")],arguments=["--data","/opt/ml/processing/input","--out","/opt/ml/processing/output"]),property_files=[report])
    uri=step.properties.ProcessingOutputConfig.Outputs["results"].S3Output.S3Uri
    model=Model(image_uri=a.image,model_data=Join(on="/",values=[uri,"model.tar.gz"]),role=a.role,sagemaker_session=session)
    register=RegisterModel(name="RegisterPending",model=model,content_types=["application/json"],response_types=["application/json"],inference_instances=["ml.m5.large"],transform_instances=["ml.m5.large"],model_package_group_name=a.group,approval_status="PendingManualApproval",model_metrics=ModelMetrics(model_statistics=MetricsSource(s3_uri=Join(on="/",values=[uri,"evaluation.json"]),content_type="application/json")))
    conditions=[ConditionGreaterThanOrEqualTo(left=JsonGet(step_name=step.name,property_file=report,json_path=f"candidate.{dataset}.{metric}"),right=threshold) for dataset in ("release_benchmark","held_out_test") for metric,threshold in (("accuracy",.85),("macro_f1",.80))]
    gate=ConditionStep(name="EvaluationGate",conditions=conditions,if_steps=[register],else_steps=[])
    pipeline=Pipeline(name="unihelp-ai",steps=[step,gate],sagemaker_session=session)
    print(pipeline.definition())
    if a.start:
        pipeline.upsert(role_arn=a.role)
        print(pipeline.start().arn)
if __name__=="__main__": main()

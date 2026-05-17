# # # # import pulumi
# # # # import pulumi_github as github

# # # # config = pulumi.Config()
# # # # github_token = config.require_secret("github_token")
# # # # repo_visibility = config.get("repo_visibility") or "private"

# # # # provider = github.Provider("github-provider", token=github_token)

# # # # repo = github.Repository("lab-repo",
# # # #     name="pulumi-managed-repo",
# # # #     description="Repository managed by Pulumi",
# # # #     visibility=repo_visibility,
# # # #     auto_init=True,
# # # #     opts=pulumi.ResourceOptions(provider=provider)
# # # # )

# # # # branch_protection = github.BranchProtection("main-protection",
# # # #     repository_id=repo.node_id,
# # # #     pattern="main",
# # # #     enforce_admins=True,
# # # #     required_pull_request_reviews=[{
# # # #         "required_approving_review_count": 1,
# # # #     }],
# # # #     opts=pulumi.ResourceOptions(provider=provider, depends_on=[repo])
# # # # )

# # # # pulumi.export("repo_url", repo.html_url)
# # # # pulumi.export("branch_protection_id", branch_protection.id)

# # # import pulumi
# # # import pulumi_aws as aws

# # # bucket = aws.s3.Bucket("lab-bucket",
# # #     tags={"Name": "pulumi-lab"}
# # # )

# # # website = aws.s3.BucketWebsiteConfiguration("website",
# # #     bucket=bucket.id,
# # #     index_document=aws.s3.BucketWebsiteConfigurationIndexDocumentArgs(
# # #         suffix="index.html"
# # #     )
# # # )

# # # pab = aws.s3.BucketPublicAccessBlock("public-access-block",
# # #     bucket=bucket.id,
# # #     block_public_acls=False,
# # #     block_public_policy=False,
# # #     ignore_public_acls=False,
# # #     restrict_public_buckets=False
# # # )


# # # policy_document = pulumi.Output.format('{{"Version":"2012-10-17","Statement":[{{"Effect":"Allow","Principal":"*","Action":"s3:GetObject","Resource":"{0}/*"}}]}}', bucket.arn)

# # # aws.s3.BucketPolicy("bucket-policy",
# # #     bucket=bucket.id,
# # #     policy=policy_document,
# # #     opts=pulumi.ResourceOptions(depends_on=[pab])
# # # )


# # # uploaded_file = aws.s3.BucketObject("hello-file",
# # #     bucket=bucket.id,
# # #     key="hello.txt",
# # #     content="Hello from Pulumi!",
# # #     content_type="text/plain"
# # # )

# # # aws.s3.BucketObject("index-html",
# # #     bucket=bucket.id,
# # #     key="index.html",
# # #     content="<h1>Hello from Pulumi!</h1>",
# # #     content_type="text/html"
# # # )

# # # pulumi.export("bucket_name", bucket.id)
# # # pulumi.export("bucket_arn", bucket.arn)
# # # pulumi.export("website_url", website.website_endpoint)


# # import pulumi
# # import pulumi_aws as aws

# # regions = ["us-east-1", "us-west-2"]
# # buckets = []

# # for region in regions:
# #     provider = aws.Provider(f"provider-{region}", region=region)

# #     bucket = aws.s3.Bucket(f"bucket-{region}",
# #         tags={"Region": region},
# #         opts=pulumi.ResourceOptions(provider=provider)
# #     )

# #     aws.s3.BucketVersioning(f"versioning-{region}",
# #         bucket=bucket.id,
# #         versioning_configuration=aws.s3.BucketVersioningVersioningConfigurationArgs(
# #             status="Enabled"
# #         ),
# #         opts=pulumi.ResourceOptions(provider=provider)
# #     )

# #     buckets.append(bucket)

# # pulumi.export("bucket_names", [b.id for b in buckets])
# # pulumi.export("bucket_arns", [b.arn for b in buckets])

# import pulumi
# import pulumi_aws as aws

# regions = ["us-east-1", "us-west-2"]
# buckets = []

# for region in regions:
#     provider = aws.Provider(f"provider-{region}", region=region)

#     bucket = aws.s3.Bucket(f"bucket-{region}",
#         tags={"Region": region},
#         opts=pulumi.ResourceOptions(provider=provider)
#     )

#     aws.s3.BucketVersioning(f"versioning-{region}",
#         bucket=bucket.id,
#         versioning_configuration=aws.s3.BucketVersioningVersioningConfigurationArgs(
#             status="Enabled"
#         ),
#         opts=pulumi.ResourceOptions(provider=provider)
#     )

#     aws.s3.BucketLifecycleConfiguration(f"lifecycle-{region}",
#         bucket=bucket.id,
#         rules=[aws.s3.BucketLifecycleConfigurationRuleArgs(
#             id="glacier-transition",
#             status="Enabled",
#             transitions=[aws.s3.BucketLifecycleConfigurationRuleTransitionArgs(
#                 days=90,
#                 storage_class="GLACIER"
#             )]
#         )],
#         opts=pulumi.ResourceOptions(provider=provider)
#     )

#     buckets.append(bucket)

# pulumi.export("bucket_names", [b.id for b in buckets])
# pulumi.export("bucket_arns", {
#     region: bucket.arn
#     for region, bucket in zip(regions, buckets)
# })

import pulumi
from components import RegionalBucket

regions = ["us-east-1", "us-west-2"]

buckets = [
    RegionalBucket("east", region="us-east-1", bucket_name_prefix="lab", lifecycle_days=90),
    RegionalBucket("west", region="us-west-2", bucket_name_prefix="lab", lifecycle_days=120),
]

pulumi.export("bucket_arns", {
    region: bucket.bucket.arn
    for region, bucket in zip(regions, buckets)
})
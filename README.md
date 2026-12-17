# FileSentry – Smart File Monitor

FileSentry is a lightweight AWS serverless file validation app. Users upload a file in a Streamlit UI, the file lands in S3, a Lambda function validates it, writes a JSON report back to S3, and sends an SNS alert when the file is rejected.

## Stack

- Python 3.12
- Streamlit (UI)
- Boto3 (AWS SDK)
- Amazon S3 (file + report storage)
- AWS Lambda (validation)
- Amazon SNS (rejection alerts)

No database, no auth, no Docker, no extra AWS services.

## Architecture

```mermaid
flowchart LR
    U[User] -->|Upload file| ST[Streamlit App]
    ST -->|PutObject uploads/<ts>_<name>| S3[(Amazon S3)]
    S3 -->|S3 Event (prefix: uploads/)| L[AWS Lambda]
    L -->|GetObject| S3
    L -->|Validate file| V[validator/checks.py]
    L -->|PutObject reports/<name>.json| S3
    L -->|Publish alert if Rejected| SNS[Amazon SNS]
    SNS -->|Email/Subscription| SUB[Subscriber]
    ST -->|Poll/List reports/| S3
    ST -->|Show status + metrics| U
```

### S3 layout

- `uploads/<YYYYMMDD-HHMMSS>_<original_filename>` – uploaded source files
- `reports/<same_filename>.json` – validation reports (separate prefix so reports never re-trigger Lambda)

## Project structure

```text
FileSentry/
├── app.py                      # Streamlit UI
├── config.py                   # .env/config loading
├── requirements.txt
├── .env.example
├── .gitignore
├── build_lambda.ps1            # Builds lambda.zip
├── .streamlit/config.toml      # Streamlit theme
├── aws/
│   ├── lambda_function.py      # Lambda handler
│   ├── s3_upload.py            # S3 helpers used by Streamlit
│   ├── iam_lambda_policy.json  # Least-privilege Lambda policy (example)
│   └── iam_streamlit_policy.json # Least-privilege local app policy (example)
├── validator/
│   ├── __init__.py
│   └── checks.py               # Pure-Python validation logic
├── tests/
│   └── test_validator.py       # Pytest tests
├── sample_data/
│   ├── valid_orders.csv
│   └── invalid_orders.csv
└── reports/                    # Local folder placeholder (reports live in S3)
```

## Validation rules

- Supported extensions: `.csv`, `.json`, `.txt`
- Max file size: `MAX_FILE_SIZE_MB` (default `5`)
- Empty or whitespace-only files are rejected
- Content must actually parse:
  - `.csv`: UTF-8 decode + CSV parsing; header must include required columns; must have at least one data row
  - `.json`: UTF-8 decode + `json.loads`
  - `.txt`: UTF-8 decode + non-empty content
- Required CSV columns: `REQUIRED_COLUMNS` env var (comma-separated, default: `order_id,customer_id,product_id,order_date`)

Report shape:

```json
{
  "filename": "20260101-120000_orders.csv",
  "status": "Valid|Rejected",
  "checks": {
    "file_type": "Passed|Failed|Skipped",
    "file_size": "Passed|Failed|Skipped",
    "file_content": "Passed|Failed|Skipped",
    "required_columns": "Passed|Failed|Skipped"
  },
  "issues": ["..."],
  "size_bytes": 123,
  "processed_at": "2026-01-01T12:00:00Z"
}
```

## Local setup (Windows PowerShell)

### 1) Create venv and install dependencies

```powershell
cd C:\Users\maiyarasu\FileSentry
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2) Configure environment

```powershell
Copy-Item .env.example .env
# Edit .env and set S3_BUCKET (and AWS_REGION if needed)
notepad .env
```

Credentials are read from the default AWS credential chain (local AWS CLI profile / environment / instance role). **Do not hardcode credentials.**

### 3) Run tests (local, no AWS required)

```powershell
.\.venv\Scripts\Activate.ps1
python -m pytest -q
```

### 4) Run the Streamlit app

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run app.py
```

The app uses real boto3 calls to S3. It will upload to `uploads/` and poll `reports/` in the configured bucket.

## Build the Lambda package

```powershell
cd C:\Users\maiyarasu\FileSentry
.\build_lambda.ps1
# Produces: .\lambda.zip (contains lambda_function.py and validator/)
```

## AWS deployment (PowerShell + AWS CLI)

> These commands create real AWS resources. Replace placeholder values (account id, bucket name, region, email) before running.

Set variables:

```powershell
$Region = "us-east-1"
$Bucket = "your-filesentry-bucket-name"   # must be globally unique
$TopicName = "filesentry-alerts"
$LambdaName = "filesentry-validator"
$RoleName = "FileSentryLambdaRole"
$AccountId = (aws sts get-caller-identity --query Account --output text)
```

### 1) Create S3 bucket and block public access

```powershell
aws s3api create-bucket --bucket $Bucket --region $Region
aws s3api put-public-access-block --bucket $Bucket --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
```

> If your region is not `us-east-1`, add `--create-bucket-configuration LocationConstraint=$Region` to `create-bucket`.

### 2) Create SNS topic and subscribe email

```powershell
$TopicArn = aws sns create-topic --name $TopicName --region $Region --query TopicArn --output text
aws sns subscribe --topic-arn $TopicArn --protocol email --notification-endpoint "you@example.com" --region $Region
# Confirm the subscription from the email you receive.
```

### 3) Create IAM role and policies (least privilege)

Trust policy for Lambda (`aws/lambda-trust-policy.json` is shown below; you can also create a temp file):

```powershell
@'
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "Service": "lambda.amazonaws.com" },
      "Action": "sts:AssumeRole"
    }
  ]
}
'@ | Set-Content -Path .\aws\lambda-trust-policy.json -Encoding utf8

aws iam create-role --role-name $RoleName --assume-role-policy-document file://aws/lambda-trust-policy.json
```

Lambda permissions policy (least privilege). Save/apply `aws/iam_lambda_policy.json` after replacing placeholders:

```powershell
@"
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ReadUploads",
      "Effect": "Allow",
      "Action": ["s3:GetObject"],
      "Resource": "arn:aws:s3:::$Bucket/uploads/*"
    },
    {
      "Sid": "WriteReports",
      "Effect": "Allow",
      "Action": ["s3:PutObject"],
      "Resource": "arn:aws:s3:::$Bucket/reports/*"
    },
    {
      "Sid": "PublishAlerts",
      "Effect": "Allow",
      "Action": ["sns:Publish"],
      "Resource": "$TopicArn"
    },
    {
      "Sid": "CloudWatchLogs",
      "Effect": "Allow",
      "Action": ["logs:CreateLogGroup", "logs:CreateLogStream", "logs:PutLogEvents"],
      "Resource": "arn:aws:logs:${Region}:${AccountId}:log-group:/aws/lambda/${LambdaName}:*"
    }
  ]
}
"@ | Set-Content -Path .\aws\iam_lambda_policy.json -Encoding utf8

aws iam put-role-policy --role-name $RoleName --policy-name FileSentryLambdaPolicy --policy-document file://aws/iam_lambda_policy.json
```

Wait a few seconds for IAM propagation before creating the Lambda.

### 4) Create the Lambda function (Python 3.12)

```powershell
.\build_lambda.ps1

$RoleArn = "arn:aws:iam::${AccountId}:role/${RoleName}"
aws lambda create-function `
  --function-name $LambdaName `
  --runtime python3.12 `
  --role $RoleArn `
  --handler lambda_function.lambda_handler `
  --zip-file fileb://lambda.zip `
  --timeout 30 `
  --memory-size 256 `
  --region $Region `
  --environment "Variables={REPORTS_PREFIX=reports/,SNS_TOPIC_ARN=$TopicArn,MAX_FILE_SIZE_MB=5,REQUIRED_COLUMNS=order_id,customer_id,product_id,order_date}"
```

To update code later:

```powershell
.\build_lambda.ps1
aws lambda update-function-code --function-name $LambdaName --zip-file fileb://lambda.zip --region $Region
```

### 5) Grant S3 permission to invoke Lambda

```powershell
aws lambda add-permission `
  --function-name $LambdaName `
  --statement-id AllowS3InvokeFileSentry `
  --action "lambda:InvokeFunction" `
  --principal s3.amazonaws.com `
  --source-arn "arn:aws:s3:::$Bucket" `
  --source-account $AccountId `
  --region $Region
```

### 6) Add S3 event notification (uploads/ prefix only)

```powershell
$LambdaArn = "arn:aws:lambda:${Region}:${AccountId}:function:${LambdaName}"
@"
{
  "LambdaFunctionConfigurations": [
    {
      "Id": "FileSentryUploadsTrigger",
      "LambdaFunctionArn": "$LambdaArn",
      "Events": ["s3:ObjectCreated:*"],
      "Filter": {
        "Key": {
          "FilterRules": [
            { "Name": "prefix", "Value": "uploads/" }
          ]
        }
      }
    }
  ]
}
"@ | Set-Content -Path .\aws\s3-notification.json -Encoding utf8

aws s3api put-bucket-notification-configuration --bucket $Bucket --notification-configuration file://aws/s3-notification.json
```

This triggers Lambda only for `uploads/` objects. Reports are written to `reports/`, so they do **not** re-trigger the function.

## IAM policies (least privilege)

### Lambda execution role policy

See `aws/iam_lambda_policy.json` (generated in the commands above). It grants:
- `s3:GetObject` on `arn:aws:s3:::<bucket>/uploads/*`
- `s3:PutObject` on `arn:aws:s3:::<bucket>/reports/*`
- `sns:Publish` on the specific topic ARN
- CloudWatch Logs write access for the function's log group

### Local Streamlit user policy

See `aws/iam_streamlit_policy.json`. It grants only what the app needs:
- `s3:PutObject` on `uploads/*` (upload files)
- `s3:GetObject` on `uploads/*` and `reports/*` (read reports / objects if needed)
- `s3:ListBucket` on the bucket, scoped to `uploads/` and `reports/` prefixes

Example:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "UploadFiles",
      "Effect": "Allow",
      "Action": ["s3:PutObject"],
      "Resource": "arn:aws:s3:::YOUR_BUCKET/uploads/*"
    },
    {
      "Sid": "ReadReportsAndUploads",
      "Effect": "Allow",
      "Action": ["s3:GetObject"],
      "Resource": [
        "arn:aws:s3:::YOUR_BUCKET/reports/*",
        "arn:aws:s3:::YOUR_BUCKET/uploads/*"
      ]
    },
    {
      "Sid": "ListReportsAndUploads",
      "Effect": "Allow",
      "Action": ["s3:ListBucket"],
      "Resource": "arn:aws:s3:::YOUR_BUCKET",
      "Condition": {
        "StringLike": {
          "s3:prefix": ["reports/*", "uploads/*", "reports/", "uploads/"]
        }
      }
    }
  ]
}
```

## What was tested locally vs. requires deployed AWS

**Tested locally (no AWS required):**
- Validator logic and report structure via `pytest` (`tests/test_validator.py`)
- Sample files: `sample_data/valid_orders.csv`, `sample_data/invalid_orders.csv`
- Python syntax/compile check for app, config, S3 helpers, Lambda, validator

**Requires deployed AWS resources (real boto3 / real services):**
- Streamlit upload to S3 (`PutObject`)
- S3 event trigger invoking Lambda
- Lambda reading uploaded object, writing report, publishing SNS alert
- Streamlit polling/listing `reports/` from S3 and displaying live metrics
- SNS email delivery (requires confirmed subscription)

## Notes

- The app uses real boto3 calls only; there are no fake/placeholder AWS responses.
- Lambda URL-decodes S3 keys (`urllib.parse.unquote_plus`) to handle spaces/special chars.
- Lambda always attempts to write a JSON report, including on unexpected processing errors.
- SNS publish is only attempted for `Rejected` results (and only when `SNS_TOPIC_ARN` is set).

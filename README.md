<p align="center">
  <img src="docs/banner.png" alt="FileSentry - Upload. Validate. Detect. Notify." width="100%">
</p>

<h1 align="center">FileSentry</h1>

<p align="center">
  <b>Keep winter relief data clean, so help reaches people faster.</b><br>
  A serverless file gatekeeper built on Amazon S3, AWS Lambda and Amazon SNS.
</p>

<p align="center">
  <img alt="Built for AWS Winter Hacks 2026" src="https://img.shields.io/badge/AWS%20Winter%20Hacks-2026-2F80ED">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.13-3776AB">
  <img alt="AWS" src="https://img.shields.io/badge/AWS-S3%20%7C%20Lambda%20%7C%20SNS-FF9900">
  <img alt="Tests" src="https://img.shields.io/badge/tests-42%20passing-27AE60">
</p>

<p align="center">
  <a href="TODO-YOUTUBE-LINK"><b>Watch the 3-minute demo video</b></a>
</p>

---

## The problem

Winter relief teams collect donation lists (blankets, jackets, hot meals) from many volunteers, usually as spreadsheets. One bad file, with a missing column, a duplicate donation ID or a pickup date like "tomorrow", can break the import and delay supplies for someone who needs them. Nobody notices until the job fails hours later.

## The solution

FileSentry checks every file **the moment it arrives**. A volunteer uploads a CSV, JSON or TXT file. AWS validates it automatically, saves a detailed report, and emails the coordinator right away if the file is rejected. Bad files are caught at the door, before they reach the pipeline.

> FileSentry is not limited to donations. The required columns and checks are configuration, not code, so it works for any file-based workflow (orders, inventory, attendance, and so on).

## Screenshots

**The dashboard.** Pick a file, upload it, and the result appears as soon as AWS has validated it.

![FileSentry dashboard](docs/screenshots/dashboard.png)

**A rejected file.** `winter_donations_messy.csv` has a blank quantity, a duplicate donation ID and an invalid pickup date. Every problem is listed with its column and row numbers.

![Rejected report](docs/screenshots/rejected.png)

**A valid file.** `winter_donations_valid.csv` passes all five checks.

![Valid report](docs/screenshots/valid.png)

**The alert email.** Sent by Amazon SNS within seconds of the upload, so the coordinator knows before anything downstream breaks.

![SNS alert email](docs/screenshots/email-alert.png)

## How it works

```mermaid
flowchart LR
    U["User"] -->|"Upload file"| ST["Streamlit dashboard"]
    ST -->|"PutObject uploads/timestamp_name"| S3U[("Amazon S3\nuploads/")]
    S3U -->|"S3 event, prefix uploads/"| L["AWS Lambda\nvalidator"]
    L -->|"GetObject"| S3U
    L -->|"PutObject JSON report"| S3R[("Amazon S3\nreports/")]
    L -->|"Publish if Rejected"| SNS["Amazon SNS"]
    SNS -->|"Email"| C["Coordinator"]
    ST -->|"Poll and list reports"| S3R
    ST -->|"Status, checks, issues, downloads"| U
```

1. The Streamlit app uploads the file to `uploads/` in a **private** S3 bucket.
2. S3 triggers a **Lambda** function automatically (only for the `uploads/` prefix).
3. Lambda downloads the file and runs the validator, then writes a JSON report to `reports/`.
4. If the file is **Rejected**, Lambda publishes an alert to **SNS**, which emails the subscriber.
5. The dashboard polls `reports/` and shows the status, the per-check results, the issues and the history.

Uploads and reports use separate prefixes, so saving a report can never re-trigger Lambda.

### Where AWS fits

| Service | What it does here |
|---|---|
| **Amazon S3** | Stores uploaded files (`uploads/`) and JSON validation reports (`reports/`). Public access is blocked. Its event notification starts the pipeline. |
| **AWS Lambda** | Runs the validator on every new upload. Standard library only, so there are no layers to build. |
| **Amazon SNS** | Emails an alert (subject, problems, time, location) whenever a file is rejected. |
| **IAM** | A least-privilege role for Lambda (read `uploads/*`, write `reports/*`, publish to one topic, write logs) and a separate policy for the identity that runs the app. |
| **CloudWatch Logs** | Lambda logs for debugging. |

There is no database. Reports are JSON objects in S3.

## What gets checked

| Check | What it verifies |
|---|---|
| **File type** | Extension is `.csv`, `.json` or `.txt` |
| **File size** | At or under `MAX_FILE_SIZE_MB` (default 5) |
| **File content** | Not empty, valid UTF-8, and it **actually parses** (CSV reader, `json.loads`). Extensions are never trusted alone. |
| **Required columns** (CSV) | The header contains every column in `REQUIRED_COLUMNS` |
| **Data quality** (CSV) | Header-only files, blank values in required columns, duplicate IDs (`ID_COLUMN`), invalid dates (`DATE_COLUMN`, formats `YYYY-MM-DD`, `DD-MM-YYYY`, `DD/MM/YYYY`, `MM/DD/YYYY`). Can be turned off with `ENABLE_DATA_CHECKS=false`. |

A file is **Valid** only if every check passes. Each problem is reported with the column, the number of affected rows and the row numbers (header is row 1).

Example, `sample_data/winter_donations_messy.csv`:

```text
Blank values in quantity: 1 rows (rows 3)
Duplicate donation_id values: 2 (e.g. D001 in rows 2, 3)
Invalid pickup_date in 1 rows (e.g. row 3: 'tomorrow')
```

### Sample files

| File | Required columns | Expected result |
|---|---|---|
| `winter_donations_valid.csv` | donation columns | Valid |
| `winter_donations_missing_columns.csv` | donation columns | Rejected: missing `quantity`, `pickup_date` |
| `winter_donations_messy.csv` | donation columns | Rejected: blank value, duplicate ID, invalid date |
| `valid_orders.csv` | order columns | Valid |
| `invalid_orders.csv` | order columns | Rejected: missing columns |
| `header_only_orders.csv`, `blank_values_orders.csv`, `duplicate_ids_orders.csv`, `bad_dates_orders.csv` | order columns | Rejected: one data-quality issue each |

Donation columns: `donation_id,item,quantity,city,pickup_date`. Order columns (the default): `order_id,customer_id,product_id,order_date`.

## Features

- **Live dashboard** (Streamlit): upload, processing state, per-check results, issues with row numbers, file summary (rows, columns, size, processing time), stats and history.
- **Three downloads per report**: *Issues to fix* (CSV, opens in Excel), *Printable report* (self-contained HTML), *Raw data* (JSON).
- **Email alerts** through SNS with a readable subject and body.
- **Configurable rules**: change the required columns, size limit, ID column and date column through environment variables. No code changes and no redeploy of the code.
- **Old reports keep working** when the report format grows (the UI falls back gracefully).

## Run it locally

Requires Python 3.12 or newer, and AWS resources already deployed (see below) for the full flow.

```powershell
py -3.13 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env      # then edit .env
python -m pytest -q              # 42 tests, no AWS needed
streamlit run app.py
```

### Configuration (`.env`)

| Variable | Meaning | Default |
|---|---|---|
| `AWS_REGION` | Region of the bucket and Lambda | `us-east-1` |
| `S3_BUCKET` | Bucket **name** (not the ARN) | none |
| `MAX_FILE_SIZE_MB` | Size limit | `5` |
| `REQUIRED_COLUMNS` | Comma-separated required CSV columns | `order_id,customer_id,product_id,order_date` |
| `UPLOADS_PREFIX`, `REPORTS_PREFIX` | S3 prefixes | `uploads/`, `reports/` |
| `POLL_INTERVAL_SECONDS`, `POLL_TIMEOUT_SECONDS` | Report polling | `2`, `30` |

Credentials are **never** stored in the project. The app uses the standard AWS credential chain, so configure the CLI once with `aws configure`.

For the winter donation demo, use `REQUIRED_COLUMNS=donation_id,item,quantity,city,pickup_date`.

## Deploy to AWS

Everything below uses the AWS CLI in PowerShell. Use **one region for everything** (the Lambda must be in the same region as the bucket). The identity running these commands needs permission to create IAM roles, Lambda functions and bucket notifications.

```powershell
$Region  = "ap-south-1"
$Bucket  = "your-unique-bucket-name"      # globally unique
$Topic   = "filesentry-alerts"
$Role    = "filesentry-lambda-role"
$Lambda  = "filesentry-validator"
$Account = aws sts get-caller-identity --query Account --output text
$env:AWS_DEFAULT_REGION = $Region
$env:AWS_PAGER = ""
```

**1. Private S3 bucket**

```powershell
aws s3api create-bucket --bucket $Bucket --create-bucket-configuration LocationConstraint=$Region
aws s3api put-public-access-block --bucket $Bucket --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
```

For `us-east-1`, leave out `--create-bucket-configuration`.

**2. SNS topic and email subscription**

```powershell
$TopicArn = aws sns create-topic --name $Topic --query TopicArn --output text
aws sns subscribe --topic-arn $TopicArn --protocol email --notification-endpoint you@example.com
```

Open the confirmation email and click **Confirm subscription**. Alerts are not delivered until you do.

**3. IAM role for Lambda (least privilege)**

The policy template in [`aws/iam_lambda_policy.json`](aws/iam_lambda_policy.json) has placeholders. Fill them in:

```powershell
@'
{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"lambda.amazonaws.com"},"Action":"sts:AssumeRole"}]}
'@ | Set-Content trust.json -Encoding ascii
aws iam create-role --role-name $Role --assume-role-policy-document file://trust.json

(Get-Content aws\iam_lambda_policy.json -Raw) `
  -replace 'YOUR_BUCKET_NAME', $Bucket `
  -replace 'YOUR_REGION', $Region `
  -replace 'YOUR_ACCOUNT_ID', $Account `
  -replace 'YOUR_TOPIC_NAME', $Topic `
  -replace 'YOUR_LAMBDA_NAME', $Lambda | Set-Content policy.json -Encoding ascii
aws iam put-role-policy --role-name $Role --policy-name filesentry-lambda-policy --policy-document file://policy.json
```

**4. Build and create the Lambda**

```powershell
.\build_lambda.ps1      # creates lambda.zip (lambda_function.py + validator/)

@"
{"Variables":{"REPORTS_PREFIX":"reports/","SNS_TOPIC_ARN":"$TopicArn","MAX_FILE_SIZE_MB":"5","REQUIRED_COLUMNS":"donation_id,item,quantity,city,pickup_date","ID_COLUMN":"donation_id","DATE_COLUMN":"pickup_date"}}
"@ | Set-Content env.json -Encoding ascii

Start-Sleep -Seconds 10     # let the new role propagate
aws lambda create-function --function-name $Lambda --runtime python3.13 --handler lambda_function.lambda_handler `
  --role "arn:aws:iam::${Account}:role/$Role" --zip-file fileb://lambda.zip --timeout 30 --memory-size 256 --environment file://env.json
```

**5. Let S3 invoke Lambda, on `uploads/` only**

```powershell
aws lambda add-permission --function-name $Lambda --statement-id s3invoke --action lambda:InvokeFunction `
  --principal s3.amazonaws.com --source-arn "arn:aws:s3:::$Bucket" --source-account $Account

$LambdaArn = aws lambda get-function --function-name $Lambda --query Configuration.FunctionArn --output text
@"
{"LambdaFunctionConfigurations":[{"LambdaFunctionArn":"$LambdaArn","Events":["s3:ObjectCreated:*"],"Filter":{"Key":{"FilterRules":[{"Name":"prefix","Value":"uploads/"}]}}}]}
"@ | Set-Content notif.json -Encoding ascii
aws s3api put-bucket-notification-configuration --bucket $Bucket --notification-configuration file://notif.json
```

**6. Permissions for the app itself**

The identity that runs `streamlit run app.py` needs only [`aws/iam_streamlit_policy.json`](aws/iam_streamlit_policy.json): put objects in `uploads/`, read `reports/` and `uploads/`, and list the bucket under those prefixes.

**7. Test with real uploads**

```powershell
aws s3 ls s3://$Bucket/reports/
aws logs tail /aws/lambda/$Lambda --since 10m
```

**Redeploy after code changes**

```powershell
.\build_lambda.ps1
aws lambda update-function-code --function-name $Lambda --zip-file fileb://lambda.zip
```

**Change the rules without touching code.** This replaces *all* the function's variables, so include every one:

```powershell
aws lambda update-function-configuration --function-name $Lambda --environment file://env.json
```

Delete `trust.json`, `policy.json`, `env.json` and `notif.json` when you are done. They are not meant to be committed.

## Project structure

```text
FileSentry/
├── app.py                    Streamlit dashboard
├── config.py                 Settings from environment variables
├── build_lambda.ps1          Builds lambda.zip
├── requirements.txt
├── .env.example
├── validator/
│   └── checks.py             Validation engine (standard library only, shared with Lambda)
├── aws/
│   ├── lambda_function.py    Lambda handler
│   ├── s3_upload.py          S3 upload and report helpers
│   ├── iam_lambda_policy.json
│   └── iam_streamlit_policy.json
├── ui/
│   ├── components.py         HTML renderers (all values escaped)
│   ├── styles.py             Design tokens and CSS
│   └── exports.py            CSV, HTML and JSON report exports
├── sample_data/              Valid and invalid example files
├── tests/                    42 pytest tests
├── design/                   Google Stitch design references
└── docs/                     Banner and screenshots
```

## Security

- The bucket is **private**, with public access blocked at the bucket level.
- **Least-privilege IAM** for Lambda and for the app, scoped to specific prefixes and one SNS topic.
- **No credentials in the repository.** `.env` is git-ignored, and the AWS credential chain is used.
- Uploaded filenames are sanitized (`[A-Za-z0-9._-]`) and every value shown in the UI is HTML-escaped, so a malicious filename or column name cannot inject markup.
- The issues CSV neutralizes spreadsheet formulas (cells starting with `=`, `+`, `-` or `@`).
- The printable HTML report contains no scripts or external resources.
- Uploads are capped at 5 MB in the UI and again in Lambda.

## Testing

`python -m pytest -q` runs **42 tests** without AWS:

- validator: valid CSV, missing columns, empty file, unsupported format, invalid JSON, and each data-quality check
- S3 helpers: key building and filename sanitizing
- UI renderers: all states, old report formats, HTML escaping
- exports: CSV, HTML and JSON, including formula neutralization

The AWS flow was verified by hand with **real uploads** to a deployed stack, not with mocks: Streamlit to S3, the S3 trigger, Lambda, the JSON report in `reports/`, and the SNS email for rejected files.

Observed on the deployed stack (region `ap-south-1`, Lambda on Python 3.13):

| Upload | Result | Alert email |
|---|---|---|
| `winter_donations_valid.csv` | Valid, all 5 checks passed, 4 rows, validated in about 110 ms | none |
| `winter_donations_messy.csv` | Rejected, 3 data-quality issues with row numbers, validated in about 140 ms | received, with problems listed |

## Limitations and next steps

- FileSentry checks structure and basic data quality. It does not know whether a quantity is *sensible* for your business.
- The CSV is read fully in Lambda, which suits files up to the 5 MB limit. Larger files would need streaming.
- Ideas: route files into `accepted/` and `quarantine/` prefixes, upload several files at once, filter and search the history, and deploy the whole stack with one SAM or CloudFormation template.

## Built with

Python, Streamlit, boto3, Amazon S3, AWS Lambda, Amazon SNS, AWS IAM and Amazon CloudWatch Logs.

### AI tools used

- **OpenCode**: generated and refactored most of the application code from staged prompts.
- **Claude** (Anthropic): planning, prompt writing, code review, debugging and AWS deployment help.
- **Google Stitch**: UI design.
- **Gemini**: the banner image.

All generated code was run, tested and reviewed by the author, and the AWS resources were deployed and verified by hand.

### Credits

- [Inter](https://rsms.me/inter/) and [Source Code Pro](https://github.com/adobe-fonts/source-code-pro), SIL Open Font License
- [Material Symbols](https://fonts.google.com/icons), Apache License 2.0
- [Streamlit](https://streamlit.io) and [boto3](https://github.com/boto/boto3), Apache License 2.0
- UI design generated with Google Stitch (see `design/`)

---

<p align="center">Built by <a href="https://github.com/Maiii66">@Maiii66</a> for AWS Winter Hacks 2026.</p>

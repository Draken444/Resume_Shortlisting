# GitHub Actions deployment to Google Cloud Run

This repository deploys the `main` branch to the existing Cloud Run service whenever a commit is pushed to GitHub. The workflow builds a Docker image on a GitHub-hosted runner, pushes it to Artifact Registry, then deploys that immutable commit-tagged image to Cloud Run. It uses Workload Identity Federation, so no service-account key file is stored in GitHub.

## Existing deployment values

- Google Cloud project: `project-301bde09-36de-43b9-a11`
- Project number: `921311862826`
- Region: `asia-south1`
- Artifact Registry repository: `resume-images`
- Cloud Run service: `resume-shortlister`
- Runtime service account currently used: `921311862826-compute@developer.gserviceaccount.com`
- GitHub repository: `Draken444/Resume_Shortlisting`

The workflow keeps Cloud Run's existing runtime configuration, including its OpenAI Secret Manager mapping and memory allocation. It sets the container port to `8501`, session affinity, a one-instance cap, and a 900-second request timeout. The OpenAI API key must remain in Secret Manager as `OPENAI_API_KEY`; the workflow never reads or prints the key.

## One-time Google Cloud setup

Run these commands in PowerShell with `gcloud` logged in to an account allowed to administer IAM in this project. If the workload identity pool, provider, or GitHub deploy service account already exists, skip its corresponding `create` command.

```powershell
$projectId = "project-301bde09-36de-43b9-a11"
$projectNumber = gcloud projects describe $projectId --format="value(projectNumber)"
$githubServiceAccount = "github-deploy@$projectId.iam.gserviceaccount.com"
$runtimeServiceAccount = "$projectNumber-compute@developer.gserviceaccount.com"

gcloud services enable iam.googleapis.com iamcredentials.googleapis.com sts.googleapis.com artifactregistry.googleapis.com run.googleapis.com --project $projectId

gcloud iam workload-identity-pools create github-pool `
  --project $projectId `
  --location global `
  --display-name "GitHub Actions"

gcloud iam workload-identity-pools providers create-oidc github-provider `
  --project $projectId `
  --location global `
  --workload-identity-pool github-pool `
  --display-name "Resume Shortlister GitHub repository" `
  --issuer-uri "https://token.actions.githubusercontent.com" `
  --attribute-mapping "google.subject=assertion.sub,attribute.repository=assertion.repository,attribute.ref=assertion.ref" `
  --attribute-condition "assertion.repository == 'Draken444/Resume_Shortlisting' && assertion.ref == 'refs/heads/main'"

gcloud iam service-accounts create github-deploy `
  --project $projectId `
  --display-name "GitHub Actions Cloud Run deployer"

$provider = "projects/$projectNumber/locations/global/workloadIdentityPools/github-pool/providers/github-provider"
$principal = "principalSet://iam.googleapis.com/projects/$projectNumber/locations/global/workloadIdentityPools/github-pool/attribute.repository/Draken444/Resume_Shortlisting"

gcloud iam service-accounts add-iam-policy-binding $githubServiceAccount `
  --project $projectId `
  --role roles/iam.workloadIdentityUser `
  --member $principal

gcloud projects add-iam-policy-binding $projectId `
  --member "serviceAccount:$githubServiceAccount" `
  --role roles/run.admin

gcloud iam service-accounts add-iam-policy-binding $runtimeServiceAccount `
  --project $projectId `
  --member "serviceAccount:$githubServiceAccount" `
  --role roles/iam.serviceAccountUser

gcloud artifacts repositories add-iam-policy-binding resume-images `
  --project $projectId `
  --location asia-south1 `
  --member "serviceAccount:$githubServiceAccount" `
  --role roles/artifactregistry.writer

$provider
$githubServiceAccount
```

The final two lines print the values to copy into GitHub repository variables. Keep the provider condition restricted to this repository and the `main` branch.

## One-time GitHub setup

In GitHub, open **Draken444/Resume_Shortlisting → Settings → Secrets and variables → Actions → Variables**. Add these repository variables:

| Variable | Value |
| --- | --- |
| `GCP_PROJECT_ID` | `project-301bde09-36de-43b9-a11` |
| `GCP_REGION` | `asia-south1` |
| `GCP_AR_REPOSITORY` | `resume-images` |
| `GCP_RUN_SERVICE` | `resume-shortlister` |
| `GCP_WIF_PROVIDER` | Output of `$provider` above |
| `GCP_DEPLOY_SERVICE_ACCOUNT` | Output of `$githubServiceAccount` above |

These are identifiers, not credentials. Do not add `OPENAI_API_KEY` as a GitHub variable or secret for this workflow; Cloud Run should continue reading it from Secret Manager.

## Deploy updates

Commit and push these deployment files to the repository's `main` branch. Each later push to `main` starts **Actions → Build and deploy to Cloud Run**. A successful run builds and pushes an image tagged with the commit SHA, then deploys that image. `workflow_dispatch` also allows a manual run from the GitHub Actions page.

The workflow requires the Artifact Registry repository and Cloud Run service to exist before its first run. Confirm that the Cloud Run service still has the `OPENAI_API_KEY` Secret Manager reference before deploying. The first workflow run may take a few minutes while Workload Identity Federation permissions propagate.
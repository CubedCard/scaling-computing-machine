# Deploy to Cloud Run

The GitHub Actions hosting workflow deploys pushes to `main`. It requires a
production profile and does not deploy if the configured secret version is
missing or nonnumeric.

1. Prepare a JSON document using [`profile.example.json`](../profile.example.json).
   Set `site_url` to the production origin, without a path. The profile is
   public once deployed; do not include passwords, tokens, or private URL
   parameters.
2. Store the JSON as a version of `portfolio-profile` in Google Secret Manager.
3. Grant the Cloud Run runtime service account **Secret Manager Secret Accessor**
   on that secret.
4. Set the GitHub Actions repository variable `PROFILE_SECRET_VERSION` to the
   numeric secret version. Push to `main` to deploy the current code and profile.

Cloud Run injects the selected version as `PROFILE_JSON`. The app reads it on
startup and does not fall back to the example on Cloud Run. To update the
profile, create a new secret version, update the variable, and deploy again.

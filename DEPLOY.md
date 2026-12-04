# Deploy LandRecord AI

This setup uses Vercel for the Vite frontend and Render for the FastAPI API and PostgreSQL database.

## 1. Deploy the API and database on Render

1. Push this repository to GitHub, GitLab, or Bitbucket.
2. In Render, choose **New → Blueprint**, connect the repository, and select `render.yaml`.
3. Render creates the Docker API and PostgreSQL database. Wait for the API health check at `/health` to pass, then copy the API's `https://…onrender.com` URL.

The Docker image installs Tesseract with Hindi and English language data. This Blueprint uses Render's free plans to get a preview deployed. Free web services can sleep while idle, and free Postgres expires after 30 days; upgrade the database before relying on it for long-term records.

## 2. Deploy the frontend on Vercel

1. Import the same repository in Vercel.
2. Set **Root Directory** to `frontend` and keep the detected Vite build settings (`npm run build`, output directory `dist`).
3. Add the environment variable `VITE_API_URL` with the Render API origin, for example `https://landrecord-ai-api.onrender.com` (no trailing slash and no `/api`).
4. Deploy or redeploy after setting the variable.

The app calls the Render API at `${VITE_API_URL}/api`. Local development continues to use the Vite `/api` proxy when `VITE_API_URL` is unset.

## 3. Restrict browser access to the deployed frontend (recommended)

After the first Vercel deployment, copy its production origin, such as `https://landrecord-ai.vercel.app`. In the Render API service's environment settings, set `CORS_ORIGINS` to a JSON array containing that origin, for example:

```text
["https://landrecord-ai.vercel.app"]
```

Save the setting and let Render redeploy. The Blueprint starts with wildcard CORS to allow the first deployment to connect before the Vercel URL is known.

## Data persistence

Records are stored in Render Postgres. Uploaded source images are processed immediately and kept under `/tmp`; the current app does not serve them back to users, so they do not persist across Render restarts. Add object storage if the product later needs to retain or display original scans.

# Loading and deploying CineSignal

## Temporary preview

The protected preview uses a Cloudflare Quick Tunnel to the local computer. Its current address is in `.preview-url`, and the password is in `.preview-password`. Use username `cinesignal` when the browser asks for credentials.

The link works only while the preview server, tunnel, and computer remain running. A new tunnel may receive a different address. The preview uses the curated teaching catalog and requires a password. Recommendation calls are rate limited.

To stop the preview in PowerShell, run

```powershell
.\scripts\stop_preview.ps1
```

## Local website

From the project directory, run

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. If the environment has not been set up, follow the installation steps in `README.md` first.

## Permanent Render deployment

1. Put the project in a private Git repository. Confirm that `.env`, `.preview-password`, `.venv`, `.cache`, and `data/local` are excluded.
2. Open the [Render Blueprint dashboard](https://dashboard.render.com/blueprints/new) and connect the repository.
3. Render reads `render.yaml`. Enter your Omnix key as `OMNIX_API_KEY` and choose a strong `APP_PASSWORD` when prompted.
4. Deploy the Blueprint. Render will assign an HTTPS service URL. Sign in with username `cinesignal` and the password you configured.

The Blueprint selects the free web-service plan. Check the current plan limits before deploying. The build downloads the MiniLM model, so the first build may take several minutes. The deployment uses the curated catalog and does not import IMDb's non-commercial dataset. Review [IMDb's terms](https://help.imdb.com/article/imdb/general-information/can-i-use-imdb-data-in-my-software/G5JTRESSHJBBHTGX) before sharing or publishing catalog content.

The Omnix key belongs in the hosting service's secret environment variables. Never commit it. Rotate the key previously shared in chat before deploying.

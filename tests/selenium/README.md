# Gatherly Selenium smoke tests

These tests use headless Chrome against an already-running Gatherly frontend. They exercise the actual public routes `/`, `/login`, `/signup`, and `/events`.

`GATHERLY_BASE_URL` sets the browser target and defaults to `http://localhost:8081`.

## Local Windows run

Start the full application first (the Compose frontend publishes port 8081), then in another PowerShell window:

```powershell
py -m venv .venv-selenium
.\.venv-selenium\Scripts\Activate.ps1
python -m pip install -r tests\selenium\requirements.txt
$env:GATHERLY_BASE_URL = "http://localhost:8081"
python -m pytest tests\selenium -q
```

Chrome must be installed and accessible to the account running pytest. Selenium Manager normally resolves a compatible ChromeDriver; if the machine blocks its driver download, install a matching ChromeDriver and make it available on `PATH`.

## Jenkins pipeline

The Jenkins pipeline runs these smoke tests after building the backend and frontend Docker images. Its Selenium stage:

- Uses the Jenkins Secret file credential `gatherly-docker-env` for Compose environment values without printing or committing the file.
- Starts the already-built build-number-tagged images with standalone `docker-compose.exe` and waits up to five minutes for the frontend health check.
- Uses an isolated `.venv-selenium` environment, sets `GATHERLY_BASE_URL=http://localhost:8081`, and runs `python -m pytest tests/selenium -q`.
- Always runs `docker-compose.exe ... down` in cleanup, without `-v`, so the `mysql_data` volume remains.

The Jenkins Windows service must have access to Docker, Chrome, and a compatible ChromeDriver on its system `PATH`. The verified Jenkins setup provides Chrome and ChromeDriver 159.0.8154.59 and Docker/standalone Compose access.

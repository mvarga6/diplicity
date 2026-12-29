# Deploy Diplicity on Coolify

Use the Git-based [Docker Compose application](https://coolify.io/docs/applications/builds/docker-compose) with `/docker-compose.prod.yml`. The default Compose file is for development.

This deployment serves the React app and Django API over HTTPS on separate hostnames. It defaults to email and password accounts with Postmark SMTP. Anyone who can reach the site can register with a verified email.

## 1. Configure the application

1. Push the deployment files to your fork. Point two DNS names at the Coolify proxy, for example `play.example.com` and `api.example.com`.
2. In Coolify, create an application from the fork's Git URL and select the branch containing these changes. Select **Docker Compose**, base directory `/`, Compose location `/docker-compose.prod.yml`. Load the Compose file.
3. Assign these domains to the matching services. The port suffix tells the proxy which internal port to use. Players visit the URL without the port.

   | Service | Coolify domain |
   | --- | --- |
   | `web` | `https://play.example.com:8080` |
   | `api` | `https://api.example.com:8000` |
   | `db`, `worker` | Leave blank |

4. Enter the following in Coolify's environment editor. Replace the examples and fill every blank. Use a random database password and a separate random Django key of at least 50 characters.

   ```dotenv
   WEB_HOST=play.example.com
   API_HOST=api.example.com
   VITE_FIREBASE_ENABLED=false
   DJANGO_SECRET_KEY=
   DATABASE_PASSWORD=
   DEFAULT_FROM_EMAIL=noreply@example.com
   SMTP_USERNAME=
   SMTP_PASSWORD=
   SMTP_PORT=587
   ```

   Use bare hostnames without schemes, ports or paths. Make `WEB_HOST` and `API_HOST` available at both build time and runtime. Compose derives Django's `FRONTEND_URL` and the client's `VITE_FRONTEND_URL` from `WEB_HOST` so emails, shared links and deep links use the same origin. Rebuild the web image after changing either hostname. Keep secrets out of build arguments.

### Optional Django administrator

Set `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL` and `DJANGO_SUPERUSER_PASSWORD` as runtime variables to create an administrator after migrations. The API skips creation if any value is missing or blank, or if the username already exists. You can remove all three variables after the first successful sign-in.

### Optional sign-in providers and notifications

Leave the sign-in settings blank for email and password only. The app shows each provider when its required settings are present. Rebuild the web image after changing web settings.

| Coolify variable | Effect |
| --- | --- |
| `GOOGLE_CLIENT_ID` | Google web client ID registered for your web origin. |
| `APPLE_WEB_CLIENT_ID` and `APPLE_REDIRECT_URI` | Apple Services ID and registered return URL for your domain. |
| `VITE_FIREBASE_ENABLED` | Defaults to `false`, hiding notification controls and skipping device registration. Before enabling it, configure a matching Firebase project in the web client, messaging service worker and Django services. |

Make the web client IDs available at build time and runtime. Compose passes them to both the web client and Django. The Apple return URL is a build setting.

If you build native apps, Android uses the Google web client ID. Google on iOS also needs `GOOGLE_IOS_CLIENT_ID`. For Apple on iOS, set `APPLE_CLIENT_ID` to the bundle ID. Set these IDs on the API and use the matching `VITE_` variables in the native build as shown in `.example.env`.

## 2. Set up Postmark

Verify the sending domain or sender signature for `DEFAULT_FROM_EMAIL` and enable [SMTP access in Postmark](https://postmarkapp.com/developer/user-guide/send-email-with-smtp). Create an SMTP token in a **transactional** message stream. Use its access key as `SMTP_USERNAME` and its secret key as `SMTP_PASSWORD`. Disable link tracking for that stream to keep account links direct.

The API uses STARTTLS at `smtp.postmarkapp.com:587`. If the host blocks outbound port 587, use `SMTP_PORT=2525`. No Resend key is needed.

## 3. Deploy and verify

1. Deploy. PostgreSQL initializes the named volume. The API runs migrations, then the worker and web service start once the API is healthy. Check that `https://api.example.com/health/` returns `ok`.
2. If you skipped automatic administrator creation, run `python manage.py createsuperuser` in the Coolify terminal for the `api` container. Sign in at `https://api.example.com/admin/`. Use a separate email to register a player on the web domain.
3. Open the verification link, sign in and try a password reset. Both emails and the game's copied invitation link should use the web hostname. Reload a game link to check browser routing. If mail is missing, check API logs and Postmark Activity. **Forgot password** also activates a previously unverified account after a successful reset.
4. Check the worker logs and confirm a short game advances when its deadline expires. The API health endpoint alone cannot confirm turn processing.

## Operations

- Back up the `diplicity` database off-server and verify restores before upgrading. A logical backup can be taken in the `db` container with `pg_dump -U diplicity -Fc diplicity`, streaming the output to backup storage. Keep the Django secret and credentials in your password manager.
- On an empty volume, the [Postgres image](https://hub.docker.com/_/postgres) creates the `diplicity` database and role. The API and worker use this role, which has PostgreSQL superuser privileges. Keep the database private to this stack. Changing `DATABASE_PASSWORD` in Coolify alone won't rotate an existing database password.
- Redeploy the stack together so the API and worker use the same code. Review migrations and take a backup before upgrading. Keep the named volume when redeploying.

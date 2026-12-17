# Gatherly frontend

React, JavaScript, and Vite client for the Gatherly Flask API.

## Start

From this directory:

```powershell
Copy-Item .env.example .env
npm install
npm run dev
```

Vite runs at `http://localhost:5173`. Set `VITE_API_BASE_URL` in `.env` to the backend API root (default `http://127.0.0.1:5000/api`). Restart Vite after changing environment values.

Run the production build with `npm run build` and serve it locally with `npm run preview`.

## Routes

- `/` Home
- `/events` event discovery and search
- `/events/:id` event details and registration
- `/login` and `/signup`
- `/dashboard` user dashboard
- `/registrations` user's registrations and cancellations
- `/admin` event management and participant list (ADMIN only)

Authentication uses the Flask JWT API. The token is stored in browser local storage and sent as a Bearer token for protected API requests.

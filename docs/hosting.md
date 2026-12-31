# Hosting: page on Vercel, backend on Railway
The page passes every `/api` call on to the backend, so the browser only talks to the Vercel address. The creator data is never in GitHub: it goes from the laptop straight to the backend's own volume.

## 1. Backend on Railway
1. New project, deploy from the GitHub repo. Railway finds the `Dockerfile` by itself. Leave the root directory empty.
2. Attach a volume to the service, mount path `/data`.
3. Add two variables: `GROQ_API_KEY` (your key) and `UPLOAD_PASSWORD` (make one up). Deploy the changes.
4. Service settings, Networking: generate a domain.
5. On the laptop, in the project folder: `python3 deploy/send_data.py https://your-backend.up.railway.app`. It sends about 240 MB. If the internet drops, run it again and it goes on from there.
6. The log should say `LANGUAGE MODEL: Groq answers, all good.` If it says Groq could not be used, check the key, then check that the Railway account is verified (railway.com/verify): unverified trial accounts have limited access to outside addresses.

## 2. Page on Vercel
1. Import the same repo. Set the root directory to `frontend/web`.
2. Add the variable `API_URL` with the Railway address, then deploy. It is read while the page is built, so redeploy after changing it.
3. Optional: `SITE_PASSWORD` makes the browser ask for a password (any user name). Without it the page is open to anyone with the link.

## Good to know
- Chats are kept on the volume, so a restart does not lose them.
- Every push to GitHub can redeploy both sides. Do not push shortly before a demo.
- To send newer data, delete `data.tar.gz` from the volume, restart the service and run the script again.
- When the demo is over, delete the Railway project. That removes the data too.
- Trial limits (1 GB memory, 0.5 GB volume, $5 or 30 days): https://docs.railway.com/pricing/free-trial

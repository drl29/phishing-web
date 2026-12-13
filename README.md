# Learning Phishing Web

I built this website for my final degree project at the Universitat Oberta de
Catalunya (UOC). The idea was to give older adults and people who are less
comfortable using the internet a place to practise spotting suspicious emails.
The website is in Spanish.

## Trying it on your computer

You need Python 3.11 or later and Node.js 20 or later. I use two terminals, both
starting in the project folder. In the first one, start the FastAPI backend.

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --port 8000 --no-access-log
```

On Windows PowerShell, activate the environment with
`.venv\Scripts\Activate.ps1`. You can check the API at
<http://localhost:8000/api/health>.

In the second terminal, start the React app.

```bash
cd frontend
npm install
npm run dev
```

Open <http://localhost:5173>. Vite sends the requests for `/api` to the backend
running on port 8000.

## Where the examples come from

The analyser and the practice quiz both use [the catalogue](data/catalogue.json).
It has the rules for each sign and the explanations you see on the website.

I keep the example emails in [emails.json](data/source/emails.json). The parts I
want to highlight are marked as `[[signal_id|fragment]]`.

After editing an example, run this from the project folder.

```bash
python tools/build_examples.py
```

This updates [examples.json](data/examples.json), which has all the examples,
and [quiz.json](data/quiz.json), which has the ones the website uses for practice.


## Hosting

I included [render.yaml](render.yaml) to deploy the API and the static website
on Render. Set `ALLOWED_ORIGINS` on the API to the address of the website, and
`VITE_API_URL` on the website to the address of the API. 

You can try it at https://phishing-web-4d07.onrender.com.

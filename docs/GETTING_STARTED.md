# 1. Clone the repository

First, clone the Salone Speaks repository.

```
git clone https://github.com/neural-maze/salone-speaks.git
cd salone-speaks
```

# 2. Install uv

Instead of `pip` or `poetry`, we are using `uv` as the Python package manager. 

To install uv, simply follow this [instructions](https://docs.astral.sh/uv/getting-started/installation/). 

# 3. Install the project dependencies

Once uv is intalled, you can install the project dependencies. First of all, let's create a virtual environment.

```bash
uv venv .venv
# macOS / Linux
. .venv/bin/activate # or source .venv/bin/activate
# Windows
. .\.venv\Scripts\Activate.ps1 # or .\.venv\Scripts\activate
uv pip install -e .
```
Just to make sure that everything is working, simply run the following command:

```bash
 uv run python --version
```

The Python version should be `Python 3.12.8`.


# 4. Environment Variables

Now that all the dependencies are installed, it's time to populate the `.env` file with the correct values.
To help you with this, we have created a `.env.example` file that you can use as a template.

```
cp .env.example .env
```

Now, you can open the `.env` file with your favorite text editor and set the correct values for the variables.
You'll notice there are several variables that need to be set.

```
GOOGLE_API_KEY=""

QDRANT_URL=""
QDRANT_API_KEY=""

WHATSAPP_PHONE_NUMBER_ID = ""
WHATSAPP_TOKEN = ""
WHATSAPP_VERIFY_TOKEN = ""

SUPABASE_URL=""
SUPABASE_ANON_KEY=""
```

In this guide, we will show you how to get the values for the main variables. The WhatsApp variables can be left empty for local development.

### Google AI (Gemini)

To create the GOOGLE_API_KEY for Gemini models, follow these [instructions](https://makersuite.google.com/app/apikey).

Once you have created the API key, copy it and paste it into your `.env` file.

### Qdrant

This project uses Qdrant both locally (you don't need to do anything) and in the cloud (you need to create an account in [Qdrant Cloud](https://login.cloud.qdrant.io/)).

Once you are inside the Qdrant Cloud dashboard, create your API key under the "API Keys" section in your account settings.

You also need a QDRANT_URL, which is the URL of your Qdrant Cloud instance. You can find it in your cluster details.

Copy both values and paste them into your `.env` file.

### Supabase (Optional)

For structured data storage of citizen issues, create a free account at [Supabase](https://supabase.com/). After setting up your project, you'll find the SUPABASE_URL and SUPABASE_ANON_KEY in your project settings under API.

**This is everything you need to get the Salone Speaks application up and running.**

# 5. First run

Once you have everything set up, it's time to run the Salone Speaks application locally. This is the best way to verify that everything is working correctly.

To run the application locally, we have created a [Makefile](../Makefile). Use the command `salone-run` to start the application.

```bash
make salone-run
```

To run the application locally using windows command prompt, you can use this code
```bash
run.bat salone-run
```

To run the application locally using windows powershell, you can use this code
```bash
.\run.ps1 salone-run
```

One of the above command will start a Docker Compose application with three services:

* A Qdrant Database (http://localhost:6333/dashboard)
* A Chainlit interface (http://localhost:8000)
* A FastAPI application (http://localhost:8080/docs)

The FastAPI application is necessary for the WhatsApp integration. Simply click the link to the Chainlit interface to access the Salone Speaks dashboard and start interacting with Wurie.

> If you want to clean up the docker compose application and all the related local folders, you can run `make salone-delete`. For more info, check the [Makefile](../Makefile).

module.exports = {
  apps: [
    {
      name: 'triaje-backend',
      script: 'uvicorn',
      args: 'main:app --host 0.0.0.0 --port 8000',
      cwd: './backend',
      interpreter: './backend/venv/bin/python',
      env: {
        NODE_ENV: 'production',
      },
    },
    {
      name: 'n8n',
      script: 'n8n',
      args: 'start',
      env: {
        N8N_PORT: 5678,
      },
    }
  ],
};

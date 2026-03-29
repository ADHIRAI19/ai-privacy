# Docker Setup & ai-debugger-env TODO

## Steps:
- [ ] 1. Install Docker Desktop (.exe installer)
- [x] 2. Start Docker Desktop app, verify `docker --version` *(29.3.1)*
- [x] 3. cd ai-debugger-env
- [ ] 4. docker build -t ai-debugger-env .
- [ ] 5. docker run -p 8000:8000 -e OPENAI_API_KEY=... ai-debugger-env
- [ ] 6. Verify http://localhost:8000 and API

**Next:** Build the image with: `cd ai-debugger-env && docker build -t ai-debugger-env .` (run in PowerShell, ~5-10min for pip install). Then paste `docker images | findstr ai-debugger-env` output.

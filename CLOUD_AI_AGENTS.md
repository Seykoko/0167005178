# Cloud AI Agents — first implementation stage

This workflow uses hosted AI APIs. It does not install local models, use Ollama, or use Google Colab.

## What it does

GitHub Actions starts five sequential production roles:
1. Creative Director
2. Scriptwriter
3. Storyboard Artist
4. Visual Prompt Engineer
5. Quality Controller

Each role receives the original idea and preceding outputs. The workflow writes output/cloud_ai_plan.json and uploads it as the cloud-ai-video-plan artifact.

## Configure API access

In Repository Settings → Secrets and variables → Actions, add:
- GROQ_API_KEY — primary provider key.
- GEMINI_API_KEY — optional fallback provider key.

The workflow tries Groq first, then Gemini. If one key is absent or a provider fails, it tries the next provider. If neither is configured and available, the run fails clearly. Never put API keys in workflow inputs, source files, or logs.

Default models:
- Groq: openai/gpt-oss-120b
- Gemini: gemini-2.5-flash

Provider model IDs, account eligibility, and free quotas can change. Verify access in each provider dashboard.

## Run

1. Open Actions.
2. Select Cloud AI Agents - Video Preproduction.
3. Choose Run workflow.
4. Enter a title and detailed video idea.
5. Download the cloud-ai-video-plan artifact after success.

## Important limitations

- This workflow does not generate an MP4.
- It does not provide a GPU.
- It runs five role-specific calls through the configured hosted model provider(s); these are not five separate GPU machines.
- Free API usage is limited and not guaranteed to be unlimited.
- Standard GitHub-hosted runners are CPU virtual machines. GitHub GPU-powered larger runners are a separate feature and are not a free standard runner.
- A separate video-generation API or compute provider is still required for actual AI video rendering. Keep the existing Higgsfield workflow separate until a genuinely usable free video API is selected and tested.

## Privacy

The repository is public. Do not include secrets, private information, or confidential material in public workflow inputs. Review each provider's current data terms before sending sensitive prompts.

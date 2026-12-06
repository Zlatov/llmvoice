## Voice notifications via tts-notify

After completing each meaningful block of work, call `tts-notify` with a short
Russian phrase describing the result.

### When to call

| Situation | Phrase |
|---|---|
| Task completed, result ready | `tts-notify "Работа выполнена"` |
| User input needed to continue | `tts-notify "Необходимы уточнения"` |
| Error, hypothesis disproven | `tts-notify "Проверка завершена, теория не подтверждена"` |
| Quick fix done, ready to review | `tts-notify "Готово, можешь смотреть"` |

### Requirements

- Phrase **up to 15 words**, single sentence
- **Russian only**
- `tts-notify` must be in PATH and llmvoice daemon running (`docker compose ps` in `~/projects/my/llmvoice`)
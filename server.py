import tempfile
import subprocess
import torch
import soundfile as sf
from omegaconf import OmegaConf
from fastapi import FastAPI
from pydantic import BaseModel

MODELS_YML_URL = 'https://raw.githubusercontent.com/snakers4/silero-models/master/models.yml'

app = FastAPI(title='llmvoice')
model = None
device = torch.device('cpu')
sample_rate = 48000
speaker_name = 'xenia'


class SpeakRequest(BaseModel):
    text: str


class SpeakResponse(BaseModel):
    status: str
    duration: float
    text: str


def load_model():
    global model
    torch.hub.download_url_to_file(MODELS_YML_URL, 'latest_silero_models.yml', progress=False)
    models = OmegaConf.load('latest_silero_models.yml')
    ru_models = list(models.tts_models.get('ru', {}).keys())

    model_id = 'v5_6_ru' if 'v5_6_ru' in ru_models else 'v5_5_ru'
    model, _ = torch.hub.load(
        repo_or_dir='snakers4/silero-models',
        model='silero_tts',
        language='ru',
        speaker=model_id,
        trust_repo=True,
    )
    model.to(device)
    print(f'Model loaded: {model_id}')


@app.on_event('startup')
async def startup():
    load_model()


@app.get('/health')
async def health():
    return {'status': 'ok'}


@app.post('/speak', response_model=SpeakResponse)
async def speak(req: SpeakRequest):
    audio = model.apply_tts(
        text=req.text,
        speaker=speaker_name,
        sample_rate=sample_rate,
        put_accent=True,
        put_yo=True,
    )

    duration = len(audio) / sample_rate

    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f:
        sf.write(f.name, audio, sample_rate)
        subprocess.run(['paplay', f.name], check=True)

    return SpeakResponse(status='ok', duration=round(duration, 2), text=req.text)
import sys
import torch
import soundfile as sf
from omegaconf import OmegaConf

MODELS_YML_URL = 'https://raw.githubusercontent.com/snakers4/silero-models/master/models.yml'


def main():
    text = sys.argv[1] if len(sys.argv) > 1 else 'Привет! Это тестовое сообщение.'
    output_path = sys.argv[2] if len(sys.argv) > 2 else '/app/output/test.wav'

    # Download models listing
    torch.hub.download_url_to_file(MODELS_YML_URL, 'latest_silero_models.yml', progress=False)
    models = OmegaConf.load('latest_silero_models.yml')

    # Show available Russian models
    available_languages = list(models.tts_models.keys())
    print(f'Available languages: {available_languages}')
    for lang in available_languages:
        model_ids = list(models.tts_models.get(lang).keys())
        print(f'  {lang}: {model_ids}')

    # Pick best available Russian model
    ru_models = list(models.tts_models.get('ru', {}).keys())
    if 'v5_6_ru' in ru_models:
        model_id = 'v5_6_ru'
    elif 'v5_5_ru' in ru_models:
        model_id = 'v5_5_ru'
    elif 'v4_ru' in ru_models:
        model_id = 'v4_ru'
    else:
        model_id = ru_models[0]

    print(f'Using model: {model_id}')

    device = torch.device('cpu')
    model, _example_text = torch.hub.load(
        repo_or_dir='snakers4/silero-models',
        model='silero_tts',
        language='ru',
        speaker=model_id,
        trust_repo=True,
    )
    model.to(device)

    sample_rate = 48000
    speaker = 'xenia'

    print(f'Generating audio for: "{text}"')
    audio = model.apply_tts(
        text=text,
        speaker=speaker,
        sample_rate=sample_rate,
        put_accent=True,
        put_yo=True,
    )

    sf.write(output_path, audio, sample_rate)
    duration = len(audio) / sample_rate
    print(f'Audio saved to: {output_path}')
    print(f'Duration: {duration:.2f}s')


if __name__ == '__main__':
    main()